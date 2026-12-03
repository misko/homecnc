# SMW3D OX hardware and tooling

The OX has belt drive on X and both sides of Y, and a leadscrew on Z. The machine’s TinyG motor order is **Y, Y, X, Z**. An X motion fault cleared after loose wiring was fixed. The operator confirmed that this machine has no homing switches. Manually establish the work origin at the same physical point chosen in CAM. After a reset or loss of position, re-establish that origin before running a job. [Synthetos OX guide](https://github.com/synthetos/TinyG/wiki/OX-CNC-TinyG-Guide) · [TinyG coordinate systems](https://github.com/synthetos/TinyG/wiki/Coordinate-Systems)

## Mechanical manuals and belts

The cover of the **Small Format OX Build Instructions** identifies Rev. 4, August 20, 2015. Its public archive filename contains `rev_5`. Page 30 calls for one 650 mm X belt and two 780 mm Y belts for the small-format kit. The ends clamp in the extrusion. Page 36 specifies 20-tooth pulleys. GT3 was an upgrade in this edition and appeared as standard in the later kit description. The replacement lengths depend on the physical frame size. [Small-format manual (PDF)](https://smw3d-ox.makerforums.info/assets/documents/Small_Format_OX_Build_instruction_rev_5.pdf) · [SMW3D's later build and R4.5 attachment](https://builds.openbuilds.com/builds/smw3d-ox.7062/) · [Large-format and Z assembly manuals](https://smw3d-ox.makerforums.info/)

| Axis | December 2018 configuration | November 2026 configuration | Implied pitch with a direct-drive, 20-tooth pulley |
|---|---:|---:|---|
| X | 60 mm/rev | 60 mm/rev | 3 mm |
| Both Y motors | 60 mm/rev | 40 mm/rev | 3 mm in the older configuration, 2 mm in the newer configuration |
| Z | 8 mm/rev | 8 mm/rev | Leadscrew |

Check the installed belts before buying spares or changing calibration. Measure from the center of tooth 1 to the center of tooth 11. A 20 mm span means 2 mm pitch and a 30 mm span means 3 mm pitch. Count the pulley teeth and measure the belt width independently. The historical OpenBuilds belts in both pitches were 5 mm wide. The controller settings record commanded travel per turn. The operator identified X 780 and Y 720 mm as the positive travel endpoints from machine zero. Installed belt pitch and tool clearance still need shop measurements. [Travel readback](../evidence/2026-12-02/xy-maximum.json) [OpenBuilds belt specifications](https://www.makertechstore.com/products/timing-belts)

The later Hobby-Fab build guide shows the X and Y switch brackets and the revised Z plate. Its electronics section covers other controller options, including GRBL. Use the TinyG wiring and input definitions for this machine if fitting switches. [Hobby-Fab illustrated guide, pp. 7–8, 23, 32–34 and 42](https://www.manualslib.com/manual/1489190/J-Tech-Hobby-Fab-Ox.html) · [TinyG homing and limit inputs](https://github.com/synthetos/TinyG/wiki/Homing-and-Limits-Description-and-Operation)

## Spindle and tooling

The operator identified the spindle as **HXXJ GS52**. The nominal 400 W GS52 model uses a 52 mm body and an ER11 holder. Shop photos show an ER-style insert inside a hex nut. The installed bore marking was unreadable. With spindle power disconnected, a removed ER11 insert can be identified by its 18 mm length and 11.5 mm maximum diameter. Use a 6.35 mm (¼″) collet for the ¼″ shanks below. For tool changes, hold the silver shaft flats and turn the black nut with a second wrench. Common sizes are 13 mm and 17 mm respectively. Verify the flats on the installed holder. [GS52 model listing](https://www.lilly-electronics.com/products/dc-spindle-motor-52mm-400w-3000-12000r-cnc-engraver-12v-48v-cutter-marker) · [REGO-FIX dimension drawing](https://www.damencnc.com/userdata/file/4561_Single_ER_11_Collet_7.00-6.50mm_Swiss_Quality.pdf) · [ER11 wrench sizes](https://pwncnc.com/products/spindle-wrench) · [ER11 collet installation](https://docs.sainsmart.com/article/71o3ovbbet-how-to-install-the-er-11-collet)

The captured TinyG clockwise spindle mapping spans 0–10,000 commanded RPM and 0–100% duty at 5 kHz. The operator observed smooth running at an 8,000 RPM command. At 9,000 and 10,000, the spindle pulsed briefly and stopped, both from rest and when increasing from 8,000. A high-pitched sound stopped immediately on an M5 even while the shaft coasted. These are observations of the commanded speed and drive response. Actual shaft RPM, the cause of the dropout and reliable performance under load remain unmeasured. [TinyG G-code support](https://github.com/synthetos/TinyG/wiki/Gcode-Support)

| Cutter considered | Cutting diameter | Cutting length | Shank | Intended use |
|---|---:|---:|---:|---|
| [Yonico 31217-SC, two-flute upcut](https://www.precisionbits.com/1-4-dia.-2-flute-upcut-spiral-end-mill-cnc-router-bit-1-4-shank-yonico-31217-sc.html) | ¼″ | 1¾″ | ¼″ | Reach through 1½″ hardwood from one face in successive shallow passes. Check Z clearance with the 4″ overall tool installed. |
| [Yonico 31215-SC, upcut](https://www.precisionbits.com/cnc-router-bit-up-cut-solid-carbide-1-4-x-1-x-1-4-x-2-1-2-yonico-31215-sc.html) | ¼″ | 1″ | ¼″ | Shorter profile cutter, including a registered, two-sided setup for 1½″ stock. |
| [Yonico 32210-SC, downcut](https://www.precisionbits.com/cnc-router-bit-down-cut-solid-carbide-1-8-x-1-2-x-1-4-x-2-yonico-32210-sc.html) | ⅛″ | ½″ | ¼″ | Shallow pockets and clean top edges in plywood. |

These cutters were researched for this machine. Successful hardwood through-cuts and validated feeds and speeds have yet to be recorded.

## Festool CT 15 dust collection

The proposed **Genmitsu DS52** shoe includes a removable brush. Its collar needs 20 mm of exposed 52 mm spindle body below the mount. The shoe accepts a 32 mm outside-diameter tube inside its port or a 38 mm inside-diameter cuff over it. Measure the Festool cuff at the tool end. Its 27/32 mm hose designation describes the hose taper. If needed, a **Fernco PTC-150** flexible coupling spans approximately 31.8–41.9 mm outside diameter on either side and could join the cuff to the 38 mm port. This combination has yet to be fitted on the OX. Support the hose above the gantry and check shoe-to-stock and clamp clearance at the deepest programmed cut. [Dust shoe fitting guide](https://www.sainsmart.com/blogs/news/genmitsu-dust-shoe-for-52mm-spindle-motor) · [CT 15 hose](https://www.festoolusa.com/products/dust-extractors/dust-extractors-for-cleaning/578441---ct-15-hepa-us) · [Coupling dimensions](https://www.fernco.com/specs/tc-150)
