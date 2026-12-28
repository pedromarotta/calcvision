# Independent cart review — 2026-12-07

## Verdict

**BLOCK approval as a complete internal-camera kit. Conditional BUY as a development/bench kit only, after exact listings, quantities and cables are verified.** The draft correctly flags the main risks but still lacks a selected internal power subsystem, mechanical fabrication tools, an explicit USB bench supply, calculator batteries and a complete camera-path spare. Neither proposed board family runs the present CalcVision application unchanged. Two owned standard TI-84 Plus are sufficient: buy no more calculators or dedicated Arduino tester.

Read-only review except this report. No browser/cart changes, purchases or supplier contact. No live product offers, prices, stock or delivery dates were checked; historic links are leads, not approved order lines. Candy-Ho and JJ remain excluded by task context. Local inspected HEAD: 5e9144b4b2e43359d439d145c50644c813551011; draft and some research files are untracked. No physical fit/electrical/hardware tests were possible.

## Critical missing items / decisions

1. **Internal power BOM, still BLOCKED:** select an actual regulated power module only after measuring available volume and characterizing the chosen board/load. For a shared four-AAA branch, cover the whole fresh-to-depleted battery range and Wi-Fi/camera peaks; a buck-only or boost-only module is not automatically sufficient. Include a suitable compact DC-rated disconnect, fault protection, sized power wire, reversible/disconnectable connection and manufacturer-required input/output capacitors. A separate protected cell would additionally require a verified matching charger, regulator and safe charge/use arrangement, with cell dimensions. These are alternative architectures, NOT a recommendation to order random LiPo/TP4056/MT3608 parts. No exact converter SKU is yet justified.
2. **Bench power:** explicitly add 1 regulated 5 V USB supply/power bank and its input/charging cable (second source if a truly independent backup is intended). A laptop can supply first tests, but is not internal autonomy. Verify the CAM-MB power path and board supply under camera + Wi-Fi load; a multimeter does not capture short transients.
3. **Fabrication:** add a compatible pin vise/hand drill and measured lens-size drill/reamer/file, deburring equipment and a sacrificial practice material. Eye protection is already listed. A tiny pilot-bit set alone may not make the lens aperture. Cut only a removed, unpowered shell after a complete fit mockup; no drilling into an assembled calculator.
4. **Screwdriver correction:** buy a narrow-shaft T6/TR6 plus **Phillips PH0 as well as PH00** (small precision set acceptable). Existing project mechanical reference specifies #0; PH00 alone should not be assumed adequate.
5. **Calculator batteries:** inventory the eight installed AAA cells and add replacements (eight spare AAA for two calculators). If NiMH is chosen, add the correct NiMH charger when none is owned. Do not infer rechargeability, safe input voltage, runtime or peak-current performance from “1.2 V nominal.” Do not order battery chemistry before the power decision solely to copy upstream.
6. **Connections:** select explicit quantities, not “a TRS cable.” For two simultaneous kits use two 2.5 mm male TRS-to-accessible-three-wire assemblies and a spare if desired. For independent TI-to-TI port validation, add/retain one verified 2.5 mm male-to-male TRS link cable. A suitable intact link cable can be tested first and later cut into two pigtails, but then it no longer remains an intact diagnostic cable. Any 3.5 mm adaptation needs matching genders and a three-terminal breakout; no Mac audio-jack interface.
7. **Camera redundancy:** 1 ESP32-CAM + camera + MB gives one camera attempt, not a camera spare. For “complete kit with replacements,” order **2 identical verified PSRAM ESP32-CAM + OV2640 assemblies**; one compatible MB can program both sequentially, a second MB is optional programmer redundancy. Two C3s back up text, not imaging. Do not buy a bare replacement camera until its exact connector/pinout is established.
8. **Bench headers/consumables:** verify straight male headers are included for the headerless C3s and shifters, or add 2.54 mm breakaway male strips; headerless boards do not plug into breadboards by themselves. Use temporary bench connection then low-profile wiring internally. Add electronics cleaning materials compatible with chosen flux, lint-free swabs and a practice perfboard if not included. Fume extraction/ventilation and a heat-resistant work surface are required working provisions, not assumed owned tools.

