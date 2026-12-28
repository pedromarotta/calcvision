# Power and build closure — 2026-12-07

## Decision

**Select shared four-AAA -> fixed 5 V buck-boost -> ESP32-CAM 5 V input. Keep the calculator's existing battery path unchanged.** This closes the architecture selection now, without asserting installed fit or runtime. Source one documented assembled module for development now; measurements need not precede stocking a useful regulator. Reference candidate **Pololu S13V20F5 #4085**: input **2.8–22 V**, output **5 V +/-3%**, typical maximum continuous output **1–2.5 A depending on input**, bare assembled dimensions **8.9 x12.1 x5.6 mm**. It has short/current/thermal protections but NO reverse-voltage protection and NO enable pin. Manufacturer specs are credible; local stock, price and Wednesday delivery are UNVERIFIED.

Equivalent sourcing candidate: an assembled **TPS63070 buck-boost module**, fixed/configured and tested at 5 V, with documented >=1 A continuous at Vin4 V, proper onboard inductor/capacitors and stated assembled dimensions. TI specifies the IC at 2–16 V input and 2 A output at Vin4 V/Vout5 V. Its 3.6 A switch limit is NOT 3.6 A output. An anonymous clone's “3 A” label or the loose QFN IC is not a substitute. Buying a credible module for bench stock is justified before measuring the calculator; accepting an unknown module or promising internal fit is not.

No purchase, cart edit or contact performed. Primary sources below; engineering targets/calculations are explicitly not measured results.

## Why not copy TI-32's direct batteries?

- Actual ChromaLock KiCad schematic identifies XIAO ESP32-C3, two MMBF170 translators and +5 V/3.3 V nets, with no added buck-boost. This is evidence of his circuit, not every clone's supply tolerance.
- Actual current Seeed XIAO C3 v1.3 schematic PDF was fetched and component text extracted: **U2 TLV75733PDBVR**, charger/power-path parts, USB fuse and rail handling. TI specifies TLV757P operating input **1.45–5.5 V**. Four fresh alkaline AAA can exceed6 V. Direct connection is not approved; current schematic revision is not proof of the historical TI-32 board revision either.
- **SuperMini is not XIAO.** Its secondary pinout labels a 5 V input and 3.3 V output, but exact cart-clone regulator/protection schematic was not obtained. Do not inherit Seeed's charger/diode/fuse/battery pads. Use regulated5 V or USB, not raw freshAAA.
- ivan-grebe recommends fourNiMH directly into XIAO S3 VUSB and warns against alkalines. Different board; chemistry is not regulation and nominal1.2 V does not establish charged-cell maximum or transient performance.
- Ai-Thinker's original ESP32-CAM V1.0 product specification (manufacturer document via public mirror, extracted with native PDFKit) specifies **5 V supply**, 4 MB PSRAM, 180mA@5V flash off, 310mA@5V flash maximum, nominal **27x40.5x4.5mm**. Those currents are not guaranteed Wi-Fi transient maxima. FEDJAV clone revision/PSRAM still needs inspection. Nominal height excludes any installed-volume conclusion. Separate Ai-Thinker schematic endpoint returned HTML, so this review does NOT assert the actual clone's LDO model. Do not bypass its regulators and inject3.3 V on speculation.

## Shared-AAA branch, minimum coherent design

Existing AAA+ continues directly to original TI supply, unchanged. Add a separate branch:

AAA+ -> F1 -> S1 -> D1 -> buck-boost VIN
AAA- -----------------> buck-boost GND -> ESP GND
buck-boost fixed5 V -> polarized disconnect pair -> CAM 5 V input

Use only verified complete-pack endpoints, never a midpoint/backup-cell pad. Power one board at a time, CAM or C3, not both. **Physically unplug the added output connection before attaching CAM-MB/USB programming power.** Opening S1 alone is not proof of reverse-current isolation through a converter. No simultaneous-source arrangement is assumed safe. Disconnect the TI signal interface during initial flashing/service as well, until shifter off/on backfeed behavior is verified. Ground is common through the verified link interface.

### Operating envelope, current and heat

