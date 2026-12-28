# Selected-board power qualification — 2026-12-08

## Result

**No unconditional direct-four-NiMH approval for either selected offer.** This is not proof an external converter is always required. It means the actual offerings do not yet establish the complete voltage/current/USB-isolation envelope needed to approve direct cells. Do not substitute XIAO specifications for the SuperMini or assume NiMH nominal4.8 V is its maximum.

**C3 SuperMini: NO for arbitrary freshly charged four-NiMH across the full range; CONDITIONAL only inside verified input bounds.** Exact listing now explicitly states **5 V recommended USB input, 5.5 V maximum input**. Four cells at1.4 V already produce5.6 V; at1.45 V produce5.8 V. These are illustrative charging-state calculations, not a specified universal cell maximum. Consequently nominal4x1.2 V is insufficient to approve the full charged range. A pack that actually remains below the board's confirmed operating maximum could be usable, but the current listing does not identify the regulator or establish the complete pin-input range/current capability.

**Classic CAM: CONDITIONAL, not approved for the whole charged range from the offer alone.** It has a credible onboard5-to3.3 V LDO reference path; no reason to claim a separate converter is inherently necessary. However exact offer states **5 V DC**, not a manufacturer-approved4.6–6 V range. Seller photos do not resolve the regulator marking. If actual part/revision is confirmed compatible with reference AMS1117 and all5 V-connected components tolerate the selected cell maximum, a direct or otherwise bounded feed may be feasible. That is a genuine component/rating verification, not a permission inferred from “AMS1117 absolute15 V.”

No purchases, cart changes, contact messages or physical-fit approval. No new regulator architecture proposed. Both board-programming paths remain USB-bench first, autonomous operation validated separately.

## Exact offer evidence used

Current direct web fetch returned MercadoLibre cookie/error content; public item API returned403. Browser tool was not available in this child. Reused exact current offer captures supplied in /tmp/board08-c3.json and /tmp/board08-cam.json, then **independently viewed the original listed image URLs** directly. No unrelated recommendation tiles counted as these boards.

### C3 — catalog MLA47982613, selected item MLA2529309136

https://www.mercadolibre.com.ar/p/MLA47982613?wid=MLA2529309136

Captured seller: HobbyTronica; catalog brand UNIT Electronics; “ESP32-C3 SuperMini Tipo C.” Description explicitly says:
- operating3.3 V;
- recommended input5 V(USB-C);
- **maximum input5.5 V**;
- noUSB cable included;
- claims CH340USB-serial.

Viewed original images 631206,747602,734865,938094,621025,987759,884463,868250 (full mlstatic identifiers in the capture). The five-pin regulator package is visible, but **its actual top marking is not reliably readable in these supplied photos**. Images show ESP32-C3 and native-style compact USB layout, not a visibly identified CH340; the description cannot establish the actual USB architecture. Do not order a CH340-specific solution solely from that prose.

**Important wiring error in listing media:** annotated front-view “PINOUT” image747602 overlays5V/GND/3V3 on the opposite side from the board's visible5V/G/3.3 silkscreen; the matching back-view silkscreen is horizontally opposite, as expected when flipping a board. The annotation appears to transplant back-view labels onto front-view position. **Do not wire from that overlay. Use actual received-board silkscreen and continuity to USB-GND/VBUS and regulator pins.** An allegedly convenient pinout picture is not electrical evidence when it contradicts its own photograph.

Power path evidence level: exposed5V/G/3.3 labels and visible onboard regulator are established. **Exact regulator chip, allowed5V-pad range versus USB, output-current rating, dropout and USB VBUS isolation are not established.** No chip number inferred from a blurry five-pin body or another SuperMini vendor's schematic.

### CAM — catalog MLA2075690332, selected item MLA1374133309

https://www.mercadolibre.com.ar/p/MLA2075690332?pdp_filters=item_id%3AMLA1374133309