## Board and USB compatibility

- **C3 SuperMini:** reasonable text-path development candidate, not XIAO C3 pin-compatible. Verify exact PCB revision, exposed GPIO numbers, onboard antenna type and USB connector from the offer/photo. Do not apply XIAO D1/D10 labels to it. Native USB needs a DATA cable; no separate USB-UART is inherently needed for a normal working USB-equipped C3 board. BOOT/RESET access must remain possible during bring-up. Some cheap USB-C implementations need an A-to-C path; reserve a known-good data-capable USB-C-to-A adapter + A-to-C cable if C-to-C enumeration fails, without assuming all boards have that fault.
- **Classic AI-Thinker ESP32-CAM + OV2640:** verify actual PSRAM and board variant; it is not ESP32-S3 and has no native USB. The removable compatible CAM-MB is the USB-UART/programmer, outside final assembly. Verify MB connector (often micro-B, not guaranteed), data cable and boot/reset provisions. If auto-programming is absent, a removable GPIO0-to-GND boot jumper may be required; remove it for normal operation. An FTDI replacement needs 3.3 V TX/RX logic regardless of its 5 V supply output. Do not buy both MB and FTDI without a reason.
- **TI-84 Plus:** USB **mini-B**, not micro-B or USB-C. Data cable to the Mac installs calculator programs; it does not replace 2.5 mm link wiring. Existing supplied A-to-mini-B cable, if present and verified, avoids a duplicate but needs a data-capable C-to-A adapter on a USB-C-only Mac. One mini-B data cable can service both calculators sequentially; a second is a spare, not an electrical requirement.
- **XIAO ESP32S3 Sense:** closest current firmware target and direct upstream camera precedent, but not in this draft's selected local hardware. Plain S3, S3 Plus, C3 or unrelated LCD/Ethernet S3 boards are not equivalent purchases. If a Sense becomes available, verify camera expansion board/sensor and compatible external antenna are included; the upstream explicitly requires that antenna. SuperMini/AI-Thinker antenna arrangements differ—do not automatically add a XIAO antenna to them.
- **Not required by current application:** microSD card, OLED, extra screen, separate camera-on-C3 module or dedicated Arduino UNO. Stock C3 is not a camera-board fallback.

## Firmware findings — direct source inspection, not hypothetical

Local files: firmware/esp32s3_calcvision/board_pins.h; esp32s3_calcvision.ino; llm.h interface used by the sketch; calculator/AITUTOR.tib; README.md; docs/wiring.md; docs/hardware_kit.md; docs/bom.md.

1. board_pins.h only defines XIAO ESP32S3 Sense (default) and Freenove ESP32-S3 CAM. The default camera pins include GPIOs unavailable on C3/classic ESP32. Both selected purchases need an actual target/pin configuration, not just a changed Arduino board dropdown.
2. Local sketch unconditionally includes esp_camera.h, initializes a camera and calls askVisionLlm with JPEG buffers. AITUTOR only offers TAKE PHOTO/LAST ANSWER; inbound onGetAsCBL2 accepts lists, not typed prompt strings. **Camera-free typed questions are NOT implemented in this local firmware/program.** The draft's “port for C3” understates the missing feature: add/choose text UI, prompt transport/token decoding, text-model request path and non-camera build. This review does not authorize code changes.
3. Local worker/network split is written for dual-core S3 (worker core 0, link loop intended core 1). C3 is single-core; concurrency/timing and memory budgets need validation, not an unchanged S3 scheduling assumption.
4. Classic ESP32-CAM needs camera pin map, PSRAM/frame-buffer and partition setup, free link pins, boot-strapping and UART-programming conflict review. Local GPIO1/GPIO2 link mapping cannot be copied blindly: classic GPIO1 is UART TX; GPIO2 is a boot-strapping/SD-related pin. Espressif's AI-Thinker camera map uses GPIO0 as camera clock. Do not assign link pins until camera, serial and boot requirements are reconciled; unused microSD functionality may free pins, but that is a design decision.
5. Upstream **ivan-grebe/ti84-ai** explicitly says its firmware does not run on C3; platformio.ini targets seeed_xiao_esp32s3 with PSRAM. Its documented camera-optional typed mode is real source evidence for S3, NOT evidence that CalcVision or a C3 binary already provides it.
6. Pin/protocol mismatch: local TIP GPIO1 (XIAO D0), RING GPIO2 (D1); ivan-grebe config uses D0/D2; ChromaLock uses D1/D10. Their calculator programs and request protocols are also different. Keep one coherent firmware + calculator UI + wiring set; do not mix diagrams.
7. TI-32's current sketch has CAMERA disabled, with an S3-only camera branch. It supports typed strings and forwards requests to a separate server. “Use upstream TI-32” therefore may add a laptop/server deployment and Wi-Fi reachability requirement; it is not automatically local direct-to-provider firmware. Its documentation leaves the wiring picture as a placeholder.

