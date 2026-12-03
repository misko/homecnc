#!/usr/bin/env node
'use strict';
const fs = require('node:fs');
const { setTimeout: sleep } = require('node:timers/promises');

const port = '/dev/serial/by-id/usb-FTDI_FT230X_Basic_UART_DN00W958-if00-port0';
const identity = { id: '5X0850-TMH', fb: 450.06, hv: 8 };
const idle = state => [1, 3, 4].includes(state);
const groups = 'sys 1 2 3 4 x y z a b c g54 g55 g56 g57 g58 g59 g92 g28 g30 p1'.split(' ');
const motorFields = '1ma 2ma 3ma 4ma mt 1pm 2pm 3pm 4pm 1po 2po 3po 4po'.split(' ');

function requireIdle(controllers) {
  const c = controllers.find(c => c.port === port);
  const settings = c?.controller?.settings;
  if (!c?.ready || c.controller.type !== 'TinyG' ||
      settings?.id !== identity.id || settings.fb !== identity.fb) {
    throw Error('Open the OX TinyG port in CNCjs first and verify board ID and firmware.');
  }
  const sr = c.controller.state?.sr;
  if (c.workflow?.state !== 'idle' || c.feeder?.queue !== 0 || c.sender?.hold !== false ||
      !idle(sr?.machineState) || sr.velocity !== 0 || sr.modal?.spindle !== 'M5') {
    throw Error('CNCjs reports an active or unknown machine, sender or spindle state.');
  }
}

function waitFor(label, start) {
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(Error(label + ' timed out')), 5000);
    start((err, data) => {
      clearTimeout(timer);
      if (err) reject(Error(label + ' failed: ' + err));
      else resolve(data);
    });
  });
}

async function session(origin, password, action) {
  const io = require('socket.io-client');
  const http = async (path, options) => {
    const r = await fetch(origin + path, {
      ...options, redirect: 'error', signal: AbortSignal.timeout(5000)
    });
    if (!r.ok) throw Error(path + ' returned HTTP ' + r.status);
    return r.json();
  };
  const { token } = await http('/api/signin', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name: process.env.CNCJS_USER || 'shop', password })
  });
  if (!token) throw Error('CNCjs sign-in did not return a token');
  const check = async () => requireIdle(await http('/api/controllers', {
    headers: { Authorization: 'Bearer ' + token }
  }));
  await check();
  const socket = io(origin, { autoConnect: false, transports: ['websocket'], query: { token }, reconnection: false });
  let workflow;
  socket.on('workflow:state', state => { workflow = state; });
  async function request(values) {
    if (!socket.connected || workflow !== 'idle') throw Error('Connection or workflow changed');
    let onRead;
    try {
      return await waitFor(Object.keys(values).join(','), done => {
        onRead = line => {
          let reply;
          try { reply = JSON.parse(line); } catch { return; }
          if (!reply.r || !Object.hasOwn(reply.r, Object.keys(values)[0]) || !Array.isArray(reply.f)) return;
          if (reply.f[1] !== 0) done('controller status ' + reply.f[1]);
          else if (!Object.keys(values).every(k => Object.hasOwn(reply.r, k))) done('incomplete reply');
          else done(null, reply.r);
        };
        socket.on('serialport:read', onRead);
        socket.emit('writeln', port, JSON.stringify(values));
      });
    } finally {
      if (onRead) socket.off('serialport:read', onRead);
    }
  }
  try {
    await waitFor('CNCjs connect', done => {
      socket.once('connect_error', done);
      socket.once('startup', () => done());
      socket.connect();
    });
    await check();
    await waitFor('attach to open port', done => {
      socket.emit('open', port, { controllerType: 'TinyG', baudrate: 115200, rtscts: false }, done);
    });
    return await action({ check, request });
  } finally {
    socket.disconnect();
  }
}

