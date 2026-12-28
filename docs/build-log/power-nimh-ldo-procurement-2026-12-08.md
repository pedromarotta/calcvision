# NiMH + simple LDO procurement — 2026-12-08, 12:47–12:51 ART checkpoint

Read-only sourcing; no cart changes, no purchase, no supplier contact. User checkout t13 untouched; reused t14 without focus. Latest deadline Thu Dec10; Wed Dec9 preferred. Engineering basis: power-alternatives-engineering-2026-12-08.md.

## Concrete fast NiMH experiment purchase

Qty1 combo, 4 matched same-model AAA included: Beston BST-C8001 two-slot USB-C NiMH AA/AAA charger +4 AAA 1.2V claimed1350mAh +USB cable, seller PLANETA ZENOK, offer MLA2607242140/catalogMLA62564883.
https://www.mercadolibre.com.ar/p/MLA62564883?wid=MLA2607242140

Live price ARS14418.97; +25 stock. Actual shipping calculator for saved CP1112: “Llega mañana a tu dirección $4.990” (Wed Dec9), alternative Thu Dec10 same4990. Delivered **ARS19408.97**. Pickup Thu–Fri7490 is worse; choose home delivery. Source inspected12:48. No cells or NiMH charger in existing selected project22units; this is an actual gap, not a duplicate. USB charger powered from existing USB source; listing “220V” metadata conflicts with detailed USB5V input, do not plug bare charger into mains or assume wall adapter included. Two slots means two charging batches for4cells. Seller describes overcharge protection, but exact charge current/termination, discharge-current rating, internal resistance and verified capacity are NOT documented. 1350mAh is seller claim, not measured/runtime evidence. Standard AAA nominal geometry roughly44.5x10.5mm is not an actual measured Beston drawing.

This is a plausible matched-NiMH commissioning kit, NOT permission to connect freshly charged pack blindly. Engineer requires rest/individual-cell checks, initial pack4.9–5.1V, loaded board input>=4.8V, actual3V3/heat/Wi-Fi measurements, isolated battery during USB service. No converter mandatory for this bounded nominal5V experiment; no whole-discharge-runtime guarantee.

## Exact L4940V5 sourcing status

NOT found as a purchasable Argentine offer in bounded searches. MercadoLibre live queries /l4940v5 and /l4940 return fuzzy L4949/L4947/7805 and unrelated parts, not exact L4940V5; those are not substitutions. TodoMicro /busqueda?s=L4940 no matching results. Electrocomponentes actual /Busqueda/?term=L4940&recsPerPage=30&itemtype=Product&getFilterData=true&fields=Name,Code&Id=0 says no results. Elemon actual /search-products/list/item/L4940/... and codigoalt/L4940/... both Sin Resultados. Initial guessed legacy store routes returned404 and were replaced by these actual routes, not treated as stock evidence. Keyless web search returned irrelevant Brazil/global listings and then HTTP429; no claim exhaustive national unavailability.

**Concrete blocker for LDO route:** no exact traceable L4940V5 local price/stock and <=Dec10 delivery/pickup confirmation. No amount of buying7805/capacitors closes that missing regulator. No regulator added.

## One-branch experiment assembly quantities

LDO optional route:1 L4940V5 TO220 fixed5V +1 ceramic100nF>=10V input +1 output22uF>=10V perST stability requirements +1 small perfboard +short insulated copper power pair (approx24AWG appropriate to actual current) +1 polarized service disconnect +1 coordinated branch fuse/holder. Fuse rating must be coordinated to wire/inrush; about1A is a candidate, not automatic approval. Disconnect is necessary for USB service even without an extra switch. Existing solder kit includes heatshrink and red/black wire of unspecified gauge; do not certify it as24AWG. Existing practicePCB not established as usable perfboard.

