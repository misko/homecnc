"""Replay the November 2026 qualification against an in-memory TinyG serial peer."""
import json
import socket
import sys
import tempfile
import threading
from contextlib import contextmanager
from unittest.mock import patch

import controller_check as cc


def test_offline():
    evidence = cc.POST_FLASH_EVIDENCE
    settings = json.loads((evidence / 'post-settings.json').read_text())
    transcript = json.loads((evidence / 'post-transcript.json').read_text())
    status_line = next(row['received'] for row in transcript if row['request'] == '{"sr":null}')
    status = json.loads(status_line, object_pairs_hook=cc.PacketObject)['r']['sr']
    extra_reads = json.loads((evidence / 'post-checks.json').read_text())
    reads = {**extra_reads, **status, **cc.IDENTITY}
    reads.update({key: settings['sys'][key] for key in ('ex', 'rxm')})
    index = {key: number for number, key in enumerate(status, start=1)}
    name_by_index = {number: key for key, number in index.items()}
    slots = []
    writes = []

    def select_fields(names):
        slots[:] = [index[key] for key in names] + [-1] * (len(cc.SLOTS) - len(names))

    def serve(sock):
        with sock, sock.makefile('rwb', buffering=0) as stream:
            for line in stream:
                command = line.decode().strip()
                if command.startswith('{sr:{'):
                    fields = [entry.removesuffix(':t') for entry in command[5:-2].split(',')]
                    select_fields(fields)
                    writes.append(command)
                    key = 'sr'
                    value = json.dumps(dict.fromkeys(fields, True))
                else:
                    ((key, param),) = json.loads(command).items()
                    if param is not None:
                        if key in cc.REPORTING:
                            settings['sys'][key] = param
                        elif key in cc.SLOTS:
                            slots[int(key[2:])] = param
                        else:
                            raise AssertionError(key)
                        writes.append(command)
                        value = json.dumps(param)
                    elif key in ('sr', 'srs'):
                        # A dict would discard repeated fields from the migrated profile.
                        pairs = []
                        for number in slots:
                            if number == -1:
                                break
                            name = name_by_index[number]
                            pairs.append(json.dumps(name) + ':' + json.dumps(reads[name]))
                        value = '{' + ','.join(pairs) + '}'
                    elif key in cc.SLOTS:
                        value = str(slots[int(key[2:])])
                    else:
                        value = json.dumps((settings if key in settings else reads)[key])
                reply = ('{"r":{' + json.dumps(key) + ':' + value + '},"f":[2,0,14]}\n').encode()
                stream.write(b'{"sr":{"stat":1}}\n' + reply[:4])
                stream.write(reply[4:])

    @contextmanager
    def fake_connection(log):
        client, server = socket.socketpair()
        worker = threading.Thread(target=serve, args=(server,))
        worker.start()
        try:
            with client:
                yield cc.Controller(client.fileno(), log)
        finally:
            worker.join()

    def run(mode, directory):
        with patch.object(sys, 'argv', ['check', mode, directory]):
            cc.run()

    assert len(status.names) > len(status), 'Fixture must contain repeated status keys'
    with patch.object(cc, 'connection', fake_connection):
        for original_fields in (list(status), status.names):
            select_fields(original_fields)
            with tempfile.TemporaryDirectory() as directory:
                run('pre', directory)
                start_writes = len(writes)
                initial_slots = list(slots)
                select_fields(['stat', 'mpox', 'posz', 'vel'])
                settings['sys']['si'] = 200
                reads['stat'] = 3 if reads['stat'] == 1 else 1
                reads['pwr'] = {key: 0 for key in '1234'}
                run('restore', directory)
                assert len(writes) > start_writes + 1
                assert writes[start_writes] == '{"si":250}'
                assert slots == initial_slots
                count = len(writes)
                run('restore', directory)
                assert len(writes) == count
                print(f'Offline passed for {len(original_fields)} slots '
                      f'({len(set(original_fields))} unique), {count - start_writes} writes '
                      'on the first restore, zero on identical retry.')


if __name__ == '__main__':
    test_offline()
