# Power alternatives: actionable engineering choices — 2026-12-08

## Bottom line

There are viable experiments besides finding S09. **First test both selected boards on USB5 V, then try a matched, measured four-NiMH pack around5.0 V directly at their normal5 V inputs.** This is a controlled, bounded-voltage experiment—not approval to connect freshly charged cells blindly or a promise of full-discharge runtime.

**C3 primary test:** four matched NiMH, normal5 V input, initially measured4.9–5.1 V open circuit, maintain at least4.8 V at board input during bursts, and verify its3V3 rail remains near3.3 V. Unknown regulator ID does not prevent this nominal5 V experiment; its dropout/current performance is measured rather than invented.

**CAM primary test:** same nominal5 V NiMH experiment, flash OFF, observing3V3 during capture/upload. Reference AMS1117 needs up to1.3 V dropout, so4.8 V at its input leaves about0.2 V extra above3.3+1.3 V. It is credible—not proof of the delivered clone or peak-current/thermal capability. Keep the test inside the near5 V input window rather than infer a higher maximum from the AMS1117's15 V absolute limit.

**Concrete alternative if the user wants simple solderable regulation rather than one special switching module:** a TO220 **L4940V5** linear regulator with its two reference capacitors on small perfboard. From ordinary fourAAA it has a useful upper-pack window, not whole-discharge regulation. From **four regulated1.5 V AAA** it is a plausible5 V source over the cells' flat-voltage plateau, subject to the checks below. This route is electrically coherent and uses no board modification; it trades extra battery cost and heat for ordinary through-hole assembly.

No success percentage, purchase, arrival, installed-fit or hardware-pass claim. The useful kit purchase is independent under the user's revised condition. Local procurement and the sole browser executor remain with the parent.

## 1. Four partially charged NiMH: a real route, not “impossible”

Use four matched cells of the same chemistry/model/age, charged in the correct NiMH charger. Measure each cell and the pack after resting, and again under realistic load. If necessary use the charger's proper discharge/test function to bring **all cells** to an appropriate state; do not deliberately flatten one cell, short the pack, mix charged/depleted cells, or discharge by holding wires/resistors that become hot. Do not recharge through the calculator or ESP USB.

An initial4.9–5.1 V pack corresponds to an average1.225–1.275 V per cell. These are selected **measured operating points**, not a claim that a particular percentage charge maps to that voltage. NiMH voltage depends on rest, current and temperature. Check individual cells for mismatch rather than relying on the average.

Suggested first experiment limits are **engineering commissioning limits**, not a newly discovered board manufacturer specification:
- No-load pack/board input4.9–5.1 V before connection; no jump above the selected window during tests.
- Loaded board input at least4.8 V for this first bounded experiment; stop if it drops below rather than secretly broadening the promised runtime.
- Verify3V3 close to3.3 V during Wi-Fi; the C3 chip recommended range is3.0–3.6 V, not permission to run every peripheral/flash at either extreme. A near3.3 V regulated rail is the target.
- C3 listing says recommended5 V and maximum5.5 V. The upper5.1 V experiment remains comfortably below that ceiling; no claim of a manufacturer-guaranteed4.8 V board minimum.
- CAM listing says5 V; initial5.0±0.1 V is an ordinary nominal5 V test target, not a claim that the clone accepts5.8 V.

Example sag budget: at5.0 V open circuit and a0.5 A transient, keeping input >=4.8 V requires combined pack/contact/wire resistance <=0.2/0.5=**0.4 ohm**, including TI load in the real current budget. At0.3 A it allows about0.67 ohm. These calculations are useful go/no-go measurements, not assumed NiMH resistance.

CAM LDO heat at5.0 V is(5.0−3.3)*I: **0.51 W at0.3 A,0.85 W at0.5 A**. At5.1 V it becomes0.54/0.90 W. C3 onboard regulator would dissipate similar voltage-drop heat at the same3V3 output current if linear, but exact component thermal limits are unknown; do not assign a guaranteed0.5 A rating to it.

Why this could work: useful NiMH discharge spends time near1.2 V/cell, a four-cell pack is near the normal board input, and no extra converter loss/volume is introduced. Why it is not robust yet: the allowed experiment interval may be short at the actual burst load; freshly charged cells can exceed it; pack sag, LDO dropout and board heat must pass. **A finite useful operating window is still a useful prototype**, not a logical failure because it does not cover every state of charge.

Minimum added BOM if compatible cells/charger are already owned: power wire, safe parallel branch/tap, insulation/strain relief, coordinated branch protection and a service disconnect. No mandatory converter or regulator removal. If cells are not owned, four matched NiMH AAA plus a correct NiMH charger are the actual purchase items. Existing alkaline cells must not be recharged.

