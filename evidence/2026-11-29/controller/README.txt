Live TinyG configuration — SMW3D OX on grblpi5

Captured 2026-11-30T00:02:57.333681+00:00 from /dev/serial/by-id/usb-FTDI_FT230X_Basic_UART_DN00W958-if00-port0 at 115200 baud.
The controller identified itself as 5X0850-TMH, hardware v8, firmware 0.97, build 440.20.

settings.json combines the 188 returned configuration values across 21 groups.
The controller's full-settings request on this firmware omitted spindle PWM, so the p1 group was fetched separately.
all-settings.raw.jsonl and spindle-pwm.raw.jsonl preserve both serial replies byte for byte. Every settings frame returned status 0 (OK).
status-at-capture.raw.jsonl holds the separate runtime status report and identifies its selected fields.
capture-transcript.json records each query and reply. The informational M115 protocol probe returned unsupported M-code (132) on this firmware. The subsequent JSON configuration queries succeeded in the controller's existing JSON mode.

These are reports. They include board identity and read-only parameters. For restoration, compare each configurable value with the destination controller and apply only writable settings using TinyG tools appropriate to its firmware. Reported positions in the recorded status refer to the capture moment. This backup contains the settings available from the running controller, not a programmer-level firmware or EEPROM image.
