# Historical CNCjs connection check

This tool captured how CNCjs 1.14.0 changed the reporting settings on this OX after its upgrade to TinyG 450.06. The [test report](../../evidence/2026-11-29/cncjs-450.06/REPORT.md) records the results on November 29, 2026.

## Replay offline

From the repository root, run `python3 tools/qualification/test_offline.py` on Linux with Python 3.9 or later. The test connects to a local socket pair and uses the archived post-flash settings, raw status response and idle checks. It exercises both a report with unique fields and the migrated report with repeated fields, then checks that an identical restore issues zero writes. No hardware or privileges are required.

## Original serial procedure

The historical command was `python3 tools/qualification/controller_check.py MODE RUN_DIRECTORY`. Each test pair used a fresh private directory. The Pi needed read/write access to the FTDI device and either root or permission to run `sudo -n fuser` to check ownership. During each mode the serial port must be free, the machine stationary with an empty planner, and the spindle and coolant off. Disconnect the CNCjs serial session and any other serial clients before running a mode. The script takes an exclusive 115200-baud connection with software flow control and checks the recorded FTDI path, TinyG board identity and build.

1. **pre** reads the controller, compares it with the archived post-flash configuration, and saves the baseline and raw transcript. Once it exits, the sender can connect for the test.
2. **post** reads the idle controller after the sender disconnects and records the differences from the same run’s baseline.
3. **restore** writes any changed reporting parameters and restores the baseline report selection, then reads everything back. When field names repeat, it restores the individual numbered slots to preserve the duplicates and their order. Inspect the saved difference to see changes to other settings, which this command cannot restore.

The default reference is [the original post-flash settings](../../evidence/2026-11-29/tinyg-450.06/post-settings.json). Subsequent motor configuration changes make this snapshot historical. For a new qualification, `--reference PATH` accepts a separately verified grouped settings file for that machine and test. All modes must use the same reference and run directory. The script rejects an unexpected pretest configuration. Keep the originating baseline with its run.