async function operate({ check, request }, command) {
  async function read(keys) {
    const out = {};
    for (const key of keys) out[key] = (await request({ [key]: null }))[key];
    return out;
  }
  async function ready() {
    await check();
    const s = await read(['stat', 'vel', 'spe', 'qr']);
    if (!idle(s.stat) || s.vel !== 0 || s.spe !== 0 || s.qr !== 32) {
      throw Error('TinyG is moving, has queued work, or spindle power is on.');
    }
  }
  await ready();
  const target = await read(Object.keys(identity));
  for (const key of Object.keys(identity)) {
    if (target[key] !== identity[key]) throw Error('Unexpected controller ' + key);
  }
  const before = await read(motorFields);
  if ([before['1ma'], before['2ma'], before['3ma'], before['4ma']].join() !== '1,1,0,2') {
    throw Error('Unexpected motor mapping');
  }
  if (command === 'status') return { ...target, ...before, pwr: (await read(['pwr'])).pwr };
  if (command === 'snapshot') {
    const settings = await read(groups);
    for (const key of groups) {
      if (!settings[key] || typeof settings[key] !== 'object') throw Error('Bad settings group ' + key);
    }
    const { srs: slots } = await read(['srs']);
    if (!slots || typeof slots !== 'object' || !Object.hasOwn(slots, 'stat')) {
      throw Error('Invalid status report selection');
    }
    await ready();
    return { captured_at: new Date().toISOString(), settings, status_report: slots };
  }
  let goal;
  if (command === 'apply-cycle-power') {
    if (['1pm','2pm','3pm','4pm'].some(k => ![1,2,3].includes(before[k]))) {
      throw Error('A motor is disabled or has an unknown mode');
    }
    goal = { mt: 900, '1pm': 2, '2pm': 2, '3pm': 2, '4pm': 2 };
  } else if (command === 'apply-y-direction') {
    const pair = [before['1po'], before['2po']].join();
    if (pair !== '1,0' && pair !== '0,1') throw Error('Unexpected Y pair; inspect both motors before jogging');
    goal = { '1po': 0, '2po': 1 };
  } else if (command === 'apply-x-direction') {
    if (before['1po'] !== 0 || before['2po'] !== 1 || ![0,1].includes(before['3po']) || before['4po'] !== 1) {
      throw Error('Unexpected axis polarity; inspect the configuration before changing X');
    }
    goal = { '3po': 0 };
  } else throw Error('Unknown command');
  const updates = Object.entries(goal).filter(([k,v]) => before[k] !== v);
  if (!updates.length) return { changed: false, verified: before };
  const deadline = Date.now() + 8000;
  while (Date.now() < deadline) {
    await ready();
    await sleep(500);
  }
  await ready();
  const current = await read(motorFields);
  if (motorFields.some(k => current[k] !== before[k])) throw Error('Motor settings changed during idle check');
  await ready();
  await request(Object.fromEntries(updates));
  const after = await read(motorFields);
  if (motorFields.some(k => after[k] !== (goal[k] ?? before[k]))) {
    throw Error('Motor readback mismatch; inspect the full configuration before jogging.');
  }
  return { changed: true, before, verified: after };
}

async function main() {
  const command = process.argv[2] || 'status';
  const commands = ['status', 'snapshot', 'apply-cycle-power', 'apply-y-direction', 'apply-x-direction'];
  const usage = 'Usage: node ox-controller.cjs [' + commands.join('|') + ']';
  if (command === '--help') { console.log(usage); return; }
  if (process.argv.length > 3 || !commands.includes(command)) {
    throw Error(usage);
  }
  const url = new URL(process.env.CNCJS_URL || 'https://192.168.1.185:8000');
  if (url.protocol !== 'https:' || url.username || url.password || url.search || url.hash || url.pathname !== '/') {
    throw Error('CNCJS_URL must be an HTTPS origin');
  }
  const password = process.env.CNCJS_PASSWORD_FILE
    ? fs.readFileSync(process.env.CNCJS_PASSWORD_FILE, 'utf8').replace(/\r?\n$/, '')
    : process.env.CNCJS_PASSWORD;
  if (!password) throw Error('Set CNCJS_PASSWORD or CNCJS_PASSWORD_FILE (one-line password).');
  const result = await session(url.origin, password, api => operate(api, command));
  console.log(JSON.stringify(result, null, 2));
}
if (require.main === module) main().catch(e => { console.error(e.message); process.exitCode = 1; });
module.exports = { operate, requireIdle };