Verified available perfboard lead: TodoMicroSKU3692 3x7cm double-sided2.54mm,1 board ARS2914, En stock, https://www.todomicro.com.ar/3692-placa-pcb-para-prototipos-3x7-dside-prototype-pcb.html . Product stock is not branch-specific stock/delivery confirmation. Store lists CABA pickup branches, including Corrientes640 piso4of7 Mon–Fri8–18, Sat9–13. No pickup readiness or CP1112 quote established for this SKU. No need to buy this for direct-NiMH test alone.

## Useful verified addition WITHOUT mandatory regulator

HobbyTronica SKU2684, offerMLA2058544894/catalogMLA48874316, qty1pack =5 male/female2-pin JST Micro prewired pairs, each with20cm **22AWG(0.34mm2)** cable per seller description. ARS6405,+50stock. https://www.mercadolibre.com.ar/p/MLA48874316?wid=MLA2058544894 . This covers short power-wire pair AND physically polarized service disconnect; no separate bulk spool or redundant switch required for first experiment. Connector exact family/pitch/current/material not manufacturer-qualified; verify actual received contact quality, polarity and voltage drop before installation. Seller explicitly warns wire colors may vary, so test continuity and never infer polarity only from color. No claim keyedconnector automatically matches any battery supplied.

ActualCP1112 shipping calculator12:51: **ThuDec10 with existing cart FREE**, or WedDec9 standaloneARS4990, ThuDec10standalone4990. Thus delivered incremental advertised6405 if consolidated into presentcart, versus11395 standalone. This is a read-only product estimator quote, NOT a modified/final checkout total; existingcartshipping could change and must be rechecked by the user. No item added while user pays.

NiMHcombo+prewireddisconnect supplied separately total19408.97+11395=**ARS30803.97**; advertised consolidation option gives19408.97+6405=**ARS25813.97**, saving4990 over separate shipments for these exactquantities, Wed9cells/Thu10connector. This is NOT a complete installation BOM price: branch fuse/holder, safe tap/strainrelief and actual board/pack testing remain. Existingprojectcart stays unchanged.


## Capacitors actually available, not speculative categories

Electrocomponentes exact inspected product pages show **En Stock, IVA incluido, retiro en sucursal GRATIS**. Published CABA shop Solís225/227/229, Mon–Fri9–18; branch-specific immediate readiness and <=Dec10 shipping NOT confirmed. No order/contact made. Qty1 each for one LDO branch:
- Input100nF(0.1uF)50V radialX7R, pitch0.2inch, codeMULZ5UM0,1, **ARS98**. https://www.electrocomponentes.com/tienda/componentes-electronicos/pasivos/capacitores/ceramicos/multicapa/insercion/capacitor-ceramico-01uf-50v
- Output22uF25V105C mini aluminum electrolytic, **5x7mm**, codeELE22x25M, **ARS73**. https://www.electrocomponentes.com/tienda/componentes-electronicos/pasivos/capacitores/electroliticos-de-aluminio/insercion/capacitor-electrolitico-22uf-25v-mini
PairgoodsARS171. ESR/source datasheet needs final engineering check against chosenL4940; do not claim any arbitrary22uF guarantees stability. These caps are unnecessary extras for the directNiMH-only initial route unless measurements call for bulk.

## Holder delivery rejection and compatible alternative

MLA1900614528/CYBEROFICE covered5x20PCBholder ARS3146.27: search said mañana but **actual listing FriDec11**, rejected for shipping; seller publishes ParquePatricios pickupMon–Fri10–16 but exact same-day stockready not confirmed. Its metadata dimension10cm/20cmdiameter clearly unreliable.

Selected alternative lead **HIGH-TEC SF374S, MLA926937398/MLAU309365009**,1 covered5x20PCBholder, actualdescription explicitlyFUSE NOTINCLUDED, **ARS4447.69**, +10stock. https://www.mercadolibre.com.ar/porta-fusible-20-mm-x-5mm-con-tapa-pcb-para-circuito-htec/up/MLAU309365009?wid=MLA926937398 . ActualCP1112calculator12:52: **WedDec9ARS4990; ThuDec10ARS4990; free sellerpickup VillaCrespo**. Standalone delivered9437.69. ExistingcartalreadycontainsHIGH-TEC goods but estimator doesNOT show freeconsolidationforholder, so do not assume it. Overallexternalholderdimensions notspecified;5x20 refersfuse,notcompleteassembly.

