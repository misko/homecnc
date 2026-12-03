# OX reference material

The [December 2018 TinyG dump](2018-12-10_19t21t46_tinyG_449.01.conf) is a byte-for-byte copy of the file supplied with this machine. It is a historical settings report. The [live November 2026 capture](../evidence/2026-11-29/controller/README.txt) records the same board before its firmware upgrade. The [December 2026 settings](../configs/tinyg/current.json) include the subsequent motor changes.

| Supplied resource | What it explains |
|---|---|
| [Synthetos OX CNC guide](https://github.com/synthetos/TinyG/wiki/OX-CNC-TinyG-Guide) | Describes the dual-Y OX, belt and leadscrew travel, and spindle PWM or manual control. Its example motor order is X/Y/Y/Z. The live board uses Y/Y/X/Z. |
| [Synthetos G-code reference](https://github.com/synthetos/TinyG/wiki/Gcode-Support) | Defines motion, coordinates, spindle and other commands. Check build-specific annotations against the installed firmware build. For the supplied example, M03 requests clockwise spindle operation and S5000 requests 5,000 RPM. |
| [Thomas Shue's OX tutorial, part 3](https://www.youtube.com/watch?v=LqTZ6UkHQIQ) | The creator describes an OX/TinyG workflow with ChiliPeppr and JSCut. The archive includes [publisher metadata](ox-tinyg-tutorial.json) and a link to the video. Captions were unavailable for a step-by-step review. |

JSCut is browser-based CAM. It creates toolpaths and G-code upstream of the sender. The author describes it as feature-frozen. The original workflow used the ChiliPeppr workspace to send G-code via SPJS. [JSCut project](https://github.com/tbfleming/jscut) · [Synthetos ChiliPeppr guide](https://github.com/synthetos/TinyG/wiki/Chilipeppr)

The review date was November 29, 2026, Pacific time. The Synthetos wiki repository HEAD was `f3b68ab7f8fc1612d85029e633b1de09d2ee3e4c`. The [release metadata](release-metadata.json) records the exact sender versions, upstream source URLs and CNCjs container digest used for the comparison. The [stack review](../STACK-REVIEW.md) links the versioned code that determines connection behavior.

The repository includes firmware from Synthetos. The tagged source, build files and original notices are available for [TinyG 450.06](https://github.com/synthetos/TinyG/tree/450.06/firmware) and [TinyG 440.20](https://github.com/synthetos/TinyG/tree/440.20/firmware). The [firmware license](licenses/TinyG-firmware-GPL-2.0.txt) accompanies the archived images.
