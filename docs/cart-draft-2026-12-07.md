# Draft purchase checklist — 7 Dec 2026

NOT a verified or approved cart. User owns 2 standard TI-84 Plus. No soldering equipment. Camera internal goal, C3 typed-text fallback, Sunday Dec13. Candy-Ho and JJ excluded.

## Hardware and tools to cover
- 2 ESP32-C3 SuperMini (pin headers preferably unsoldered for internal fit).
- 1 classic AI Thinker ESP32-CAM OV2640 WITH removable CAM-MB USB programmer. Programmer stays outside final assembly. Confirm USB connector and cable. Classic ESP32 not drop-in for S3 firmware.
- BSS138 bidirectional level shifter modules (pack5 okay); verify rails and actual TI pullup voltage BEFORE connection. No unconditional direct wiring under absolute maximum rating.
- 2 breadboards and Dupont MM/MF/FF assortment. Fine insulated flexible hookup wire for final internal assembly (28–30AWG signal; suitable heavier wire for power).
- 2.5mm TRS 3-pole cable/plug for bench, not TRRS. Continuity map conductors, never trust colours.
- MiniUSB data cable TI-to-Mac; USB-C data cable for C3; correct USB data cable CAM-MB (often microUSB; inspect listing). Mac adapter if cable needs USB-A.
- Multimeter incl battery and probes.
- Precision Torx T6 narrow shaft and Phillips PH00, nylon opening picks. Exact screw fit must be checked, do not force.
- Temperature-controlled soldering iron 220V, fine conical/chisel tip, safe stand and brass wool/sponge. Electronics solder (not plumbing solder), electronics flux, desoldering braid, side cutters, wire stripper, tweezers, helping hands. Eye protection, ventilated heat-resistant workspace.
- Kapton/electrical insulating tape, heatshrink, nonconductive mounting material; caliper for fit. No conductive material or uncontained modelling putty against PCB.
- Resistor assortment for interface as verified design; decoupling capacitors if power design needs them.

## Unresolved procurement hinges (DO NOT CLAIM internal readiness)
1. Internal power is NOT solved. USB bench power is not autonomous internal power. NiMH cells are not a regulator, AAA WiFi peak load/runtime unvalidated. Need compatible regulated supply, peak-current capability and fit; LiPo needs protection+charger+matching regulator, and verified dimensions/stock. Do not source random LiPo/charger combinations.
2. Camera PCB full installed dimensions incl soldered headers, lens, wiring, insulation and camera orientation unknown. One 27x41 rectangle or 7mm clearance does not establish fit. No speculative FPC extension purchase without connector/pitch/contact-orientation/pinout confirmation.
3. Delivery CP1617 dates and actual cart/login unknown after restart. Historic prices/links are leads only.
4. Firmware port for C3 and classic ESP32-CAM required; no guaranteed Sunday success.

Existing leads in chat: C3 MLA47982613; ESPCAM+CAMMB MLA2075690332; BSS138 MLA2072186119; Dupont MLA2040135827; miniUSB MLA53380799; multimeter MLA27331438; T6 MLAU4958020424; PH00 MLAU296392600. Verify exact seller/offering.
