'use strict';

const { timingSafeEqual } = require('node:crypto');
const { readFileSync } = require('node:fs');
const http = require('node:http');
const { join } = require('node:path');
const { pipeline } = require('node:stream');

const token = readFileSync(join(process.env.CREDENTIALS_DIRECTORY, 'stream-token'), 'utf8').trim();
const streamPath = Buffer.from('/live/' + token + '/stream');

const server = http.createServer({ headersTimeout: 10000, requestTimeout: 10000 }, (request, response) => {
    const requestPath = Buffer.from(request.url);
    if (request.method !== 'GET' || requestPath.length !== streamPath.length ||
        !timingSafeEqual(requestPath, streamPath)) {
        response.writeHead(404).end();
        return;
    }

    const cameraRequest = http.get('http://127.0.0.1:8003/stream', { agent: false }, (camera) => {
        if (camera.statusCode !== 200) {
            camera.resume();
            response.writeHead(503).end();
            return;
        }

        response.writeHead(200, {
            'Content-Type': camera.headers['content-type'],
            'Cache-Control': 'no-store',
            'Referrer-Policy': 'no-referrer',
        });
        pipeline(camera, response, () => {});
    });

    response.once('close', () => cameraRequest.destroy());
    cameraRequest.setTimeout(10000, () => cameraRequest.destroy());
    cameraRequest.once('error', () => {
        if (!response.headersSent && !response.destroyed) {
            response.writeHead(503).end();
        }
    });
});

server.maxConnections = 16;
server.listen(8004, '127.0.0.1');
