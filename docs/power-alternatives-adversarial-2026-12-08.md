# Adversarial check and final power ranking — 2026-12-08

## Rank 1: practical FIRST CONTROLLED EXPERIMENT

Four matched NiMH AAA, measured near 5.0 V, feeding the normal 5 V input of ONE selected board at a time. Start with 4.9–5.1 V rested pack, check every cell for mismatch, and maintain at least 4.8 V at the board during the first test. TI retains its normal whole-pack feed. Physical branch disconnect before USB/CAM-MB service; no unequal cell taps.

**These are conservative experiment boundaries, NOT a published universal 4.8–5.1 V board rating.** The CAM listing says nominal 5 V, not a guaranteed minimum 4.8 V. Ordinary nominal-5 V rails have tolerance, and its reference 3.3 V AMS1117 has up to 1.3 V dropout through the specified 0.8 A range: 4.8 V at U2 input leaves about 0.2 V beyond 3.3+1.3 V. This makes the experiment rational without claiming a clone's certification. Feed the CAM's normal 5 V pin with CAM-MB removed; verify the actual U2/3V3 rail rather than assume a hidden series drop is zero. Flash OFF.

The C3's exact regulator dropout/current/thermal specifications remain unknown. Its seller specifies nominal 5 V and maximum 5.5 V. Starting near 5 V is a normal-interface experiment; **measure 3V3 during Wi-Fi rather than invent a minimum input from another SuperMini's regulator**. Target a rail close to 3.3 V, not merely “above the chip's 3.0 V minimum.” Initial engineering check near 3.3±0.1 V is sensible; it is not a newly published clone/peripheral specification.

NiMH voltage rebounds after load removal, so check rest/idle as well as loaded state. A stable useful partial-charge window can be a successful prototype even without full-discharge endurance. It is not a robust unattended full-charge charging/recharging solution. Do not connect freshly charged fourNiMH unless their actual voltage falls inside the chosen bounds.

Minimum BOM: four matched NiMH + correct charger if not already owned; short suitable insulated wire, protected parallel branch, service disconnect and strain relief/insulation. No board LDO removal or extra regulator mandatory for this first experiment. Hardware load/fit/runtime remains untested.

## Rank 2: complete simple backup power chain, bounded voltage window

**Fresh matched four alkaline AAA -> protected switched/disconnectable ESP branch -> L4940V5 TO220 + local capacitors -> normal board 5 V input. TI remains directly on the full fourAAA pack.** This avoids another battery chemistry, separate lithium charger and unknown lithium-pack discharge rating. It is a complete topology and component BOM for a controlled upper-pack-window backup, **not a guaranteed full-discharge or closed-case solution**.

BOM:
1. L4940V5 TO220, actual correct fixed-5 V part/pinout.
2. 100 nF input ceramic at IN/GND.
3. 22 µF output general-purpose electrolytic or appropriate tantalum at OUT/GND, rated at least 10 V, with polarity correct. Obtain a 47 µF general-purpose electrolytic as a cheap development spare if practical; substitution still requires stability testing, not a “bigger is always safe” rule.
4. Small perfboard, short power wire, insulation/strain relief, DC-rated physical branch switch/disconnect and coordinated branch short protection. Size protection to wire, actual current and inrush; no arbitrary 2 A requirement. Existing equivalent kit parts count.
5. Small insulated/mechanically safe heatsink only if temperature testing requires it; its extra envelope must be checked. Do not let a live metal tab/heatsink contact calculator circuitry.

Ordinary fourAAA start above 5 V; the LDO can remove excess voltage until headroom is exhausted. At 0.5 A ST gives 200 mV typical / 400 mV maximum dropout in its stated test conditions. Allowing output up to 5.2 V suggests approximately 5.6 V plus wiring margin as a **test endpoint**, not a manufacturer-guaranteed full-condition minimum. Sweep 6.6, 6.2, 5.8, 5.6 V on a current-limited bench source; stop actual pack use when output leaves its acceptable near-5 V window or TI sags/resets. It may cease powering ESP well before TI's own depletion threshold. No need to discard TI's remaining battery life: switch ESP branch off.

**Locally unknown regulated-1.5 V AAA are NOT required for this backup.** They would extend a constant input plateau but require actual product current/series-use/charging evidence and extra procurement. Plain alkaline plus LDO is simpler to source and demonstrate, though less predictable in runtime.

## Primary L4940 recheck: important corrections to earlier shorthand

ST Rev14 original PDF, directly read including OCR of figure pages:
https://www.st.com/resource/en/datasheet/l4940.pdf

