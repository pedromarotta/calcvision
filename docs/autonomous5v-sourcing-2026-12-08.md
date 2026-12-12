# Autonomous regulated 5 V sourcing — 2026-12-08

## Result: blocked, not a complete A+B purchase BOM
Bounded distinct sourcing pass, approximately 04:40–04:44 ART. Three source families inspected: integrated single-cell powerbank boards (including IP5306 search), Adafruit PowerBoost1000C, and ready-made compact Anker Nano. No Pololu/TPS repeat, no Candy offers selected. No cart additions, purchases, seller contacts or focus operations. Only t13 reused; pre-existing t14 Facebook and t15 payment page left untouched. t15 already existed before this pass; assistant did not open or interact with it.

Both selected boards' documented nominal regulated5 V interface is accepted per power-evidence-boundary-2026-12-08.md. An unreadable onboard regulator is NOT this blocker. Original fourAAA supply to TI remains unchanged; no assumed battery-compartment removal. Missing actual installed free-space measurement prevents honest internal-fit approval.

## 1. Integrated assembled 1S powerbank candidate — local, NOT qualified
Exact offer MLA834067635 / MLAU287808399, INFORMATICA SAN ISIDRO, ARS5499, +10 available. Actual offer at saved1112 showed “Llega mañana” = Wed9 (not merely a search snippet). Shipping amount not retrieved; no landed-total claim.
https://www.mercadolibre.com.ar/modulo-cargador-y-powerbank-5v-2a-power-bank-baterias-18650/up/MLAU287808399?wid=MLA834067635

Seller publishes input3–4.3V, output5V maximum2A; charging MicroUSB5V1A; overload/overdischarge/overcurrent protections, automatic output shutdown. BUT no output-current guarantee at3.0V, startup/ripple/load curves, charger current setting for a small cell, actual controller datasheet or cutoff thresholds. Dimensions CONFLICT: attribute45x28x14mm vs description69x32x8mm. Do not silently choose smaller dimensions. Actual primary photograph inspected: PCB marked JX-887Y 2018.1.24, two USB-A, inductor1R0, unmarked8pin U2 and small protection components; cannot identify it as IP5306 from this photo. Photo https://http2.mlstatic.com/D_NQ_NP_2X_965513-MLA40410171641_012020-F.webp . Capture /tmp/auto08-module.json.

ML exact IP5306 search produced bare SOP8 chips, not a documented assembled qualified module: https://listado.mercadolibre.com.ar/ip5306 . Generic assembled search https://listado.mercadolibre.com.ar/modulo-power-bank-5v produced above candidate. Chip availability does not solve assembly.

Small protected-cell lead inspected: MLA1414537945 / MLA2085077650, riotecno/TecnoliveUSA802230, ARS14490,+10. https://www.mercadolibre.com.ar/bateria-litio-510-mah-de-37-v-li-ion-recargable-802230/p/MLA2085077650?wid=MLA1414537945 . Nominal510mAh with seller saying stock may substitute550mAh; “built-in PCB” claim, no documented continuous>=1.5A rating, no maximum charge current. Description dimensions “80×22×30” conflict with expected coding; **not corrected by assumption**. Actual delivery “a acordar con vendedor”, RíoCuarto; no Wed9 guarantee. Rejected for delivery, exact-size and discharge qualification. /tmp/auto08-cell.json. Capacity alone is not a current rating; no random1A charging into a500mAh cell.

TodoMicro internal search https://www.todomicro.com.ar/buscar?controller=search&s=powerbank returned structured in-stock SKU801 charge/display ARS9876.60 and SKU1105 solar powerbank PCB ARS4670.29, but no cell/current/size or destination qualification. SKU801 direct page timed out at10s. These are leads, NOT qualified alternatives or quoted delivery. HobbyTronica powerbank and powerboost internal queries returned403 challenge over read-only requests; no bypass attempted.