## 2. Other cell arrangements and the TI's actual voltage requirement

### Primary TI evidence newly checked

https://education.ti.com/en/customer-support/knowledge-base/ti-83-84-plus-family/general-information/11877

TI says graphing calculators typically use about6 V, usually need replacement around **4.0–4.2 V**, and that this varies with model/component/display conditions. This is not a certified exact cutoff for Pedro's individual unit; test TI operation while ESP transmits.

### Four regulated1.5 V lithium AAA +5 V linear LDO: legitimate alternative

Manufacturer reference, not an assumed generic cell:
https://www.xtar.cc/product/xtar-aaa-1.5v-clr-1300-usb-c-lithium-battery.html

XTAR specifies **1.5±0.05 V**, **1.5 A maximum discharge**, protected, USB-C charged cells. Four in series imply **5.8–6.2 V** in the regulated plateau; series current is the same through each cell, not one quarter of the branch current. The manufacturer's low-battery behavior decreases voltage; do not assume regulation persists to zero capacity. Exact series-use compatibility and actual chosen product instructions must be checked when buying; this is not approval of every anonymous“1.5 V rechargeable.”

TI gets the whole pack normally; parallel ESP branch feeds L4940V5, then normal board5 V input. At up to0.5 A the L4940's specified maximum dropout400mV gives a plausible headroom budget: even5.8 V input exceeds worst5.2 V output+0.4 V dropout by0.2 V. This is a sensible engineering candidate even though the full output-accuracy table's test input starts6.5 V; commissioning confirms actual output at5.8–6.2 V instead of pretending the full-range test condition is a universal prohibition.

At6.2 V and5.0 V output: external LDO loss **0.36 W at0.3 A,0.60 W at0.5 A**, plus quiescent loss. CAM's own regulator adds0.51/0.85 W, so total linear heat is approximately **0.87/1.45 W**, before cell internal-converter losses. More heat than directNiMH; check closed-case temperatures. Do not connect a6 V regulated-cell pack directly to theC3's5.5 V-limited input.

Charge cells individually exactly as their manufacturer instructs, removed from the series assembly; no floating multiportUSB charging experiment while cells remain series-connected. Plain10440 Li-ion AAA-sized cells are **not regulated1.5 V** substitutes; four raw Li-ion cells would grossly overvoltage the TI.

### Three NiMH, dummy cells, and asymmetric taps

ThreeNiMH are3.6 V nominal, below TI's4.0–4.2 V typical replacement region. Three at1.4 V give4.2 V only briefly; sag makes it marginal. They also do not supply the boards' documented5 V interface. **Not recommended to keep TI functioning normally.**

Three regulated1.5 V cells give4.35–4.65 V and could be an explicit three-cell-plus-dummy redesign, but TI margin is modest; a boost stage would still be needed for the normal5 V board input. It is not a simpler replacement for the sharedfourAAA design.

Do **not** tap three of the TI's four cells to power ESP while TI uses all four. Differential discharge makes one cell's state misleading and risks reversal. A separate three-cell pack for ESP plus a boost can be made to work, but adds battery volume and wiring rather than solving the requested compact shared-power case. No mixing NiMH/alkaline or cell capacities in one pack.

## 3. Simple linear, diode and clamp routes: quantified instead of dismissed

### Preferred through-hole experiment: L4940V5

ST primary datasheet actually retrieved and read:
https://www.st.com/resource/en/datasheet/l4940.pdf

**L4940V5 TO220, fixed5 V**. Datasheet lists1.5 A class capability, dropout **200mV typical/400mV maximum at0.5 A**; higher-current dropout is greater. Output accuracy table gives4.8–5.2 V under stated6.5–15 V tests. TO220 reference thermal resistance approximately50°C/W; real mounting/enclosure changes it. Follow its pinout—do not assume every three-leg regulator shares7805 wiring.

Practical perfboard BOM:
-1x genuine/traceableL4940V5 TO220;
-1x0.1uF input ceramic and1x22uF output capacitor as ST test circuit, rated>=10 V, placed at pins; choose capacitor technology/stability in accordance with datasheet, verify no oscillation;
-small perfboard, short wire, insulation, disconnect/protection; small heatsink if temperature testing requires it, not automatically a giant heatsink;
-optional additional input bulk if the measured source lead/transient behavior calls for it.

These are **locally common part categories/search targets**, not a verified local stock/arrival offer. L4940V5 may be less ubiquitous than7805; procurement must check the actual part. TO220/perfboard is within a novice solder kit's mechanical capability, but layout/polarity checking by an experienced builder is prudent. It is not proof of calculator internal fit.

