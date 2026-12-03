#!/usr/bin/env python3
"""Capture an idle OX before a CNCjs connection and restore its reporting profile afterward."""
import argparse
import copy
import fcntl
import json
import os
from pathlib import Path
import re
import select
import subprocess
import termios
import time
from contextlib import contextmanager
from datetime import datetime, timezone

POST_FLASH_EVIDENCE = Path(__file__).resolve().parents[2] / 'evidence' / '2026-11-29' / 'tinyg-450.06'
PORT = '/dev/serial/by-id/usb-FTDI_FT230X_Basic_UART_DN00W958-if00-port0'
GROUPS = ('sys', '1', '2', '3', '4', 'x', 'y', 'z', 'a', 'b', 'c',
          'g54', 'g55', 'g56', 'g57', 'g58', 'g59', 'g92', 'g28', 'g30', 'p1')
SLOTS = tuple(f'se{i:02d}' for i in range(30))
CHECKS = ('ex', 'rxm', 'net', 'stat', 'vel', 'qr', 'mpox', 'mpoy', 'mpoz',
          'posx', 'posy', 'posz', 'spe', 'spd', 'spc', 'sps', 'com', 'cof', 'in', 'pwr')
REPORTING = ('si', 'sv', 'qv', 'jv', 'ej')
READABLE = set(GROUPS + SLOTS + CHECKS + ('id', 'fb', 'hv', 'sr', 'srs'))
IDENTITY = {'id': '5X0850-TMH', 'fb': 450.06, 'hv': 8}


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def now():
    return datetime.now(timezone.utc).isoformat()


def owners():
    cmd = ['fuser', os.path.realpath(PORT)]
    if os.geteuid() != 0:
        cmd = ['sudo', '-n', *cmd]
    result = subprocess.run(cmd, capture_output=True, text=True)
    require(result.returncode in (0, 1) and
            (result.returncode == 0 or not result.stderr.strip()),
            f'Could not determine current serial owners: {result.stderr}')
    return {int(value) for value in result.stdout.split()}


class PacketObject(dict):
    """Keep repeated status fields and their original wire order, alongside lookup by name."""
    def __init__(self, pairs):
        super().__init__(pairs)
        self.names = [key for key, _ in pairs]


class Controller:
    def __init__(self, fd, log):
        self.fd = fd
        self.log = log
        self.pending = bytearray()

    def event(self, **data):
        print(json.dumps({'utc': now(), **data}), file=self.log, flush=True)

    def request(self, wire, key):
        data = wire.encode('ascii') + b'\n'
        require(len(data) <= 254, 'Request exceeds 450.06 input line limit')
        require(os.write(self.fd, data) == len(data), 'Incomplete serial write')
        self.event(tx=wire)
        end = time.monotonic() + 5
        while time.monotonic() < end:
            if b'\n' not in self.pending:
                wait = max(0, end - time.monotonic())
                if not select.select([self.fd], [], [], wait)[0]:
                    break
                chunk = os.read(self.fd, 4096)
                require(chunk, 'Serial device disconnected')
                self.pending.extend(chunk)
                continue
            raw, _, remaining = self.pending.partition(b'\n')
            self.pending = bytearray(remaining)
            line = raw.decode('ascii', errors='backslashreplace').strip('\r\x11\x13 ')
            self.event(rx=line)
            if not line:
                continue
            msg = json.loads(line, object_pairs_hook=PacketObject)
            if 'r' not in msg:
                require('er' not in msg and 'err' not in msg, f'Controller error: {msg}')
                continue                    # unsolicited filtered status or queue report
            require(len(msg.get('f', [])) >= 2 and msg['f'][1] == 0,
                    f'Controller rejected {wire}: {msg}')
            require(key in msg['r'], f'Unexpected reply for {wire}: {msg}')
            return msg['r'][key]
        raise TimeoutError(f'No matching reply to {wire}')

    def read(self, key):
        require(key in READABLE, f'Unknown read token {key}')
        return self.request(json.dumps({key: None}, separators=(',', ':')), key)

    def write_reporting(self, key, value):
        require(key in REPORTING and type(value) is int, 'Invalid reporting setting')
        echo = self.request(json.dumps({key: value}, separators=(',', ':')), key)
        require(echo == value, f'{key} returned {echo}, expected {value}')

    def write_slot(self, key, value):
        require(key in SLOTS and type(value) is int and -1 <= value <= 32767, 'Invalid SR slot')
        echo = self.request(json.dumps({key: value}, separators=(',', ':')), key)
        require(echo == value and self.read(key) == value, f'SR slot {key} failed readback')

    def restore_fields(self, fields):
        self.request(selection_command(fields), 'sr')