No compilation or suite was run: this is an audit-only hardware/source review, and software test success would not establish either chosen physical build. API/model availability and credentials still need real verification; upstream hardcoded model strings are not availability evidence.

## Electrical and mechanical cautions supported by the evidence

- BSS138 modules are reasonable development stock for open-drain links, not universal safety certificates. Verify exact supply rails, pull-up values, waveform rise time and off/on backfeed behavior. HV must be the validated TI-side rail—not automatically USB 5 V. Do not stack strong pull-ups thoughtlessly. Buy modest 100 ohm / 1 kohm / 4.7 kohm / 10 kohm resistor stock and suitable 100 nF / 10 uF plus bulk capacitors as development parts; final values depend on measurements/design. Existing wiring.md's “3.6 V or below direct” rule and blanket TXS0102 equivalence are not adequate approval criteria by themselves.
- Measure on accessible broken-out TRS conductors with controlled probe placement, not bare probes inside the tiny jack. Idle voltage does not prove data transfer. Use the two owned calculators for real variable transfer in both directions before modification.
- Upstream ivan-grebe really documents internal S3 + camera and says camera positioning is left to the builder. This establishes a relevant precedent, not universal dimensional fit or a finished installation recipe for classic ESP32-CAM.
- The local fit JSON uses photo-derived zone dimensions, estimated board heights and assumed case similarity. Those are **estimates**, not measured clearance in these two standard TI-84 Plus units. Its “>=6–7 mm” shortcut is not a fit pass; nor is “camera relocation is easy” established without exact FPC confirmation.
- Measure the entire assembly: PCB, lens and sensor carrier, headers/solder joints, USB overhang, antenna, flex bend radius, shifter, supply/protection/disconnect, wiring and insulation. An AI-Thinker nominal ~40.5 x 27 mm outline says nothing conclusive about installed height. Removing MB does not remove all the CAM headers. Dropping the camera leaves the same PCB footprint; smaller C3 is a separate fallback board.
- A camera aperture requires orientation, field of view, focus, paper distance, glare/lighting and sample-image readability tests. A closed cover is not a successful imaging demo. Do not order generic “24-pin extensions” by pin count alone; pitch, contacts, orientation, pinout and signal integrity must match.
- Do not remove shielding, cut battery structure, replace AAA architecture or force the cover solely on photo estimates. Keep the second calculator intact until the first link/power system is validated.

## Evidence ledger (fetched 2026-12-07; mutable main branches)

Primary upstream source fetched directly:
- https://raw.githubusercontent.com/chromalock/TI-32/main/README.md
- https://raw.githubusercontent.com/chromalock/TI-32/main/documentation.md (README incorrectly capitalizes the filename; uppercase URL returned 404, lowercase retrieved.)
- https://raw.githubusercontent.com/chromalock/TI-32/main/esp32/esp32.ino — CAMERA disabled; TIP D1, RING D10; typed strings; HTTP server requests.
- https://raw.githubusercontent.com/ivan-grebe/ti84-ai/main/README.md — internal non-CE TI-84 + Sense; optional camera; NiMH/direct battery recommendation; mandatory supplied antenna; builder-chosen camera placement.
- https://raw.githubusercontent.com/ivan-grebe/ti84-ai/main/include/config.h — D0/D2 mapping.
- https://raw.githubusercontent.com/ivan-grebe/ti84-ai/main/platformio.ini — S3-only configured build.
- https://raw.githubusercontent.com/espressif/arduino-esp32/master/libraries/ESP32/examples/Camera/CameraWebServer/camera_pins.h — AI-Thinker camera GPIO map.

