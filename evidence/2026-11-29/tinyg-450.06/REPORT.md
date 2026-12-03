# OX TinyG v8 firmware update

The OX was updated from firmware 0.97 build **440.20** to **450.06** on November 29, 2026, Pacific time. After restart it reported board ID `5X0850-TMH`, hardware version 8, Ready, zero velocity and the spindle off. The operator confirmed the spindle was physically disabled during programming. [Controller replies](post-transcript.json) · [Startup banner](startup-transcript.json)

The FTDI adapter `DN00W958` connected the Pi to the board. XBoot++ 1.7 identified ATxmega192A3 signature `0x1e9744`. AVRDUDE 7.1 wrote the application and verified all 170,568 image bytes against the official prerelease HEX. The image’s SHA-256 matched Synthetos’s published checksum. The prior application readback matched the official production 440.20 HEX with erased padding, and its separate EEPROM backup contained the 440.20 build marker. [Release verification](release-verification.json) · [Programming log](program-avrdude.log) · [440.20 recovery download](../../../backups/grblpi5-tinyg-440.20-recovery.zip) · [Synthetos 450.06 release](https://github.com/synthetos/TinyG/releases/tag/450.06)

## Machine settings

All 188 fields from the live preflash capture were accounted for. 184 had identical reported values. Two differences were the firmware build and the documented Z-min change from 0 to 4 (probe mode). The other two were display precision on the unused B and C axes. The old EEPROM held a junction deviation of 0.01 for each, which the old report rounded to 0 and the new report displays as 0.0100. [Comparison](comparison.json) · [EEPROM values](legacy-junction-deviation.json) · [Firmware migration logic](https://github.com/synthetos/TinyG/blob/450.06/firmware/tinyg/config.c#L269-L300)

The two Y motors retain 40 mm/rev and opposed polarity. X retains 60 mm/rev and Z retains 8 mm/rev. G54 and G55 offsets, axis travel, soft-limit settings, XON/XOFF, and 5 kHz PWM calibration also match. The new firmware reports character receive mode (`rxm=0`). Its status reply includes the prior 11 fields plus path mode, machine positions and B/C work positions. [Machine settings](post-settings.json) · [Status report](post-status.json)

## Operator handoff

The ChiliPeppr Serial Port JSON Server service was restarted on the Pi. Gauss received HTTP 200 from port 8989 and the USB serial port was available. The six spindle and coolant queries used by CNCjs 1.14 all returned numeric values and success. This check covered the controller protocol. An end-to-end CNCjs session, motion, spindle operation and cutting on 450.06 are untested on this OX. [Protocol checks](post-checks.json) · [Upstream CNCjs regression test](https://github.com/synthetos/TinyG/blob/450.06/tests/hil/tests/bugs/test_e095_cncjs_connect.py)

**Manually re-establish work zero before the next job.** This OX has no physical homing switches. Automatic homing cannot establish its position, and the saved work offsets alone cannot locate the tool after a controller reset.