def selection_command(fields):
    require(len(fields) <= len(SLOTS) and len(fields) == len(set(fields)) and
            all(re.fullmatch(r'[a-z][a-z0-9]{0,4}', key) for key in fields),
            'Invalid SR field list')
    require(fields, 'This test requires a populated status report')
    wire = '{sr:{' + ','.join(f'{key}:t' for key in fields) + '}}'
    require(len(wire) + 1 <= 254, 'SR restore would exceed 450.06 input line limit')
    return wire


@contextmanager
def connection(log):
    require(not owners(), 'Serial port is in use')
    fd = os.open(PORT, os.O_NOCTTY | os.O_NONBLOCK | os.O_RDWR)
    try:
        fcntl.ioctl(fd, termios.TIOCEXCL)
        require(owners() == {os.getpid()}, 'Another process owns the port')
        original = termios.tcgetattr(fd)
        old_modem = fcntl.ioctl(fd, termios.TIOCMGET, bytes(4))
        raw = copy.deepcopy(original)
        raw[0] = termios.IXON | termios.IXOFF
        raw[1] = raw[3] = 0
        raw[2] &= ~(termios.CSIZE | termios.PARENB | termios.CSTOPB | termios.CRTSCTS)
        raw[2] |= termios.CS8 | termios.CREAD | termios.CLOCAL
        raw[4] = raw[5] = termios.B115200
        raw[6][termios.VMIN] = raw[6][termios.VTIME] = 0
        termios.tcsetattr(fd, termios.TCSANOW, raw)
        try:
            yield Controller(fd, log)
        finally:
            termios.tcsetattr(fd, termios.TCSANOW, original)
            require(fcntl.ioctl(fd, termios.TIOCMGET, bytes(4)) == old_modem,
                    'Serial modem bits changed')
    finally:
        try:
            fcntl.ioctl(fd, termios.TIOCNXCL)
        finally:
            os.close(fd)


def idle(c):
    state, velocity, queue = (c.read(k) for k in ('stat', 'vel', 'qr'))
    require(state in (1, 3, 4) and velocity == 0 and queue == 32,
            f'Controller is not stationary with an empty planner: {state}, {velocity}, {queue}')


def capture(c):
    identity = {key: c.read(key) for key in IDENTITY}
    require(identity == IDENTITY, f'Wrong board or firmware: {identity}')
    idle(c)
    groups = {g: c.read(g) for g in GROUPS}
    require(sum(map(len, groups.values())) == 192, 'Incomplete grouped settings')
    selection, status = c.read('srs'), c.read('sr')
    require(isinstance(selection, PacketObject) and isinstance(status, PacketObject)
            and selection.names == status.names, 'SR/SRS mismatch')
    slots = {key: c.read(key) for key in SLOTS}
    checks = {key: c.read(key) for key in CHECKS}
    idle(c)
    require(groups['sys']['ex'] == checks['ex'] == 1 and checks['rxm'] == 0,
            'Flow-control mode differs from this profile')
    require(all(checks[key] == 0 for key in ('spe', 'spc', 'sps', 'com', 'cof')),
            'Spindle or coolant reports active')
    return {'identity': identity, 'settings': groups, 'srs': selection, 'sr': status,
            'sr_fields': selection.names, 'sr_slots': slots, 'checks': checks}


def representable(snapshot):
    fields = snapshot['sr_fields']
    require(0 < len(fields) <= len(SLOTS), 'Invalid number of populated SR slots')
    slots = [snapshot['sr_slots'][key] for key in SLOTS]
    names_to_slots, slots_to_names = {}, {}
    for name, value in zip(fields, slots):
        require(re.fullmatch(r'[a-z][a-z0-9]{0,4}', name) and type(value) is int
                and 0 <= value <= 32767, 'Invalid active SR slot in baseline')
        require(names_to_slots.setdefault(name, value) == value and
                slots_to_names.setdefault(value, name) == name,
                'Baseline numeric slots disagree with report names')
    require(all(n == -1 for n in slots[len(fields):]), 'Noncontiguous SR slots in baseline')
    unique_names = list(dict.fromkeys(fields))
    require(unique_names == list(snapshot['srs']) == list(snapshot['sr']), 'Stale baseline selection')
    if len(fields) == len(unique_names):
        selection_command(fields)