With ordinary alkaline fourAAA: initial6.0–6.6 V can run this branch. At0.5 A, nominal5 V output needs about5.4 V at worst stated dropout; allowing worst high output5.2 V gives5.6 V plus wire margin. **Useful only upper part of discharge**, until measured output drops; it cannot maintain5 V all the way to a4.2 V TI pack. At6.6 V, LDO heat is0.48 W at0.3 A,0.80 W at0.5 A plus ground current. At50°C/W,0.8 W alone corresponds to about40°C junction rise over ambient; a hot enclosure and adjacent CAM LDO matter. The rail stops being regulated before TI necessarily stops working—turn off ESP, not the TI, when it fails its limit.

### Common alternative: LM2940CT-5.0

TI primary:
https://www.ti.com/lit/ds/symlink/lm2940c.pdf

TO2201 A LDO,6–26 V recommended input, dropout typically0.5 V/max1 V at1 A.0.1 A table gives110mV typical/200mV max; do not interpolate that into an invented guaranteed0.5 A dropout. Full electrical-input conditions can be6.25 V, not simply5.5 V. **Plausible fresh-alkaline upper-window experiment**, not a fullNiMH or fullregulatedAAA discharge guarantee. Requires at least22uF output with **specified ESR stability envelope**, plus0.47uF input when supply lead/filter conditions require it. Do not replace capacitors with arbitrary ultralowESR ceramics. This extra capacitor sensitivity makesL4940 the cleaner proposed test if available.

Ordinary7805/78L05 andLM317 are **not equivalent low-headroom substitutes**.7805 generally needs about7 V for regulated5 V; fourAAA do not provide that reliably.78L05's100mA class is also insufficient. AMS1117-5 V typically needs approximately1.3 V headroom at high load and gives little useful alkaline window; it does not solve near4.8 VNiMH. These parts' availability does not fix headroom physics.

### Series diodes: useful measured drop, not a fixed regulator

Vishay primary1N5817/18/19:
https://www.vishay.com/docs/88525/1n5817.pdf

1N5819 is1 A, with up to0.6 V forward drop at the stated1 A test, **not a guaranteed minimum0.3 V at idle**. At0.5 A and an observed0.35 V, heat is0.175 W. Two such drops consume0.7 V/0.35 W at that load. At sleep current the drop shrinks; hot/cold behavior changes it. From6.6 V, even two assumed0.5 V drops leave5.6 V, overC3'slisted5.5 V maximum; three assumed0.5 V drops might give5.1 V under one load but an unsafe idle voltage and later low-voltage dropout.

Therefore **a diode plus an already measured/boundedNiMH pack can be a controlled test** if its output stays in the selected window at idle/startup/transmit. It is not an automatic freshfourAAA solution. Prefer no diode for the directNiMH experiment unless there is a measured need; loss only narrows its lower limit. A diode is also not complete USB source isolation if USB can backfeed a different path.

### Zener/clamp, resistor, transistor pass

A5.1 V shunt zener plus series resistor sized to deliver0.5 A at6.6 V needsR<=(6.6−5.1)/0.5=**3 ohm**. At zero load it burns about **2.55 W in zener** and0.75 W in resistor, even before tolerance/dynamic effects. At5.5 V input, a3ohm resistor supplies only0.133 A while trying to hold5.1 V—so it collapses under larger bursts. A5 Wzener/2 Wresistor can survive a bench demonstration with appropriate heat handling, but is a **bad battery-powered permanent design**, not a minimal clever fix.

AseriesBJT emitter follower reduces shunt waste but needs headroom, base current and compensation. For0.5 A and worst-case gain20, base current alone can be25mA; Vbe variation changes output by hundreds ofmV. Adding a proper reference/current-limit/thermal design recreates anLDO less predictably. **UseL4940/LM2940 instead of asking a novice to design a discretepassregulator.** No high-current hotzener perfboard installed near plastic recommended.

## 4. One lithium cell feeding3V3: possible redesign, not a raw-cell shortcut

ESP32-C3 primary recommended chip rail3.0–3.6 V, supply capability at least0.5 A:
https://documentation.espressif.com/esp32-c3_datasheet_en.pdf

This is not the unknownSuperMini5 V-input limit; it applies when considering the actual3V3 rail. CAM'sflash/PSRAM/camera regulation must also remain valid.

**1SLiPo:** common full charge4.2 V is above3.6 V, so **NO rawLiPo to3V3**. Aproper3.3 V LDO between a protected1SLiPo and3V3 makes a viable engineering route until dropout. Example **MCP1826S-3302,TO220**:1 A class,2.3–6.0 V operating input,250mV typical dropout at1 A; use its actual maximum-dropout/output-tolerance conditions, not250mV as a guaranteedminimuminput. Primary:
https://ww1.microchip.com/downloads/aemDocuments/documents/APID/ProductDocuments/DataSheets/MCP1826-1000-mA-Low-Voltage-Low-Quiescent-Current-LDO-Regulator-DS20002057.pdf

