# End-to-end build and purchase gates — 7 Dec

Goal: first internal camera prototype; C3 typed-text fallback; 2 owned TI84 Plus; receiving items <=Dec9. Receiving components does not guarantee Sunday readiness.

## Stages and minimum materials
1. Preserve working calculator: back up programs/data, test both existing TIs and their USB transfers before modification; keep second intact until first link works. TI miniB DATA cable, Mac; check OS support of TI transfer software, not merely cable.
2. Opening/measurement: narrow TorxT6 + correct Phillips (PH0/PH00 actual fit), plastic pick, ruler/caliper. No force. Measure entire occupied envelope incl camera lens, headers, insulation, shifter and regulator, not nominal PCB alone. No bare modelling putty on PCB or forcing shell closed.
3. Bench programming: C3 USB-C DATA cable, classic ESPCAM removable CAMMB+microUSB DATA cable, compatible Mac USB adapter, USB power source. No additional FTDI/UNO/microSD/OLED needed for this application. Verify flash IDs/PSRAM, camera capture and serial independently.
4. TI link: verified TRS2.5 male with accessible three conductors (existing3.5-to2.5 cable+female3.5 terminal adapter may avoid cutting). Continuity map, multimeter, correct open-drain level shifting and validated reference rail; resistor stock as circuit demands. Never automatic direct wire at absolute max3.6V. Only a physical bidirectional transfer closes this gate.
5. End-to-end IA: working firmware for exact chip, TI program with matching protocol, hotspot2.4GHz and reachable backend/API. Existing local S3 vision program is not C3 text implementation; classic ESPCAM requires port. TI32 C3 typed pathway uses a separate server. No hourly guarantee.
6. Power: initial USB on desk; internally regulated supply/disconnect/protection/decoupling sized for exact board and peak load, not simply NiMH nominal voltage. A dedicated engineer selecting smallest architecture. Do not connect batteries while USB powered without evaluated backfeed/isolation.
7. Internal wiring/mounting: electronics solder kit+flux, cutter/stripper/tweezers, insulated fine wire and appropriate power wire, heatshrink/Kapton, nonconductive mounting with clearance. Existing kit includes many consumables; verify before duplicate purchases. Bench jumpers may be cut/soldered only if their conductor size/flexibility and final power rating suffice.
8. Camera aperture: verify optics/layout BEFORE drilling. Hand drill/pin vise plus compatible bit/reamer and included files, detached empty shell, eye protection, deburr/clean fully. No heating iron as plastic cutter; no speculative camera flex extension.
9. Final tests: repeated resets/boot, sustained camera+WiFi load, TI stability, page switching, hotspot reconnect and reasonable runtime; closed-shell antenna/thermal/optical tests. Keep no-camera fallback and bench-repair provisions.

## Cost discipline
One bench kit shared sequentially across boards; two cheapC3s authorized, one camera attempt is not two-camera redundancy. No need secondbreadboard/programmer/miniUSB unless desired spare. Do not pay separate shipping for duplicateMM jumpers or multiple precision sets if selected kit covers exact bits. No tool/battery purchases merely to fill an auditor wishlist. Shipping per seller is a major cost: compare actual cart<=Dec9 at1112, not search badges. Unrelated existing purchases deselected for project quote, not deleted.

## Release claims
- Cart ready-to-order = exact minimum parts present, optional lines separate, stock+destination dates observed, project-only subtotal/shipping verified.
- Internal assembly validated = actual measurements + tested power + correct firmware, not cart approval.
- Sunday success = cannot guarantee before hardware tests.