- Development test window **4.0–6.6 V at pack**, chosen engineering envelope, not guaranteed bounds of every chemistry. Module voltage range covers it including diode drop. Initially use matched cells; conservatively stop/recharge/replace at about **4.4 V UNDER LOAD**, earlier on low-battery warning, weak individual cell, resets or warming. This supervised limit is NOT automatic cutoff; pack voltage alone cannot detect a reversing weak cell. Never intentionally drain NiMH to the converter's2.8 V minimum.
- Provisional board load budget **0.5 A at5 V=2.5 W**, flashLED off. Select converter **>=1 A output** at the intended input range: roughly2x provisional load margin, NOT proof of actual peak sufficiency. If measured needs exceed this, revise before installation.
- At4.4 V and85% conversion, 2.5 W needs **0.67 A input**; allowing an illustrative0.3 V diode drop gives **0.72 A**. A1 A/5 V stress load needs **1.43 A** at that same effective input, plus calculator current. This is calculated demand, not proof AAA can supply it. Fresh matched NiMH are plausible current sources; validate actual cells under repeated capture/upload before tapping the TI.
- Buck-boost loss at2.5 W output/85–95% efficiency: **0.13–0.44 W**. Diode at0.3 V/0.72 A: **~0.22 W**. A linear5-to3.3 V stage carrying0.3 A would dissipate **0.51 W**, or **0.85 W at0.5 A**; actual topology/load split and temperature require measurement. Do not wrap hot parts into an insulating thermal blanket or against cells/plastic.
- Runtime must use usableWh at actual discharge current, not add series-cellmAh. Illustrative only: four800mAh NiMH in series at4.8 V nominal =3.84Wh; at2.5 W output/85% converter efficiency gives **1.31 h idealized**, before TI load, diode loss, cutoff, aging and rate effects. NOT a runtime forecast. Measure active/idle duty cycle. Hard-disconnect after use: this Pololu family draws10–20mA typical no-load.

### Minimum added power stock, one branch

1. **1 documented assembled5 V buck-boost**, reference above. Alternative acceptance: Vin at least3.5–7 V (prefer wider),5 V +/-3%, >=1 A continuous atVin4 V under stated thermal conditions, current/short/thermal protection, bare assembled dimensions. No boost-only MT3608, buck-only Mini360/MP1584, linearAMS1117 module or TP4056 alone meets this above/below5 V input problem.
2. **1 compact2 A DC fuse** near AAA+ on added branch, with time/current curve appropriate to wire/inrush/source. A fuse is fault containment, not an instant2 A current limiter. Converter protection does not protect upstream shorts. PPTC substitution requires hold/trip/temperature/inrush validation.
3. **1 SPST >=2 A at>=12 V DC** with known body/actuator dimensions; **1 polarized >=2 A output disconnect pair** for USB servicing. The chosen regulator has noEN, so a signal-rated0.3 A slide switch cannot just carry the power path.
4. **1 Schottky reverse-polarity diode**, e.g. **1N5822 3 A/40 V electrical class**, or verified smaller equivalent. Anode toward switchedpack+, cathode towardVIN. This protects regulator polarity, not USB-sourceORing. Its mechanical size/leads and voltage-drop/heat must be checked from the actual part. Do not invent one installed size for all1N5822 packages.
5. Development capacitors: **1x47uF >=16 V onVIN; 1x470uF >=10 V nearCAM5 V; 2x100nF ceramic >=16 V**. Correct polarity. Assembled module retains its specified onboard ceramics. 47uF is conservative bench stock; manufacturer discusses >=33uF against long-lead/high-inductance spikes. 470uF is a starting bulk/load-step candidate, NOT a proven necessary final value; test startup/inrush/stability. Source low-profile parts if space demands, not a forced upright electrolytic.
6. Short **24–26AWG flexible copper power wire**, red/black, preferably <=10cm per leg; **28–30AWG flexible signals**. A20cm24AWG round-trip loop drops only around0.02 V at1 A; connector/contact resistance can dominate. No looseDupont final power trunk. Existing kit wire may count only after verifying gauge/condition. Kapton/heatshrink already covered; nonconductive restraint and strain relief needed.
7. A **fourAAA bench holder** is useful for off-calculator testing if no adjustable current-limited source is available; do not assume either is owned. Do not solder to cells. Tools already in cart are shared, not duplicated for this branch.

