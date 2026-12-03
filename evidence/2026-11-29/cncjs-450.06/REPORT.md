# CNCjs 1.14.0 on OX firmware 450.06

On November 29, 2026, CNCjs connected to the physical TinyG v8 (`5X0850-TMH`) over the Pi’s FTDI port at 115200 baud. Stock CNCjs received successful replies to all 17 startup commands. It requested 35 status fields in a 246-character selector. The board accepted the request and returned 29 fields, including machine XYZ, work XYZ, and arc distance mode (`admo`). It omitted the six unsupported tool-offset fields (`tofx` through `tofc`). [Stock session analysis](stock-analysis.json) · [Stock serial and client events](stock.json)

| Test | Earlier 440.20 result | 450.06 result |
|---|---|---|
| Stock status selection | Error 100 at `admo`. The old report stayed active. | Status 0. The full CNCjs selector worked. |
| Spindle and coolant reads | Six error 100 replies. | Six successful numeric zero replies. CNCjs reported M5 and M9 while idle. |
| Position display | Stock machine XYZ lacked serial evidence. A shortened report worked in the patched sender. | CNCjs received machine XYZ (0, 0, 0) and G54 work XYZ (−360, −230, 0) mm. Both matched six independent reads on the idle board. |
| End of handshake | The earlier patched trial missed the final power, queue, and status replies in its sample window. | Both new trials received all three within the 6.4-second startup sample, with 32 available planner slots. |

The previous comparison used the same sender version. The two new trials used the same stock status selection. The second trial enabled XON/XOFF in the sender for this FTDI adapter. Linux reported both software flow-control flags off during the stock session and both on in the second session. The board used `ex=1` throughout, and RTS/CTS was off in both trials. The matching profile preserves full telemetry and aligns the host with the machine’s flow-control setting. [Earlier 440.20 test](../cncjs-test/REPORT.md) · [Flow-control change](flow-control.diff) · [Second session analysis](flow-analysis.json)

Each trial also ran ten rounds of six read-only requests through CNCjs, one request at a time. All 60 replies in each trial matched independent readings for status, queue availability, machine coordinates, and spindle enable. This exercises the actual sender, USB connection and controller parser at idle. Sustained G-code streaming, pause/resume under load, physical spindle operation and cutting remain untested. [Second serial and client trace](flow.json) · [Independent pretest readings](baseline.json)

After each connection, the original reporting interval and status selection were restored. Direct controller readback verified all 192 grouped fields and all 30 report slots, including repeated entries in the migrated list. The temporary CNCjs server was stopped and the existing ChiliPeppr bridge answered on port 8989. [After stock session](stock-restored.json) · [After flow-control session](flow-restored.json)