Secondary/local historical evidence: docs/hardware_kit.md links iFixit #0/T6 opening tools and historical BOM/power concepts; docs/fit-and-text-ux-research-2026-12-07.json mixes vendor dimensions with photo estimates and unverified stock claims. None of these historical prices or delivery statements was adopted as current.

## Release gate for a genuinely complete cart

Before final approval: populate every order line with exact seller/variant, included parts, quantity, connector/data capability, live total and destination-specific fulfillment evidence. Resolve the power architecture and measured fit; budget all missing tools. Then demonstrate on USB in order: flash/serial, TI-to-TI functional link, chosen board CBL2 string roundtrip, typed prompt to AI, camera capture to AI, sustained power/load, and only then internal closure/optics with no pressure on the PCB. Camera remains the priority; text is the fallback, and bench validation is a stage of the internal attempt—not a claimed finished substitute.


## Addendum — recovered live-cart text reviewed

Evidence: docs/cart-live-2026-12-07.txt supplied by parent after browser recovery. This is a browser-text inventory, not an independently opened product page or checkout. The parent reports destination CP1617 is not verified. Earlier “no live product offers checked” describes the original review; this addendum audits the recovered cart snapshot without independently verifying its offers.

### Present and relevant (quantity from cart controls)

- 2 C3 SuperMini USB-C 16-pin boards. Exact revision/header state/USB-C data operation remain unverified.
- 1 FEDJAV ESP32-CAM OV2640 + CAM-MB kit. Camera path has no identical spare. MB connector and PSRAM are not established by the cart title.
- 1 pack of 5 logic converters. Cart title says 5 V/3.3 V I2C, but does not prove BSS138 topology or supplied headers; inspect listing/photo before treating it as the selected circuit.
- 1 pack 120 Dupont MM/MH/HH, plus 1 pack 40 MM of unknown project ownership. The 120-pack already covers those genders; extra MM may be redundant, not something to delete without ownership/need confirmation.
- **Only 1 breadboard**, not the draft's 2. One permits sequential bring-up; add another only for simultaneous independent bench setups/backup scope.
- T6 screwdriver; PH00 screwdriver; another six-piece precision set with unspecified bits. Check whether that set supplies PH0 and suitable shafts before adding another set. T6 cart title does not establish shaft fit in the calculator recess.
- DT830D meter title includes 9 V battery and probes. Actual continuity/buzzer capability and safe probe access should be verified; do not assume missing battery and buy a duplicate.
- 1 Vention C-to-mini-B DATA 480 Mbps cable: correct titled connector/data type for TI-to-Mac; **not a C3 or CAM-MB cable**. Ugreen C-to-A adapter is also present; direct C-to-mini-B cable itself does not need that adapter, but other A-ended data cables may.
- 1 Vention 3.5-to-2.5 mm stereo cable plus 1 Fullenergy 3.5 mm stereo screw-terminal connector: potentially a complete **single** TI-to-board bench interface IF the cable is male-to-male TRS and the breakout is a matching female three-contact jack. Cart titles alone do not prove genders/three-terminal mapping. It is not a 2.5-to-2.5 TI-to-TI link cable and does not supply two independent links.
- Kapton roll; six needle files; soldering-iron/solder kit. **Files are already present**: the fabrication gap is the compatible drilling/pilot/aperture-making tool, not another automatic file purchase. The solder kit title does not establish 220 V input, temperature control, fine tip, safe stand, cleaning wool, flux, braid, cutter/stripper or tweezers. Verify contents, then buy only the missing tools.

### Still absent from actual relevant inventory