### Installed dimensions and ONE concrete clearance datum

The regulator is **12.1x8.9x5.6mm bare, double-sided**, before wire/insulation; CAM nominal footprint40.5x27mm is not complete height. Fuse/switch/diode/capacitor sourced package dimensions are not yet known, so no honest overall installed cuboid can be supplied. Do not stack boards to assume a shared footprint.

Architecture and useful development-stock selection do not wait for measurement. **Final placement's concrete blocker: measure maximum safe closed-cover component height at a specific free12.1x8.9mm regulator site AFTER reserving actualCAM/lens/shifter space.** It must exceed5.6mm with insulation/wire/assembly margin. A measured5.6mm exactly does not pass. If absent, source a thinner documented module/rearrange; do not connect rawAAA to avoid the regulator. Final success additionally needs actual closure, temperature and load testing.

Electrical validation: repeat real camera capture +HTTPS Wi-Fi upload on the proposed cells while checking5 V/3.3 V rails and TI stability. A multimeter verifies static polarity/voltage, not fast brownout dips; use scope/equivalent capture if ambiguous. Do not disable brownout protection to hide failures.

## Protected1S LiPo comparison — not selected

Keep AAA forTI, supply onlyESP from separate protected1S cell -> fuse/disconnect -> documented5 V boost/buck-boost. No boosted5 V intoTI battery pads. This removes RF-current stress fromAAA but adds pouch/protection/charger/access and more fit work.

Design window **3.2–4.2 V**, maker-approved cutoff/protection. At3.2 V and85%,2.5 W requires **0.92 A**,5 W stress **1.84 A**. A500mAh cell would need approximately2C normal/4C stress, so a generic capacity label is insufficient. Seek documentedcell/protection >=2 A if keeping the1 A/5 V stress target; verify converter low-voltage capacity too. Cell dimensions/swelling allowance remain unknown.

Use matching protected pack + charger with charge current set to thecell datasheet. Simplest operation: **unplug load and charge outside thecalculator**, supervised using compatible charger. Running while charging needs a real power-path/load-sharing design, not random1 A TP4056. Protection cutoff is not charge control. No pouch bought on photo-derived gap; no assumedAAA-bay removal. More components/unknowns than regulated sharedAAA, hence not the recommended minimum.

## End-to-end firmware reuse decisions

### Camera priority: port board support in existing CalcVision

Retain local camera/provider/formatter/application rather than adopting anotherS3-only project that still needs the same classic-board port. Path:

Mac mini-B DATA/TIConnect installsAITUTOR -> TI Send(SNAP command list) -> verified2.5mm open-drain/shifter -> ArTICL -> worker OV2640JPEG -> Wi-Fi/hotspot -> llm.cpp HTTPS provider -> formatter -> TIGet(L1) status/Get(Str1) pages -> originalTI screen.

Actual missing implementation/validation:
- Explicit classicAIThinker target, Espressif camera pin map, PSRAM/partition/build setup. Existing header silently defaults toXIAOS3; wrong pins are not fixed by choosing anotherArduino board alone.
- Proposed link **GPIO13/GPIO14**, with microSD disabled/unused, avoids camera map andUART1/3 programming, and does not stealGPIO0 camera clock. This is a candidate to validate on actualPCB, not a tested connection recipe. LeaveGPIO0/reset accessible; flashLED off.
- Validate classicdual-core worker/link timing, PSRAM framebuffer allocations, TLS/base64 memory and longTI page transfer. Existing local codec/provider reuse minimizes new application scope, but no hardware run is proven.
- First USB status/string roundtrip, then readablephoto, one actual API request, repeatedrequests. Real APIcredentials/availablemodel required; Mac subscriptions are not ESPAPIkeys. CAM-MB stays outside final assembly.

### C3 typed fallback: reuse TI-32 C3 client/firmware + Mac Node server

This is the shortest established C3 text path, not localAITUTOR, and explicitly requires reachableMac/server. Board/power can remain internal; remoteAI service remains networked.