Captured seller fedjav. Exact description:
- **5 V DC board supply**,3.3 V GPIO;
- ESP-32S compatible Ai-Thinker, ESP32-D0WDQ6;
-4 MB external RAM;
-OV2640;
-27x40.5x6 mm quoted dimensions;
-CAM-MB input5 V USB,CH340G,BOOT/RESET.

Viewed both actual offer images:
- https://http2.mlstatic.com/D_NQ_NP_2X_891733-MLA114925201071_072026-F.webp
- https://http2.mlstatic.com/D_NQ_NP_2X_769371-MLA70086132285_062023-F.webp

They show removableCAM and microUSB CAM-MB; SOT223-style regulator position is consistent with the reference, but **the marking and component manufacturer cannot be read reliably**. Photos differ in module shield markings and do not certify one exact PCB revision. No photo proves the actual delivered part's marking/rating.

## Primary regulator/reference evidence and actual bounds

### Classic CAM reference, not certification of the seller's clone

Ai-ThinkerV1.6 schematic:
https://raw.githubusercontent.com/SeeedDocument/forum_doc/master/reg/ESP32_CAM_V1.6.pdf

Actual trace: **5V -> U2 AMS1117 ->3V3 -> ESP32/PSRAM plus XC6206-2.8 V/XC6206-1.2 V camera rails**. This is the reason onboard regulation must be considered before ordering an external module.5 V-linked camera-reset/pullup/flash paths also appear; checking only U2 maximum is not checking the whole board.

Manufacturer-authored AMS1117 datasheet actually retrieved/read through mirror:
https://components101.com/sites/default/files/component_datasheet/AMS1117%20LDO%20Regulator.pdf

Distinguish its figures:
- **15 V input is ABSOLUTE MAXIMUM**, a damage-limit category, not a blanket board recommended input.
- Guaranteed electrical table uses **Vin-Vout1.5–12 V** for line-regulation tests. With3.3 V output, the lower test condition is4.8 V input. That is a test condition, not proof every load needs exactly4.8 V or every board accepts up to15.3 V.
- **Dropout1.1 Vtyp/1.3 Vmax**, specified through0.8 A; highercurrent has higherdropout. At maximum stateddropout3.3+1.3=**4.6 V minimum at LDO input** for regulation, before any upstream diode/wire drop. Typical low-current dropout can be less; do not convert that into guaranteed operation of depletedfourNiMH at4 V.
- Nominal1 A part rating is constrained by thermal conditions. Datasheet notes1.2 W SOT223 guaranteed line/loadregulation dissipation only under the stipulated conditions; actual PCB thermal resistance and hotcase can lower practical capacity.
- At5.8 V input, U2 heat is **0.75 W at0.3 A;1.25 W at0.5 A**. At5.0 V these become0.51/0.85 W. These are LDO calculations, not measured board currents. Temperature/stability under repeated capture/upload must pass; thermal shutdown is not normal operation.
- Datasheet says output/input protectiondiodes are “not usually needed” and discusses exceptional large-cap/input-short cases. This does **not** provide reverse-source blocking between USB and a battery tied to the SAME5Vnet. Also, my previous suggestion that every external3.3 V experiment categorically requires removing every onboardLDO was too broad without reviewing its particular reverse characteristics; actual circuit conditions decide. No such3.3 V bypass is requested/approved here.

Ai-Thinker's original product specification gives5 V supply and published180mA flashoff/310mA flashon operating figures, **not maximum Wi-Fi peaks**. No verified peak current for the fedjav clone has been measured. Budgeting a USB source capable of at least0.5 A for first tests is reasonable; it does not mean the board continuously draws0.5 A or a0.5 A supply has guaranteed transientmargin.

### C3 exact part

Unknown. The offer's5.5 V maximum is usable as a conservative rejection bound, but not a substitute for the part's recommended operating range. Do not call5.5 V an absolute maximum or an operational maximum of a particular chip without its datasheet. No exact output-current/dropout/temperature limit can honestly be assigned to this seller's regulator from the available photos.

## Can four NiMH feed the5V pad across their whole charged/discharged range?