- **C3 USB-C DATA cable and matching CAM-MB DATA cable**, unless already owned and explicitly inventoried. The cart's mini-B cable cannot serve either by assumption. Select MB micro-B versus USB-C only after inspecting its exact board.
- Regulated internal power subsystem, disconnect/protection and design-specific capacitors; verified 5 V bench supply/power bank.
- Fine insulated signal wire and appropriately sized flexible power wire; flux, desolder braid, heatshrink and the other solder accessories unless the iron kit demonstrably includes them.
- Resistor stock (100 ohm/1 kohm/4.7 kohm/10 kohm) and development decoupling/bulk capacitor stock.
- Caliper, nylon opening picks, verified PH0 option; eye protection/heat-resistant work surface and adequate ventilation provisions; compatible aperture drilling tool.
- Explicit spare AAA cells/chemistry decision and NiMH charger if applicable.
- A second independent link assembly and optional intact TI-to-TI diagnostic cable, per selected scope; a second identical camera board if camera redundancy is required.

### Do not mistake recommendations or unrelated items for our BOM

The list **after “Descubre más para tu carrito” is recommendations, not cart inventory**. In particular the TP4056+boost board, LM317 regulator, resistor kit, JST connectors and Waveshare LCD/camera board shown there do not solve any missing cart row. “Llega el miércoles” in that recommendation area verifies neither delivery of current cart items nor delivery to CP1617.

The Arduino UNO and unavailable sauna item are not required for this project; their ownership/purpose is not established. Leave them untouched. The extra precision set and 40-MM pack may likewise predate this procurement. Do not remove or count them as authorized project purchases without confirming provenance.

### Total interpretation

Snapshot displays products 200,129.90; product discount 6,953.78; shipping 89,890.00 after displayed shipping reduction; total **ARS 283,066.12**. Arithmetic reconciles: 200,129.90 - 6,953.78 + 89,890.00 = 283,066.12. This is **the whole mixed cart's displayed total**, not a complete CalcVision BOM quote or confirmed checkout/destination price. C3 row quantity is 2 but extracted money placement alone is insufficient to confidently label its 15,998 figure unit versus row total; rely on opened offer/order-summary semantics before recalculating a project subtotal. No current delivery promise can be made from this text.

**Updated verdict unchanged: incomplete internal-camera kit.** The most immediate actionable cart omissions are the two board-programming DATA cable types, fine wire/flux/desoldering/insulation supplies, power supply hardware and measurement/fabrication tools. Internal power and installed fit remain engineering blockers, not simply missing shopping keywords. All existing unrelated entries remain untouched.


## FINAL delta review — after six accessory additions (2026-12-07)

Evidence reviewed: docs/cart-accessories-2026-12-07.md and this prior report. This is an independent consistency review of the recorded product/photo checks, not a fresh browser inspection. No cart changes or purchases performed. The latest accessory evidence supersedes earlier missing-item observations as follows.

### Closed gaps — do NOT buy duplicates

- Flux: quantity 1 CFS001 electronics-flux/applicator kit is recorded added. Electronics use is documented; detailed formulation/MSDS is not. Follow its use/cleaning instructions, not an assumption that every electronics flux is residue-free.
- C3 programming cable: quantity 1 Vention USB-A-to-C 25 cm, 480 Mbps DATA. Uses the already-present Ugreen C-to-A adapter on the Mac. Sequential programming of the two C3s is sufficient; duplicate cable optional.
- CAM-MB programming cable: quantity 1 Vention USB-C-to-micro-B, 1 m, 480 Mbps DATA. The actual CAM-MB photo was checked for a microUSB socket; this resolves the previously uncertain connector match. CH340G driver/serial enumeration remains a bring-up check, not a reason to automatically buy another programmer.
- Coarse-fit caliper: quantity 1 composite 150 mm model, 0.1 mm resolution and stated +/-0.2 mm accuracy, battery included. Useful for initial clearance measurements; resolution is not accuracy and tight clearances need margin plus actual closure test.
- Opening pick: quantity 1 explicitly plastic pick; nylon chemistry is unconfirmed but nylon specifically is not a functional procurement requirement.
- Side cutter: quantity 1 electronics microcutter; appropriate for thin copper, not hardened steel.
- Existing solder-kit inspection covers adjustable 220 V iron, solder, stand/sponge, braid, pump, practice PCB, stripper, straight/curved tweezers, heatshrink, tips and some red/black wire. Earlier uncertainty about those contents is closed. **Do not add stand, braid, stripper, tweezers, practice PCB or heatshrink again.** Included wire gauge/stranding is still unknown; mini screwdrivers do not automatically establish PH0.

