# SMW3D OX CNC

This repository documents the shop’s SMW3D OX as configured on December 3, 2026 (UTC). A Raspberry Pi 5 runs CNCjs and sends G-code over USB to a TinyG v8. TinyG controls the spindle output and four stepper motors on three axes. CAD/CAM runs on the operator’s workstation. [Current controller readback](configs/tinyg/current.json) · [Pi services and scripts](services/README.md) · [Hardware and tooling](docs/shop-hardware.md)

## Connect from the shop

Open [CNCjs on the shop network](https://192.168.1.185:8000/) and sign in with the shop account. Compare the local HTTPS certificate against the [archived public certificate](references/grblpi5-cncjs.crt) when first connecting. In the CNCjs Connection widget, choose **TinyG** and **115200 baud**, turn hardware flow control off, then open the FTDI port ending in `DN00W958-if00-port0`. The deployed serial driver enables XON/XOFF for this adapter.

| Component | Installed setup |
|---|---|
| Host | `grblpi5`, Raspberry Pi 5 Model B, 4 GiB, 64-bit Debian 12 Bookworm. Ethernet connects it to the shop LAN. |
| Sender | CNCjs 1.14.0 with Node.js 24.22.3. A systemd service starts it on loopback port 8001 at boot. Stunnel exposes the shop HTTPS interface on port 8000. |
| Webcam | Innomaker USB camera with µStreamer, a token-checking proxy and HTTPS on port 8002. The camera services also start at boot. |
| Motion controller | Synthetos TinyG v8, firmware 0.97 build **450.06**. An FTDI FT230X connects over USB. The former ChiliPeppr SPJS 1.96 service is installed and disabled. |
| Mechanics | Belt-driven X and dual Y, leadscrew Z, HXXJ GS52 spindle as identified by the operator. This machine has no physical homing switches. |

## Axes, holding torque and work zero

![Zero-position webcam image with the spindle body in pink, Y rail in cyan and X gantry in gold](docs/work-zero-2026-12-02-annotated.png)

[Original webcam frame](docs/work-zero-2026-12-02.jpg) · [Transparent annotated image](docs/work-zero-2026-12-02-annotated.png) · [Indexed pixel mask](docs/work-zero-2026-12-02-mask.png)

All three images use the original **1280 × 720** pixel grid. Coordinates below start at the top-left corner, with x increasing rightward and y downward. The colored regions are hand-traced estimates of the visible surfaces. The operator identified the spindle body. Its cutter tip is obscured.

| Mask index | Component | Color | Sample pixel (x, y) |
|---:|---|---|---|
| 0 | Unlabeled, including other machine parts and background | Transparent | — |
| 1 | Spindle body | Pink `#F27CB0` | (110, 114) |
| 2 | Y-axis side rail | Cyan `#45D5D8` | (620, 66) |
| 3 | X-axis gantry beam | Gold `#FFBF52` | (85, 550) |

<details>
<summary>How the reference image was made</summary>

The built-in image generator supplied a transparency mask. Its opacity was scaled to the original camera grid and refined at the edges. The visible hardware colors come from the original JPEG. The indexed PNG contains only the three traced regions and the unlabeled class, so callout text and leaders never enter the pixel labels.

The background extraction used this prompt.

> Image 1 is the edit target, a 1280x720 still from a fixed shop camera. Remove the wood, floor and workshop background to transparency, keeping only the visible OX CNC frame, carriage, electronics and attached wiring. Keep every visible rail, fastener, cable and motor in its original image position, scale, perspective, edge cropping and color. Same full 16:9 composition. Preserve cropped parts exactly as photographed. This is for technical pixel annotation, so do not invent a spindle or cutter, extend frame edges, straighten rails, crop, add labels, shift the hardware, or redesign anything. Transparent holes between rails.

</details>

The webcam captured this reference on December 2, 2026 at 6:21:38 p.m. Pacific. Five seconds later, CNCjs displayed **X 0, Y 0, Z 0 mm** in both G54 work coordinates and machine coordinates. The photo records the gantry position for this setup. Re-establish the tool-tip datum at the workpiece when setting up a job.

From the operator’s side, the intended spindle motion is **X+ right, Y+ away, Z+ up**. The operator observed X+ moving left before the December 3 change. Motor 3 polarity was reversed and read back on the controller. Physical X travel still needs an operator jog check. With the spindle off and clearance in both directions, select a 1 mm increment and check X+ once. Verify both XY directions and re-establish the work origin at the physical datum used in CAM before cutting.

| TinyG output | Axis | Travel per motor revolution | Microsteps | Polarity (`po`) |
|---|---|---:|---:|---:|
| 1 | Y | 40 mm | 8 | 0 |
| 2 | Y | 40 mm | 8 | 1 |
| 3 | X | 60 mm | 8 | 0 |
| 4 | Z | 8 mm | 4 | 1 |

All four motors have power mode 2 (energized during a machining cycle), with a shared `mt=900` second idle timeout. Support the Z assembly if removing power could let it drop. G54 read zero on all axes at capture. The operator established XY travel of **X 0–780 mm and Y 0–720 mm** from machine zero. TinyG stores these maxima in `xtm` and `ytm`. At the [far corner](evidence/2026-12-02/xy-maximum.json), the controller reported X 780, Y 720 mm. XY soft limits are enabled. An out-of-bounds jog or job move raises a soft-limit alarm when the affected axis has a valid machine reference. Re-establish the XY machine reference after a reset or loss of position. Z is unrestricted pending measurement with a bit installed. Its former 0–75 mm range is recorded in Git. See [controller capture notes](configs/tinyg/README.md).

### Maximum-position webcam reference

![OX at maximum XY travel with the spindle body in pink, Y rail in cyan and X gantry in gold](docs/xy-maximum-2026-12-02-annotated.png)

At the **X 780, Y 720 mm** corner on December 2, 2026 at 6:49:07 p.m. Pacific, CNCjs reported **X 780, Y 719.999, Z 0 mm** in both machine and G54 work coordinates immediately before and after the webcam request. Both readings showed zero velocity and the spindle off. [Capture readings](evidence/2026-12-02/xy-maximum-webcam.json)

The mask uses the same 1280 × 720 grid and class indices as the zero reference. Sample pixels are **(1142, 536)** for the spindle body (1, pink), **(620, 66)** for the Y rail (2, cyan), and **(1105, 175)** for the X gantry (3, gold). [Original webcam frame](docs/xy-maximum-2026-12-02.jpg) · [Transparent annotated image](docs/xy-maximum-2026-12-02-annotated.png) · [Indexed pixel mask](docs/xy-maximum-2026-12-02-mask.png)

<details>
<summary>Maximum-frame background extraction</summary>

The annotated PNG uses the original camera pixels with an opacity mask from the built-in image generator. The three colored regions were traced on the original pixel grid.

> Background extraction for a pixel-registered CNC reference. The only edit target is this 1280x720 fixed webcam image at maximum XY travel. Isolate the original visible aluminum perimeter and bed crossbars, broad X gantry running diagonally down the right, upper fixed Y rail, actual cylindrical spindle and its bracket at the bottom-right including its nose, attached electronics and wiring. Remove the garage floor, all wood, workpiece boards, bottles, floor objects and items outside and between the rails so that these areas have genuine alpha transparency. Keep every part of the machine at its exact original screen position with the full 16:9 camera canvas, original scale, lens curvature, view, crop, colors, and shadows on the machine. No text, highlighting, invented bit, new geometry, bottom bars, extra parts, straightened rails or rearrangement. No drop shadow.

</details>

### Center-position webcam reference

![OX at the center of XY travel with the spindle body in pink, Y rail in cyan and X gantry in gold](docs/xy-center-2026-12-02-annotated.png)

The OX moved from the maximum corner to the center with `G53 G1 X390 Y360 F1200`. At 6:57:46 p.m. Pacific on December 2, 2026, CNCjs reported **X 390, Y 360, Z 0 mm** in both machine and G54 work coordinates immediately before and after the webcam request. Both readings showed zero velocity and the spindle off. After capture, TinyG read back the previous G0 motion mode and F0 feed setting. [Capture readings](evidence/2026-12-02/xy-center-webcam.json)

The annotation uses the original 1280 × 720 camera pixels with the background removed. In the indexed mask, **(508, 199)** marks the spindle body (1, pink), **(382, 90)** the Y rail (2, cyan), and **(828, 445)** the X gantry (3, gold). Coordinates are measured from the upper-left corner. [Original webcam frame](docs/xy-center-2026-12-02.jpg) · [Transparent annotated image](docs/xy-center-2026-12-02-annotated.png) · [Indexed pixel mask](docs/xy-center-2026-12-02-mask.png)

### X780 Y0 and X0 Y720 webcam references

On December 2, 2026, CNCjs reported the coordinates below in both machine and G54 work coordinates immediately before and after each photo. All four readings showed zero velocity and the spindle off.

| Position (mm) | Capture time (Pacific) | Reference files |
|---|---|---|
| **X 780, Y 0, Z 0** | 7:06:41 p.m. | [Annotated PNG](docs/x780-y0-2026-12-02-annotated.png) · [Original JPEG](docs/x780-y0-2026-12-02.jpg) · [Indexed mask](docs/x780-y0-2026-12-02-mask.png) · [CNCjs readings](evidence/2026-12-02/x780-y0-webcam.json) |
| **X 0, Y 720, Z 0** | 7:08:03 p.m. | [Annotated PNG](docs/x0-y720-2026-12-02-annotated.png) · [Original JPEG](docs/x0-y720-2026-12-02.jpg) · [Indexed mask](docs/x0-y720-2026-12-02-mask.png) · [CNCjs readings](evidence/2026-12-02/x0-y720-webcam.json) |

The X780 Y0 frame shows the carriage and wiring at the lower-left edge. The spindle body is outside the frame, so its mask contains no spindle pixels (class 1). The X gantry is marked at **(90, 380)**. At X0 Y720, part of the spindle body is visible at **(881, 22)** and the X gantry is marked at **(1105, 175)**. Both images mark the same fixed Y rail at **(620, 66)**. Pixel coordinates start at the upper left of each 1280 × 720 frame.

## Shop records

| Record | What it contains |
|---|---|
| [OX small-format assembly manual](manuals/README.md) | Illustrated 37-page PDF, editable OpenDocument version and checksums. |
| [Hardware and tooling notes](docs/shop-hardware.md) | Belt lengths and pitch checks, spindle and collet identification, tool reach for hardwood, Festool CT 15 connection and measured vs. outstanding fit checks. |
| [Limit-switch notes (PDF)](references/SMW3D-OX-Limit-Switch-Notes.pdf) · [Editable notes](references/SMW3D-OX-Limit-Switch-Notes.odt) | Switch references for a potential retrofit. |
| [Earlier shopping list](references/OX-Amazon-Shopping-List.pdf) | Dated selection of shop supplies. Check sizes against the installed machine and recheck availability before ordering. |
| [Pi services](services/README.md) | Installed systemd units, HTTPS configuration, webcam proxy, CNCjs dependency lock and the deployed adapter-specific flow-control patch. |
| [Controller tools](tools/README.md) | Capture and verify settings through CNCjs. The [offline qualification test](tools/qualification/README.md) replays the reporting checks. |
| [Firmware update record](evidence/2026-11-29/tinyg-450.06/REPORT.md) · [440.20 recovery bundle](backups/grblpi5-tinyg-440.20-recovery.zip) | Upgrade verification, application and EEPROM backups, and the original controller settings. Recovery data predates the motor and work-offset changes. |
| [CNCjs tests on 450.06](evidence/2026-11-29/cncjs-450.06/REPORT.md) · [440.20 comparison](evidence/2026-11-29/cncjs-test/REPORT.md) | Sender handshakes, flow-control comparison and sixty read-only checks per 450.06 trial. |
| [Historic board configuration](references/2018-12-10_19t21t46_tinyG_449.01.conf) · [Original setup references](references/RESOURCES.md) | December 2018 settings for this board, manufacturer guides and the ChiliPeppr/JSCut workflow. |
| [Platform inventory](evidence/2026-11-29/inventory/platform.txt) · [CNC installation commands](evidence/2026-11-29/inventory/cnc-install-history.txt) · [Stack review](STACK-REVIEW.md) | Original Pi software, how the serial bridge was installed and the comparison preceding the CNCjs deployment. |

The owner retains the raw Pi archives and complete shell history privately on gauss. A replacement Pi needs its own service credentials and private keys. The [service notes](services/README.md) identify the required inputs.