**Not established for either exact offering.** Fully charged maximum must come from the selected cells/charger specification and measured open-circuit and loaded voltage, not4.8 Vnominal. Four1.4–1.5 V states imply5.6–6.0 V, showing why the C3 listing's5.5 V ceiling matters. Near depletion, four1.0–1.1 V states imply4.0–4.4 V, showing why the CAM AMS1117 worst-case dropout can remove3.3 V regulation. These are examples, not a universal charge/discharge curve or approved cell cutoffs.

CAM could have a useful middle window, subject to exact board upper-rating/thermal approval; C3 could too once the actualLDO is identified. **Neither result entails a whole-discharge guarantee or requires buying Pololu first.** Do not charge NiMH through either board'sUSB connector. Use a correct externalNiMH charger if thosecells are selected.

A series diode can lower a pack's uppervoltage, but its drop is current/temperature-dependent and smallest atlightload. Do not assert“one0.3 VSchottky fixes5.8 Vto5.5 V” at every state, or add diodecount without checking lower-end dropout. This report does not approve that shortcut.

## USB/backfeed — exact practical rule

For both offerings: **disconnect the calculator/battery power lead physically before attaching USB/CAM-MB; disconnect theTI signal link during initial service until interface backfeed is checked**. Never permit USB supply to charge NiMH through a common5Vrail. DetachCAM-MB for internalassembly. No cable/power-sourceORing behavior is proved by these pictures, and merely removing USB data traffic does not remove USB power.

Physical unplugging solves service separation without inventing an unverified onboardpowerpath. A compact keyed connector is a justified practical extra for that use; a DC-ratedswitch may be added for convenientpoweroff, but is not claimed as an actualupstream requirement. Existingremove-onecell practice is a realharddisconnect only if noother supply remainsconnected.

## Minimum BOM conclusions, no new shopping list inflation

**USB bench work:** exact boards + correctdata cables + usableMacUSBsource + existinglink/shifter/wire tools. No extraexternalconverter/cells needed just to verifyfirmware, captureandAI request. Supplycurrent/rails must be tested.

**DirectfourNiMH internal option, only after qualification:** fourmatchedspecifiedNiMH cells andcorrectcharger(if notowned), shortappropriatepowerwire + insulatedjoints/strainrelief + practicalphysicaldisconnect; verifiedlinkinterface andexistingtools. Anyextra fuse, diode, switch, cap orconverter must be justified foractualboard/load/cellprotection—not called alreadyrequiredbytheupstream. Protectioncoordination still applies toafinalbuild; thisisnotapprovaltosolderanunfusedunknownbranchblindly.

**One exact evidence request per unresolved board, not shoppingdetours:**
- C3: **a sharp perpendicular macro of the actual current-stock regulator's full topcode, with the5Vpad/USB/VBUS and regulator connections identifiable** (or exact boardrevision schematic + regulatorpartdatasheet). Ask additionally whether seller's5.5 V applies to5Vpad andhowUSBpowerisolationworks in that revision. This is the decisive sellerquestion; no contact sent.
- CAM: **sharp actual current-stock U2 topmark and PCB revision/front-back macro**, plus board permissible inputrange; compare toAi-ThinkerV1.6 and identifyall5 Vloads. Generic “ESP32-CAM5 V” text cannot certify5.8 V.

**Knownboardreplacement:** actualSeeedXIAOC3 followsTI-32modulefamily and has traceabledocumentation, but currentv1.3 TLV75733 has1.45–5.5 V operatinginput. It too is **not an automatic fullchargedfourNiMH approval**, noracamera substitute. No readilyavailable specificlocalXIAOC3offer wasverifiedhere. Do notswitchtotheCE/C6/S3Plus basedonsimilarname, anddonotclaimreplacementfit/deliverywithoutchecking.

## Evidence status

Offertext/photos are exact captureditem evidence, not eventualreceived-stock certification. Regulatorylimits above derivefromnamedmanufacturer/referenceparts, not unknownclones. No price/delivery or physicalfit claim. Reportverified as text aftersave. The unresolved approval is **actualinputpart/railrange andcellrange**, not“mustpurchaseanotherexoticregulator.”