### Essential remaining gates / missing provisions

**For any bench bring-up:**
1. Confirm a usable power source. The Mac can provide initial USB power if sufficient and stable; an additional power bank is NOT mandatory merely to start. For an untethered board/demo add or inventory a verified regulated USB supply/power bank. Camera/Wi-Fi load and brownout behavior still need testing.
2. Verify the single TI bench interface actually mates (2.5/3.5 mm TRS cable genders, matching female three-contact breakout, continuity mapping) and check shifter topology/rail requirements. Verify C3/shifter headers are included or obtain a short 2.54 mm male-header strip if needed for breadboard use. One breadboard and one interface suffice for sequential tests; not for two independent simultaneous rigs.
3. Ensure eye protection, heat-resistant work surface and effective ventilation/extraction are available; “no tools” means these cannot be silently assumed. Flux cleanup supplies are conditional on actual product instructions.
4. Reconcile a compatible firmware + wiring + calculator program. **Current local CalcVision still lacks typed-question input; C3 and classic ESP32-CAM remain unported.** Buying accessories does not close that software gate.

**Before internal assembly, additionally essential:**
5. Fine insulated, flexible signal wire and suitably sized power wire: the solder kit includes wire but its gauge/stranding is not established. Inspect/specify that wire first; buy verified flexible hookup wire if unsuitable. 28–30 AWG is a useful target for signal routing, not a rule that any other safe flexible gauge is impossible. The unverified ribbon-wire leads are ordinary wiring, NOT camera-FPC replacements; do not call them confirmed stranded stock.
6. A selected, dimensioned and validated internal power subsystem (regulator or other verified architecture, appropriate disconnect/fault protection and design-required decoupling). No safe exact SKU can be signed off from the current evidence. Spare AAA chemistry and any charger follow this architecture; existing working calculator batteries can support first bench tests.
7. Measured installed fit of the whole camera/board/power/shifter/wiring stack, then optical tests. A lens aperture requires a compatible drill/pin vise/reamer or another verified suitable fabrication method, with the shell removed. Files are covered; aperture-making tool is not. Confirm PH0 availability from the existing precision sets before buying another screwdriver.
8. Appropriate resistor/decoupling stock for interface/power adjustment: modest 100 ohm, 1 kohm, 4.7 kohm and 10 kohm resistors plus 100 nF/10 uF and suitable bulk capacitance are recommended development inventory. These are not automatically all mandatory in the final circuit; mandatory values/ratings follow the actual verified design. Do not substitute a random recommendation-list capacitor or regulator as a selected BOM.

### Optional for minimum one-unit sequential prototype; required only for stated redundancy scope

- Second identical ESP32-CAM + OV2640 is a **camera spare**, not a functional prerequisite for the first attempt. It becomes necessary to claim camera-path redundancy. Existing two C3s cover text-board redundancy only.
- Second breadboard, second link assembly, additional USB cables and a second programmer/power bank are optional for sequential development; add for independent parallel rigs or complete backup, not automatically.
- Intact 2.5-to-2.5 TRS diagnostic cable offers useful TI-to-TI isolation testing but is not essential if a validated ESP/link functional test already supplies that assurance.
- Spare AAA cells are prudent demo spares, not evidence that the already-owned calculators lack batteries. NiMH charger is required if NiMH operation is selected and no charger is available; NiMH alone does not solve regulation.
- External enclosure, spare camera FPC or extended FPC are not prerequisites for the requested internal direction. Any camera extension remains compatibility-gated; no speculative FPC purchase.
- No extra Arduino, display, microSD or duplicated covered solder tools is justified by this review. Do not remove unrelated cart items.

### HARD delivery gate and totals — not signed off here

