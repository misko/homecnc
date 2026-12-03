# Current TinyG settings

[current.json](current.json) records the running TinyG v8 (ID `5X0850-TMH`, build 450.06) at 6:36:16 p.m. Pacific on December 2, 2026 (02:36:16 UTC on December 3). The `settings` object contains 192 fields in 21 groups. The `status_report` object contains the names and instantaneous values returned by `srs` during this capture. Positions, velocity and spindle state describe that instant.

The authorized X reversal changed motor 3 from `3po=1` to `3po=0`. Its axis map remained `3ma=0` (X). A subsequent controller read confirmed the value. The two Y motors now report `1po=0` and `2po=1`. Z reports `4po=1`. Mode 2 is set for all four motors and `sys.mt` is 900 seconds. The [November post-flash snapshot](../../evidence/2026-11-29/tinyg-450.06/post-settings.json) predates the polarity, power and work-offset changes.

## XY machine travel

The operator identified the positive travel endpoints as X 780 mm and Y 720 mm from machine zero. With G21 active, we changed `xtm` from 150 to 780 and `ytm` from 150 to 720. A fresh readback of all 192 grouped settings confirmed those were the only two changes. X and Y minima are both 0 mm. The configured Z range is 0–75 mm. Soft limits are disabled (`sl=0`), so the stored endpoints do not stop a jog or a job.

At the operator-identified far corner, TinyG reported X 780, Y 720, Z 0 mm in both machine and G54 work coordinates. CNCjs reported X 780, Y 719.999, Z 0 mm. Both reported zero velocity, and the active work offset was zero on all axes. These are controller readings at the operator’s endpoint. [Corner readback](../../evidence/2026-12-02/xy-maximum.json)

Use this file as a comparison reference. Read the target controller identity and review individual settings before a restore. A work origin depends on the physical setup. With no homing switches, establish that datum manually after a reset, loss of position or axis reversal.

The clockwise spindle map is 0–10,000 commanded RPM over 0–100% duty at 5 kHz. `M3 S5000` requests clockwise rotation at 50% duty and `M5` requests stop. Measured shaft RPM and behavior under load require a separate check. The [shop notes](../../docs/shop-hardware.md) record the reported dropout at 9,000–10,000.