def compare(a, b):
    diffs = {}
    for key in a:
        if a[key] == b[key]:
            continue
        if isinstance(a[key], dict) and isinstance(b[key], dict) and a[key].keys() == b[key].keys():
            diffs[key] = compare(a[key], b[key])
        else:
            diffs[key] = {'before': a[key], 'after': b[key]}
    return diffs


def save(path, data):
    # Exclusive creation prevents a rerun from replacing a known-good baseline.
    with path.open('x') as out:
        print(json.dumps(data, indent=2), file=out)


def run():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode', choices=['pre', 'post', 'restore'])
    p.add_argument('directory', type=Path, help='One private directory per CNCjs test')
    p.add_argument('--reference', type=Path, default=POST_FLASH_EVIDENCE / 'post-settings.json',
                   help='Grouped settings expected for this test (default: archived 450.06 post-flash settings)')
    args = p.parse_args()
    args.directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    baseline = args.directory / 'baseline.json'
    reference = json.loads(args.reference.read_text())
    require(set(reference) == set(GROUPS), 'Unexpected reference groups')
    if args.mode == 'pre':
        require(not baseline.exists(), 'Baseline already exists')
    else:
        original = json.loads(baseline.read_text())
        require(original['settings'] == reference and original['identity'] == IDENTITY,
                'Baseline does not match the post-flash reference')
        representable(original)
    tag = args.mode + '-' + str(time.time_ns())
    with (args.directory / (tag + '.jsonl')).open('x') as log, connection(log) as c:
        current = capture(c)
        save(args.directory / (tag + '-snapshot.json'), current)
        if args.mode == 'pre':
            require(current['settings'] == reference,
                    'Live baseline differs from supplied post-flash reference: ' +
                    json.dumps(compare(reference, current['settings'])))
            representable(current)
            save(baseline, current)
            print(f'Captured {baseline}; 192 fields, {len(current["sr_fields"])} SR entries and 30 SR slots.')
            return
        delta = compare(original, current)
        save(args.directory / (tag + '-before-diff.json'), delta)
        if args.mode == 'post':
            print(json.dumps(delta, indent=2))
            return
        # The only writes possible here are the five reporting knobs CNCjs initializes,
        # and the current board's original ordered SR selection.
        for key in REPORTING:
            wanted = original['settings']['sys'][key]
            if current['settings']['sys'][key] != wanted:
                idle(c)
                c.write_reporting(key, wanted)
        if current['sr_slots'] != original['sr_slots'] or current['sr_fields'] != original['sr_fields']:
            idle(c)
            fields = original['sr_fields']
            if len(set(fields)) == len(fields):
                c.restore_fields(fields)
            else:
                # The migrated OX has repeated status fields. Restore the actual slots from
                # its own validated readback. Each single-field setter persists and validates
                # the reportable index in firmware, and we independently read each changed slot.
                for slot in SLOTS:
                    expected = original['sr_slots'][slot]
                    if current['sr_slots'][slot] != expected:
                        c.write_slot(slot, expected)
        verified = capture(c)
        save(args.directory / (tag + '-verified.json'), verified)
        final_diff = compare(original, verified)
        save(args.directory / (tag + '-verified-diff.json'), final_diff)
        # The snapshots independently validate stationary state and an empty planner.
        # Idle status codes and motor-power timeout transitions can vary without movement.
        # Keep them in the on-disk diff, but separate them from restoration failures.
        required_diff = copy.deepcopy(final_diff)
        observations = {}
        for section, keys in (('checks', ('pwr', 'stat')), ('sr', ('stat',)), ('srs', ('stat',))):
            section_diff = required_diff.get(section, {})
            for key in keys:
                if key not in section_diff:
                    continue
                change = section_diff[key]
                if key == 'stat' and not all(change[side] in (1, 3, 4) for side in ('before', 'after')):
                    continue
                observations[f'{section}.{key}'] = section_diff.pop(key)
            if not section_diff:
                required_diff.pop(section, None)
        if observations:
            print('Observed idle-state differences: ' + json.dumps(observations))
        require(not required_diff, 'Verification differences: ' + json.dumps(required_diff))
        print('Verified all 192 grouped fields, 30 SR slots, ordered SR/SRS, flow control, '
              'XYZ and stationary runtime checks against the fresh baseline.')


if __name__ == '__main__':
    os.umask(0o077)
    run()