User gate: **every actual product selected for this procurement must have destination-specific delivery no later than Wednesday 2026-12-09 (two calendar days), not merely “two business days.”** Selected delivery method and final seller-group/cart behavior must pass; search-result dates, saved-unknown-destination dates, recommendation tiles and later pickup windows do not pass. Recheck after final consolidation: the accessory review specifically observed a HobbyTronica free-shipping grouping move a candidate to Thursday. Lower shipping cost cannot override the Wednesday gate.

Parent's separate CP1617/CP1112 shipping comparison owns this verification. Until it returns, **delivery approval is BLOCKED for the selected final order**, including the six additions. Pre-existing unrelated products are not assumed part of the project procurement; identify scope rather than deleting them or claiming their delivery was checked.

Accessory report arithmetic checks: six added goods = 39,359; reported shipping increase = 24,970; total increase = 64,329; 283,066.12 + 64,329 = **347,395.12**. This is a reported mixed-cart snapshot, not a current independently verified price, project-only total or accepted delivery quote. Do not present it as a complete internal-kit cost.

**Final delta verdict: accessory gaps substantially improved; conditional development-kit suitability only. BLOCK any “complete internal-camera kit,” “ready to buy,” or guaranteed functioning claim until selected-product Wednesday delivery, suitable wire, internal power, installed fit and firmware compatibility are resolved.** This does not require solving optional redundancy before ordering a clearly labeled experimental bench kit, but the user's hard delivery gate still applies to every selected purchase.


## FINAL optimized-selection review — 2026-12-07

Scope: independently read docs/cart-optimized-2026-12-07.md and the saved final-cart DOM inventory /tmp/ml-optimization-final.json; recalculated all21 selected row amounts and quantities. This is an evidence-file review, not a fresh checkout or new product-page inspection. No cart edits, purchases or contacts.

### Arithmetic: PASS, no contradictory amount found

-21 selected rows,22 units (C3 quantity2; all other rows1).
- Sum of21 net row amounts = **ARS221,243.20**. Shipping group sum = **ARS68,420.00**. **Total = ARS289,663.20**.
- Previous mixed-cartCP1112 amount338,405.12 less unrelatedArduino16,999 and its7,490 shipping = **correct comparable project baseline313,916.12**.
- **Comparable project saving =313,916.12 -289,663.20 = ARS24,252.92.** Mixed-cart reduction48,741.92 includes unrelatedArduino removal from selection and must not be advertised as the project saving. Earlier347,395.12 snapshot is not the proper same-destination comparable baseline.
- This verifies recorded arithmetic, not today's unchanged prices or the cheapest possible market basket.

### Inclusion changes: PASS for the experimental kit

The six deselections are retained, not deleted: loosepick, loosePH00, ambiguousprecision set, extra40MM, unrelatedArduino and supersededcaliper. **No necessary functionality was lost in those changes:** SV115 explicitly addsPH0/PH00 and plasticopeningtools,120Dupont preservesMM/MH/HH, selectedFULLcaliper replaces previousone, andArduino is not required. LongnarrowT6 remains because a widebit holder may not reach the recessed screw. Both correct programming DATAcables, TImini-Bcable, adapter, CAM+MB,2C3s, shifters, breadboard, benchTRS/breakout, solderkit,flux,Kapton,cutter andfiles remain. Do not restore redundant items merely because earlier reviews listed them.

### Internal signal wire: covered sufficiently to proceed

**Yes: the actual120-piece10cmDupont listing's flexible/divisible insulated electronic wire reasonably covers short internal TIP/RING signal runs**, cutting off connectors and preparing sound soldered/insulated joints after bench validation. This is not a high-current rail, controlled-impedance cameraFPC or a reason to demand a separate28/30AWGstrandedroll. Inspect conductors/insulation on arrival; route slack/strainrelief and avoid brittle joints. Do not leave bulkyDupont connectors where they prevent closure. Verify signal ground continuity and choose its conductor/path appropriately.

**Power wire is a separate decision.** The includedred/blackwire's gauge/strand/current rating remains unspecified. It can be used if inspection/specification plus chosenlength/current/drop test supports it. Otherwise source a modest length of verified24–26AWGflexible copper for the addedpowerbranch, not another large signal-wire roll. Dupont unknowngauge/contact assemblies are not a justified final ~0.7Ainput/possible>1Astress powertrunk.