At4.2 V,3.3 Voutput/0.5 A dissipates0.45 W; at3.7 V it dissipates0.20 W. Use1uF minimum ceramic output per datasheet; reference4.7uFX7Rinput/output is a sensible starting implementation. Needs matched1SLiPocharger, protection/current rating and connector;noNiMHchargerorwrongchemistrycharger. Do not solder to barepouch/cylindricalcells; use tabbed/protectedpacks.

**1SLiFePO4:** nominal3.2 V does not prove safe maximum. Many cells charge to3.6–3.65 V;3.65 V exceeds theC3 chip3.6 V recommendedmaximum. A properly bounded3.1–3.5 V controlled directrail experiment could work after all boardrailchecks; fullfreshLiFePO4 directrail operation is not approved just from“3.2 V”onlabel. A3.3 VLDO loses regulation over much ofLiFePO4's3.2 Vplateau; a3.0 Vrail has little margin for theboard/peripherals. LiFePO4 needs its own correctcharger, not4.2 VTP4056 charging. No exactsmallcellSKU/current/fit wasqualifiedhere, so no fabricatedruntime.

**Critical board caveat for both:** external3V3 may reverse-bias/backfeed the onboardLDO and energize5 V-sidecircuits. Determine actual currentpaths; isolating the onboard regulatoroutput may be the cleanmodification, but **do not declare everyLDO universally must be removed**. ForCAM theknownreferenceU2canbeschematicallytraced; SuperMini actualregulatorremainsunknown. USB/CAM-MB must not fight the external3V3 source. This is a boardmodification/powerpath task, not needed for ordinary5 V feeds. Both routes add a separate battery/charger and cannot by themselves keep TI running normally from the same single3.2–4.2 Vcell. TI keeps its ownfourAAA unless a further supplyredesignisundertaken. Consequently neither is the firstnovice/shared-packrecommendation.

## 5. Minimum bench work before claiming autonomy

1. EstablishUSB5 V functionalbaseline for eachactualboard/firmware;CAMflashoff. An applicationfailure underUSB is not diagnosed as abatteryproblem.
2. MeasureeachNiMHcell,packidle,andpack/boardinput/3V3underrepeatedboot/capture/upload orC3requests. Testoneboardatatime. IncludeTIonandwatchitsdisplay/resets.
3. Startwithcurrent-limitedbenchsource for anynewperfboardregulator. Checkpolarity,exactoutputvariant,capacitormountingandoutputbeforeconnectingESP. Forlinearroute test6.6,6.2,5.8,5.6,5.4 Vinputandrecordactualrail ratherthanpromisefullregulation. ForNiMHfirstexperimentstopbelow4.8 Vboardinput;noout-of-rangechallengeconnection.
4. Useoscilloscopeifavailableforburstnoise/oscillation/overshoot;DMM alonecannotprovefasttransients. Measuretemperatureafterseveralminutesandconsiderplasticclosedcase. Neverdefeatbrownoutdetectiontodeclaresuccess.
5. UsephysicallyunambiguouspowerdisconnectbeforeUSBservice;confirmnobatterybackfeedandsignalbackpower. PreserveTI'snormalwholepackfeed;neverasymmetriccelltaps. Protectionmustmatchwireandload/inrush;noarbitraryfuseratingclaimed.

## Recommendation order by board

**C3:**(1) matchedNiMHnear5 Vcontrolleddirecttest, minimalparts;(2) forlessstate-of-chargemanagement,4regulated1.5 VAAA+L4940V5 orproperbuck-boost;(3) LiPo+3.3 VLDOonlyifaseparatebattery/boardmodificationisacceptable. Directrawfreshfouralkalineisnotapproved.

**CAM:**(1) sameNiMHnear5 VdirectexperimentwithflashoffandAMS1117thermal/railchecks;(2) regulated1.5 VAAA+L4940V5 ifsharedpackandordinarythrough-holeassemblyarepreferred;expectmoreheat;(3) properlysized5 Vswitchingmoduleifload/heatmakeslinearunattractive. LiPo3V3injectionispossiblebuthigherintegrationrisk,notthedefault.

**What is closed:** several quantifiedtestableroutesexist; “onlyS09orimpossible”waswrong. **What remains unmeasured:** actualboardload/railbehavior,chosenpackcondition,thermal/internalfit,andlocalpartstock/arrival. These are specificcommissioning/procurementitems,notareason toblockthealreadyusefulkitpurchase. Noexternalmessages/purchase/carteditperformed.
