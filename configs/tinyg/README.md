# Current TinyG settings

[current.json](current.json) records the running TinyG v8 (ID `5X0850-TMH`, build 450.06) at 6:45:04 p.m. Pacific on December 2, 2026 (02:45:04 UTC on December 3). The `settings` object contains 192 fields in 21 groups. The `status_report` object contains the names and instantaneous values returned by `srs` during this capture. Positions, velocity and spindle state describe that instant.

The authorized X reversal changed motor 3 from `3po=1` to `3po=0`. Its axis map remained `3ma=0` (X). A subsequent controller read confirmed the value. The two Y motors now report `1po=0` and `2po=1`. Z reports `4po=1`. Mode 2 is set for all four motors and `sys.mt` is 900 seconds. The [November post-flash snapshot](../../evidence/2026-11-29/tinyg-450.06/post-settings.json) predates the polarity, power and work-offset changes.

## XY machine travel

TinyG enforces **X 0–780 mm and Y 0–720 mm** in machine coordinates. The global soft-limit switch is on (`sl=1`). The operator identified the XY endpoints from machine zero. Both axes reported a valid machine reference when enforcement was enabled.

Z has equal endpoints (`ztn=0`, `ztm=0`), which excludes it from soft-limit checks. Its previous configured range was **0–75 mm**. The shop will establish usable Z travel and the workpiece datum with a bit installed. The [readback before enforcement](../../evidence/2026-12-02/xy-maximum.json) preserves the previous Z settings.

After updating the controller, all 192 grouped settings were compared with the immediately preceding snapshot. Only `sl` (0 → 1) and `ztm` (75 → 0) changed. An offline test of the installed firmware’s limit check accepted all four corners and returned status 220 for coordinates 0.001 mm beyond each edge. No physical overtravel was commanded. [TinyG 450.06 limit check](https://github.com/synthetos/TinyG/blob/0d8589e55080be6897364bbe0adea40421bd0981/firmware/tinyg/canonical_machine.c#L647-L673)

At the operator-identified far corner, TinyG reported X 780, Y 720, Z 0 mm in both machine and G54 work coordinates. CNCjs reported X 780, Y 719.999, Z 0 mm. Both reported zero velocity, and the active work offset was zero on all axes. These are controller readings at the operator’s endpoint. [Corner readback](../../evidence/2026-12-02/xy-maximum.json)

### Restoring the XY machine reference

TinyG skips soft-limit checks on unreferenced axes. After a reset or loss of position, this switchless OX needs a manual machine reference before relying on XY limits. With the spindle off, locate the actual, repeatable XY minimum. Once the machine is stationary at that point, send `G28.3 X0 Y0` to assign machine zero there. Read `{"hom":null}` in the CNCjs console and confirm `x=1` and `y=1`. Set the G54 work origin separately for the job. [TinyG manual referencing](https://github.com/synthetos/TinyG/wiki/Homing-and-Limits-Description-and-Operation)

Use the captured settings as a comparison reference. Verify the target controller identity and review individual settings before a restore.

The clockwise spindle map is 0–10,000 commanded RPM over 0–100% duty at 5 kHz. `M3 S5000` requests clockwise rotation at 50% duty and `M5` requests stop. Measured shaft RPM and behavior under load require a separate check. The [shop notes](../../docs/shop-hardware.md) record the reported dropout at 9,000–10,000.