### Lens aperture tools: reasonable low-cost method, not missing electric drill

Selectedmanualdrill MLA1361780735 has chuck0.1–2mm and **actual suppliedbits only0.8/0.9/1/1.1/1.2mm**, twoeach. Combined with retained **taperedneedlefiles includinground/triangular** MLA2249295179, this is a credible method to pilot and progressively open/deburr a small hole in a removedplasticcover. **No need to add an expensiveelectricdrill, lens-sizebit or stepbit automatically.**1.2mm is only thepilot, not thefinal lensdiameter.

Onarrival, make onepilot in sacrificialsimilarplastic and verify thetaperedfiletip enters it. If it does not, the exact modest addition is a **singlecompatible1.5–2mmHSSbit (within thischuck's2mmcapacity)** or suitablefine taperedreamer, not an entiretoolset. Do not twist aside/break a finebit to enlarge it. Measure theactuallens/position, removeshellcompletely, supportplastic, wearprotection, then file gradually; avoidforcing or cracking. Buyingtools does not authorize choosing an unmeasuredholelocation or guarantee lensfit.

PH0 is now explicitly covered. Caliper is sufficient for coarsefit checks with margin; contradictory ±0.2mm/1mm description means no precisionclearance guarantee. Checkzero/repeatability and use actualcoldmockup beforecutting.

### Practical purchase verdict

**BUY-NOW CANDIDATE: the21-row selected experimentalhardware/toolsubset at the recordedARS289,663.20, without waiting for the eventualinternalpower package or every optionalspare.** This is a technically coherent start for flashing, USBbench link/camera/text development, opening, measurement and fabrication practice. It is NOT a completeautonomousinternalunit or turnkeyfirmwarekit. Procurement authority remains with theparent/user; this review does not place anorder.

Theoptimizedreport records exactoffers deliveredCP1112 onDec8/9, withFULL “con tu carrito” whereapplicable. That satisfies a **documentedoffer-level** Wednesdaygate at its inspectiontime. Beforepayment recheckselectedshippingmethods and allgroupdates still **<=WednesdayDec9**; no checkoutconfirmation or dispatchguarantee wasobserved. Do not repeat theoldCP1617failedfilesdate as if it applied to theauthorizedCP1112selection. Do not claim thepreviousdestinationcomparison includes thethreenewoffers.

Essential genuine remainingwork, not reasons to keepaddinggenericaccessories indefinitely:
1. **Source the selected powerarchitecture:** sharedAAA -> protected/disconnectable fixed5Vbuck-boost -> chosenESP, as specified in docs/power-and-build-closure-2026-12-07.md. Regulator/protection/disconnect/capacitors and any neededpowerwire are not in this21-rowquote. They must independently pass theWednesdaygate if purchasedfor thisorder. No directfreshAAA feed.
2. **Closed-coverphysicalfit/optics:** actualCAM/lens/shifter/regulator/wire/insulation volume and thermalclearance must pass. No speculativeFPC purchase; use thecaliper/mockup.
3. **Firmwarebring-up/port:** classicCAMboard-support+PSRAM/linkpinport for localCalcVision; C3fallbacknumericpinadaptation andTI-32server/client or separatelyimplementedtextpath. New accessories do not implement these. BenchMacUSB is a validfirststage; no extraUSBsupply is compulsoryjust tostart if theMac canpower theboardstably.
4. **Workingconditions:** arrange eyeprotection, stableheat-resistantworksurface andeffectiveventilation beforedrilling/soldering; these are not established by a shoppingcart. Verify receivedheaders andTRScontactmapping/voltageinterface beforeconnecting.

Optional, not minimumstartblockers: secondbreadboard/link/programmer, extraprogrammingcables, secondCAMforcameraredundancy, dedicatedpowerbank, morefinewire, additionaldrillsets, andspareAAAif presentcellsareworking. They may be useful for acompletebackup but should not be mislabeled as missingessentials for one sequentialprototype. No blanket “allhardwarecomplete” claim, and no endless accessory shopping is warranted by thisdelta.