TI-32 UI typedstring -> Send/Get -> ArTICL onSuperMini -> configuredserver HTTP(S) -> Express /gpt route -> OpenAI -> response/pagination -> originalTI screen. Upstream route currently namesgpt-4o; verify actualmodel/APIaccess instead of assuming availability. Secrets stay local, never printed; do not copy public sample.env credentials. Hotspot client-isolation/firewall/authentication/TLS must be tested; plainHTTP on an untrustednetwork is not a secure final deployment.

Actual missing work:
- Replace XIAOD1/D10 labels with exposed numericSuperMiniGPIOs; candidates **GPIO4/GPIO5** avoidUSB18/19 and strapping2/8/9, but verify exactclone/pinout and ArTICL support. NoS3 binary onC3.
- CAMERA stays disabled; inspect client/launcher assets and current command routing. Upstream contains MAXCOMMAND14 alongside added15–17 entries, so full conversation features cannot simply be assumed tested.
- Bring up suppliedNode dependencies and /gpt, one plainASCII typedprompt, then TI-math token roundtrips (powers, minus, multiplication, parentheses, roots, lowercase/longstrings). Do not silently replace math tokens withquestionmarks.
- To later removeMac/server dependence, implement directprovider text onC3 or port a camera-disabledti84-ai subset. Neither exists in localCalcVision today. ivan-grebe's camera-optionaltext is real, but its configuredbinary isS3; camera/TLS memory/build still needC3 work.

## Ordered build stages

1. Isolated continuity/polarity; flash/serial and TIprogram on **MacUSB**, batteryoutput physically disconnected.
2. RealCBL2 string roundtrip, then camera/AI or typed/AIchain underUSB. BenchUSB is a stage ofinternalA, not an autonomous success claim.
3. Build batterybranch offTI; verify5 V no-load and controlledload. Never put multimeter current range directly acrossbattery/output.
4. USB supply disconnected; repeated capture/upload onbranch; then attachverifiedTI link, verify sharedpack leavesTI stable. Scope ambiguousrails/resetfaults.
5. Coldunpowered fullfitmockup; removedshell aperturework; inspect shorts/insulation/thermalspacing. Close withoutforce; repeat closedcoverimages/uploads andtemperaturechecks.

No guaranteedfit/runtime, trivial-hour promise, or delivery claim. Architecture and moduleclass are selected; sourcing must still meet the user's **destination-specific arrival <=WednesdayDec9**.

## Sources and limits

Primary references fetched/read:
- https://www.pololu.com/product/4085 — selected reference specs/dimensions/protections.
- https://www.pololu.com/product/4082 — reverse-protected larger22.9x22.9x9.7mm comparison, not selected.
- https://www.pololu.com/product/2123 — older11x17x3mm S7V8F5 comparison, weaker boostcurrentmargin; do not choose solely for thinness.
- https://www.ti.com/product/TPS63070 — credible alternateICclass, not everyclonePCBA rating.
- https://wiki.seeedstudio.com/XIAO_ESP32C3_Getting_Started/
- https://files.seeedstudio.com/wiki/XIAO_WiFi/Resources/XIAO_ESP32C3_v1.3_SCH_260116.pdf — componentlabels inspected directly.
- https://www.ti.com/product/TLV757P —5.5 V operatinginput maximum.
- https://raw.githubusercontent.com/chromalock/TI-32/main/pcb/cheating-calc.kicad_sch
- https://raw.githubusercontent.com/raphaelbs/esp32-cam-ai-thinker/master/assets/ESP32-CAM_Product_Specification.pdf — AiThinker-authoreddocument via mirror; not proof ofcartclone revision.
- https://github.com/chromalock/TI-32 — firmware andserver/index.mjs/routes/chatgpt.mjs read.
- https://github.com/ivan-grebe/ti84-ai — camera.h/main.cpp read; README/config/platformio checked inpriorreview.
- https://www.espboards.dev/esp32/esp32-c3-super-mini/ — SECONDARYpinout only, not primaryexactclone schematic.
- Local board_pins.h, esp32s3_calcvision.ino, llm.h/llm.cpp, AITUTOR.tib andwiringdocs inspected across this andpriorreview.

No software changed/built, nophysicaltests, no live localprice/stock/fulfillment verified. Developmenttarget arithmetic is not measuredperformance. All writes restricted to thisrequestedreport.