## Exact matching fuse and final checkpoint12:54ART

Qty1 pack10 **UNOELECTRO F1AL, 1A fast glass5x20mm250V**, MLA4217762596/MLAU5978240562, **ARS8615**, +25stock. Description explicitly1A(“1VA”metadata ignored). https://www.mercadolibre.com.ar/10-fusibles-rapidos-de-vidrio-20-x-5mm-1a-250v/up/MLAU5978240562?wid=MLA4217762596 . ActualsavedCP1112calculator: **WedDec9ARS6990; ThuDec10ARS6990**; pickupFri–Monlate7490 rejected. Delivered15605. Only1 fuse used perbranch,9spares,not10branches. Engineer must coordinate1Afast rating versus real inrush/load and wire; do not bypass fuse if nuisance trips. No exact certified DC breaking-rating/time-currentcurve found; lowvoltage branch candidate,not guaranteed complete protection.

### Purchaseable near5V NiMH experiment candidates, one branch

-1Bestoncharger+4matchedAAAcombo: goods14418.97 +ship4990=19408.97, Wed9.
-1HobbyTronica5-pair22AWGkeyedconnectorpack: goods6405 +ship0withcartThu10 OR4990standaloneWed9. Coverswire+service disconnect.
-1HIGH-TECcoveredholder: goods4447.69 +ship4990=9437.69, Wed9.
-1UNOELECTRO10x1Afastfusepack: goods8615 +ship6990=15605, Wed9.

Goods **ARS33886.66**; separate shipping **ARS21960** => **ARS55846.66** if all ordered standalone. If the shown existingcartconsolidation forHobbyTronicaconnectors persists, shipping16970 => **ARS50856.66**, saving4990; its connector thenThu10. These are sums of observedsingle-offerquotes, **not a committed combinedcheckout**, not existingproject289699.23finaltotal, and no promise othercartshippingremainsunchanged. No newcartwriteauthorizedwhileusercheckout, noadditionsperformed.

This closes concrete purchasable **battery/charger, specified-gauge wire/disconnect, fuse/holder leads** withinDec10, not a validated installed autonomous power supply. No extra regulator/caps/perfboard are needed for the engineer's bounded directNiMH initial test. Safe wholepackparallel tap, insulation/strainrelief and layout must be physically designed; do not solder directly onto cells, do not tap onlysomecells, do notassume space or cellcurrent based onadvertisedmAh. ExistingTIbatteryholder stays intact. DuringUSBservice physicallydisconnectbattery and verify nootherbackpowerpath.

**LDO experiment remains [blocked]: exactL4940V5 localstock+price+arrival unlocated, no false7805substitution.** Referencecapsactuallypriced171totalandperfboard2914leadrecordedabove,buttheirpickupreadinessnotconfirmedandbuyingthemdoesnotclosemissingLDO.

**DirectNiMH experiment remains conditional, not hardwareapproved:** actual packmustmeetmeasured4.9–5.1Vinitial/atleast4.8Vloadedandboard3V3/heatchecks; manufacturerdischargecurrentandchargerterminationnotfullydocumentedforthecheapBestoncombo. Forguaranteedratedcellperformance,ratherthanexperimentalcandidate,mustobtainBestoncell/chargerdatasheetorchoosefullydocumentedcells/charger.

One concise supplier question, DRAFTONLY, notsent: “¿Tienen L4940V5 originalST encapsuladoTO220 salida fija5V en stock para retirar enCABA antesdeljueves10? Necesito1unidad, precioyubicación; también1capacitorcerámico100nF>=10V y1electrolítico22uF>=10V para sucircuitoreferencia. No7805niL4949como reemplazo.”

S3Plus correction retained: no camera included; its connector not presumedcompatiblewithcartOV2640; not offered asPlanAshortcut. No purchase,nooutreach,noaddresschanges,no focus, no t13 actions in thispass.