## 2. Reputable documented PowerBoost1000C — electrical reference, no timely local offer found
Manufacturer https://www.adafruit.com/product/2465 read successfully. Exact2465 PowerBoost1000C, USD19.95,57 manufacturer stock (NOT Argentina stock), assembled dimensions23x45x10mm. TPS61090 boost, nominal5.2V (not exactly5.0), advertised1000mA+ from3.7V LiPo, MCP73871 smart load sharing, charge maximum1A, attached LiPo required. Red warning below3.2V is not a cell-protection promise. Manufacturer says battery must support load and high-quality2A USB charger when loading/charging. Page does not directly certify requested0.75A at3.0V; do not transfer3.7V claim to3.0V without curves. No qualified protected cell matched in this pass.

https://listado.mercadolibre.com.ar/powerboost-1000c yielded unrelated generic boards and imported PowerBoost500, not exact1000C timely local stock. /tmp/auto08-powerboost-search.json. Manufacturer stock is not Wed9 delivery1112; therefore no approved local landed price.

## 3. Ready-made compact reputable source — concrete local offer, FIT BLOCKER
Anker Nano A1653, exact MLA1676946275/catalogMLA28190462, official Anker store, black, ARS57495.40,+50, FULL. https://www.mercadolibre.com.ar/p/MLA28190462?wid=MLA1676946275 . Actual shipping-calculator iframe explicitly confirmed CP1112: home “Llega mañana” Wed9 **Gratis**; alternative pickup Wed9–Thu10 not equivalent deadline. Thus exact delivered offer ARS57495.40, no purchase. /tmp/auto08-ready.json.

Official correct manufacturer page (short/a1653 URL404, resolved actual full slug): https://www.anker.com/products/a1653-usb-c-portable-charger-5000mah . Published5000mAh, USB-C output5V3A /9V2.22A /10V2.25A, input5V3A/9V2A, total18W,100g; dimensions3.03x1.45x0.98in = **76.962x36.83x24.892mm** by direct25.4conversion. This is complete protected rechargeable consumer source, not a loosecell assumption. No opening/disassembling its battery case proposed. ML prose has obvious mistakes110/220V, wireless and includedcable contradictory to attributes; manufacturer specs take precedence. Use5V normal output, not PD voltage trigger. BoardUSB-C sink/CC and CAMconnection would still need proper internal connector/cable solution and load/autooff check.

**Do NOT add:** envelope roughly77x37x25mm BEFORE connector/cable clearance is not demonstrated to fit within TI with originalAAA compartment and installedboards. No measured reserved cavity was provided in inspected engineering evidence. It is a verified fast local power source candidate but NOT an approved internal autonomous build, and external cable is not the final goal. No claim it definitely fits or definitely cannot fit.

## Named external/physical blockers and next decision
1. Obtain actual free internal envelope with AAA/TI PCB and intended C3/CAM positions retained (LxWxH plus connector/service clearance). This is a physical measurement, not another seller-chip question.
2. For loosecell path, need one exact protected cell's manufacturer continuous>=1.5A and allowed charge current plus exact dimensions, AND exact assembled boost documented>=0.75A at3.0V. Current generic board and802230 listing do not establish this and cannot be safely matched.
3. Anker ready source resolves localstock/date and documented5V capability, but cannot close internalfit/connector/load behavior from storefront alone. It must not be bought as an assumed fit.

If future architecture qualifies a cell/module: keyed battery disconnect before programmingUSB/CAM-MB; insulated short powerwires and source-appropriate switch/fuse only after current/wire/circuit chosen. No simultaneousUSB+battery unless documented powerpath. Do not add arbitrary protection accessories or solder to bare pouch tabs. Ordinary startup/WiFi/camera transient/temperature tests remain before claiming functional build.

No new complete autonomous package qualified withinWed9. Thursday10 was not silently substituted. No new consolidation applied: previous same-BOM pack saving10998 only withThu10 free delivery remains rejected underWed9; Wed9 standalonepack cost2982more. Existing coupon is not supplier-consolidation saving. Current cart unchanged; no final purchase approval.

## Final verification 04:44 ART
Restored t13 to cart, saved destination1112 unchanged. Actual summary still22selectedunits, gross235276.90-discount14033.70=goods221243.20; shipping68420; existingcoupon1654.75; **total288008.45ARS**. No selection/product write issued in this pass. Evidence /tmp/auto08-cart-final.json. Report existence verified by wc/gitstatus; no codechange/test applicable.