- Page6 Figure3 and page7 electrical-test conditions explicitly use **Ci=0.1 µF, Co=22 µF**. The output symbol is polarized.
- **No numeric ESR stability envelope or all-temperature capacitor guarantee was found in this L4940 datasheet.** Do not claim that ST explicitly certifies arbitrary ceramics, or transplant LM2940's ESR chart. Ordinary general-purpose electrolytic/tantalum is a reasonable prototype choice; verify actual rail oscillation and startup at expected temperatures. Tolerance, aging and cold electrolytic ESR matter. Reference 22 µF is a circuit/test value, not an invented guaranteed minimum under every possible capacitor technology.
- Secondary engineering discussion warns about ceramic-only output and dropout ground-current growth: https://electronics.stackexchange.com/questions/497062/4940v5-drop-in-replacement-for-lm7805 . This is a useful warning, **not ST-guaranteed ESR data**.
- Table4: output 4.9–5.1 V at 0.5 A under the default 7 V/25°C test; 4.8–5.2 V over the stated 5 mA–1.5 A, 6.5–15 V conditions. Testing below 6.5 V is a qualified engineering experiment, not that full-table guarantee.
- **Iq is milliamps, not microamps:** at 5 mA load, typically 5 mA / maximum 8 mA in table conditions. At 1.5 A load and 6.5 V input, typically 30 mA / maximum 50 mA. Neither is an exact guaranteed Iq at 0.5 A. Figure12 shows sharp ground-current growth around dropout; measure total input current near the endpoint and stop rather than let it waste cells.
- An illustrative 5–8 mA continuous ground drain alone is 120–192 mAh/day. This is why a physical off/disconnect matters; do not advertise efficient deep-sleep autonomy with an always-connected old bipolar LDO.
- TO220 reference RthetaJA=50°C/W, RthetaJC=3°C/W. These are reference conditions, not the real sealed plastic enclosure's thermal resistance.
- At 6.6 V, 5 V/0.5 A, pass-device heat is 0.80 W **plus** Vin*Iq. Illustrative Iq=10 mA adds 0.066 W, total0.866 W. At reference50°C/W that gives about43°C junction rise. If actual enclosure effective resistance were100°C/W, the same loss gives about87°C rise—too close to limits at hot ambient. The100°C/W example is sensitivity analysis, not a measured package value.
- CAM additionally burns about0.85 W at0.5 A in its own5-to3.3 V LDO. Total linear heat near1.7 W plus quiescent effects may be unacceptable inside plastic even if the external regulator alone looks fine. Test sustained capture/upload, not one boot.
- Listed junction range to150°C sits in the maximum-ratings section; **do not treat150°C or thermal shutdown as a comfortable design target**. Require substantial thermal margin and no enclosure hot spot; shorten duty cycle or change topology if heat is excessive. A heatsink does not remove heat from a sealed case by magic.

Thus: L4940 is a sensible through-hole development backup, not a newly guaranteed efficient final design. If ordinary cap/rail/thermal tests fail, do not expand a novice's circuit into an improvised discrete clamp; use a properly sized switching source.

## Procurement cross-check: 1S+MT3608 is valid but not yet the safer fully qualified backup

Read docs/power-alternatives-procurement-2026-12-08.md. It identifies a real local LEONTECS102050 1000mAh cell **50x20x10 mm**, MT3608 module **30x17x6 mm**, and external TP4056 charger candidate. That is a legitimate **1S-to5 V boost topology**, not the invalid fourAAA-to5 V boost-only case. Do not reject it because earlier shared-pack architecture needed buck-boost.

However, mAh does not establish the cell's continuous current; “overcharge protection” does not establish overdischarge/short protection. At5 V/0.5 A,3.0 V input and illustrative85% efficiency, pack current is about0.98 A; at0.6 A output it is1.18 A. The local cell current/charge limits and protection are unresolved, and TP4056 charge current must match that actual cell. MT3608 switch limit is not a guaranteed5 V output-current rating. Its USB-C port is not a lithium charger.

Minimum complete lithium chain would add a correctly rated/protected1S pack, MT3608 adjusted to5.00 V, proper1S charger with verified/set charge current, disconnect during charging/programming, coordinated branch protection/wire, and output/startup/thermal testing. A proper pack with known limits can close those points; the presently offered pack has not. Therefore **do not call the exact local battery+boost+charger list a fully qualified autonomous assembly yet**. Nor assume its 50x20x10 mm pouch plus board/wire fits; never compress a pouch to make it fit.

Procurement's XIAO ESP32-S3 Plus has **no camera** and is not a C3 binary-compatible replacement or a classicCAM power shortcut. It cannot be relabeled as a complete A/B solution; changing board also adds firmware/pin mapping work. No replacement authorized by this engineering report.

## Minimum proof before either ranked route is reported working

1. Both actual boards pass functional baseline on known USB5 V first.
2. One board at a time: pack idle and burst voltage, actual board5 V and3V3, startup and repeated requests/capture, TI screen/reset behavior. For CAM keep flash OFF.
3. New LDO perfboard: verify output before ESP connection, scope if available for ripple/oscillation/overshoot; a DMM cannot prove absence of fast oscillation. Check low load, bursts and the expected ambient range. Without a scope, report the reduced confidence rather than inventing a stability pass.
4. Record input current and temperatures, including just before dropout and after several minutes of duty. Disconnect battery branch before USB/CAM-MB; verify no signal-side backfeed as well.
5. Mock up the full physical envelope including capacitors, fuse, connector, heatsink if retained and wire bends. No measured installed-fit or runtime result exists yet.

No purchase, cart edit, vendor contact or hardware test was performed. These are ranked testable designs with complete branch BOM categories and precisely bounded unknowns, not hardware success claims.
