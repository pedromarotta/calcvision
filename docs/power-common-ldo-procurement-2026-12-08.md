# Common-LDO regulated experiment + economical protection — Dec8 12:55–12:59ART

Read-only; t14 only, t13checkout untouched. No cart additions/purchase/contact. This supersedes treating unavailableL4940 as the only viable regulator. Engineering review requested below, not falsely preapproved.

## Exact in-stock TO220 alternative, actual destination quote

**LM2940CT5.0, fixed5V1A TO220**, National branding, DICOMSE SOLUCION, offerMLA758861641/MLAU276458164. Qty1 **ARS5400**, +5stock. https://www.mercadolibre.com.ar/lm2940ct50-lm2940-low-dropout-regulator-1a-5v-to220/up/MLAU276458164?wid=MLA758861641
ActualsavedCP1112shippingcalculator: **WedDec9ARS4990**, ThuDec10same4990. Delivered**10390**. Free sellerpickup **ParqueChacabuco**, sellerpublishedhoursMon–Fri10–17; exactstreet/readyreservationnotprovidedbeforeorder. Do NOTbuy3justtoobtain4180unitprice:3cost12540versus1at5400.

This is a real locally purchasable regulator, not an imported possibility. ElectrocomponentesLM2940/LM2937/LT1086 searches noresults; ElemonLM2940catalogonlySOT2235Vstock0 andTO22012Vstock0; not substitutes. MercadoLibreLM2937ET5Vsearchonly5VTO263SMD+10VTO220, not noviceequivalent.

### Electrical boundary — do not inflate adequacy

TIprimary https://www.ti.com/product/LM2940C actuallyread:6–26Vinput,1Aclass,typdropout0.5V at1A,max1Vovertemperature. It does **not** establish0.5Vmaximumat0.5A; no invented interpolation. Existingengineerreportpower-alternatives-engineering alreadyrecognizesLM2940asfresh-alkalineupper-windowcandidate. **Not a converter for4NiMHnear5V, not full4AAA discharge.** Use existing4alkalineonlyuppervoltagewindowandcurrentlimitedtest6.6/6.2/5.8/etcunderengineerplan; do not feedraw6Vtoboards. TO220+smallperfboardheatsink/closedcasefitandactualtemperatureunmeasured. At6.6to5V0.5A~0.8Wexternallinearheatplusgroundloss; onboardLDOaddsheat.

TIapplicationprimaryactuallyretrieved https://www.ti.com/document-viewer/LM2940C/datasheet/application_and_implementation : inputreference0.47uF, output**atleast22uF, ESR0.1–1ohm acrossoperatingtemperature**, closeatpins. **Do NOTreuse100nFinputasautomaticLM2940reference or buyarbitrary22uFthenclaimstability.**

## One local electronics pickup consolidates inexpensive parts

All below exactElectrocomponentesproductpages **En Stock**, IVAincluded, **freebranchpickup** displayed. CABAshopSolís225/227/229, Mon–Fri9–18; telephone0114375-3366 published. No suppliercontactsent; stocknotreservedandbranch-specificsame-dayreadinessnotpromised. Thus genuinepickupsource,notfictionalCP1112courierarrival.

Qty1each(onebranch):
1. **Bourns POLYMFR075**, resettablePPTC60V,Ihold0.75A,Itrip1.5A, **10.4×16mm**, **ARS711**. https://www.electrocomponentes.com/tienda/componentes-electronicos/circuitos-de-proteccion/polyswitchs/polyswitch-60v-trip-15a-hold-075a-th
2. **MULZ5UM0,47**,0.47uF50VradialX7R,pitch5.08mm, **ARS140**. https://www.electrocomponentes.com/tienda/componentes-electronicos/pasivos/capacitores/ceramicos/multicapa/insercion/capacitor-ceramico-047uf-50v
3. **ELE22x25M**,22uF25V105Caluminumelectrolytic5×7mm, **ARS73**, earlierexactpageverified. https://www.electrocomponentes.com/tienda/componentes-electronicos/pasivos/capacitores/electroliticos-de-aluminio/insercion/capacitor-electrolitico-22uf-25v-mini . ActualESRnotestablished; **engineeringmustqualifyorreplaceoutputcapbeforeenergizing**. AlternativeTAN47x16 solidtantalum47uF16V,2.54mmpitch,ARS2382instock, https://www.electrocomponentes.com/tienda/componentes-electronicos/pasivos/capacitores/tantalio/insercion/capacitor-tantalio-47uf-16v , alsoESRnotdocumentedonsummarysoNOTautomaticallyapprovedbecausecostlier.
4. **EXP.SFAZ.5070**,50×70mmperforatedsingle-sided432points,cutdownaftersafeoff-deviceplanning, **ARS464**. https://www.electrocomponentes.com/tienda/componentes-electronicos/protoboardsplacas-c01s39s09/placa-experimental-simple-faz-50x70mm

Subtotalminimalparts **ARS1388**,pickupfree. Withtantalumalternativeinstead22uF:3697,notmydefaultrecommendationwithoutESRqualification. No unnecessarybulkfusepack,holderorTodoMicro2914boardneededifPPTCapproved.

PPTCisNOTanidenticalfuse: hold/tripratingsaretemperaturedependent, tripisnotinstantat1.5A, residualcurrentremains, itselfheats, andseriesresistancedropmayconsumeLDOheadroom. NeedactualmanufacturerMF-Rpartconfirmation/Rinitial/Raftertrip/derating/time-to-tripcurveandengineercoordinationwithwire22AWGandactualinrush. Placementnearplasticandboardheatmatters. **No automaticapprovalmerelybecause0.75A>estimatedload.**

Ifhomecourierinsteadpickuprequired: actualMLA2020332982/MLAU3031662539, **2xPOLYMFR075ARS5002,+50stock**, sameECseller, actualCP1112calculator**Wed9orThu10ARS4990**, delivered9992. https://www.mercadolibre.com.ar/polyswitch-bourns-60v-trip-15a-hold-075a-th-104x16mm-x2u/up/MLAU3031662539?wid=MLA2020332982 . Courier2packcheaperthantheprior25042.69holder+10fusesdeliveredby**15050.69**, butfunctionalprotectionalternative,NOTlike-for-likeelectricalequivalence. SinglePPTCpickup711versusprior25042.69saves24331.69excludingtravel;donotconflatetravelandcouriercosts.

## Wire + disconnect, no redundant switch

PreviouslyverifiedHobbyTronicaSKU2684/MLA2058544894,1pack5keyed2pinpairswith20cm22AWG(0.34mm2),ARS6405. https://www.mercadolibre.com.ar/p/MLA48874316?wid=MLA2058544894 . ActualCP1112ThuDec10freewithpresentcartORWed9standalone4990. Use1pairshortened; remaining4spares,notbuy5separatepacks. Coverspowerwire+unambiguousbatteryservicedisconnect; verifypolarity/continuity(colorsvary),actualcontactresistanceandcurrent. Noredundantswitchrequiredforbenchfirstbranch.

## Concrete acquisition budget for regulated experiment

-1LM2940deliveredWed9:10390.
-ECpickupPPTC+0.47uF+22uF+perfboard:1388.
-1connector/wirepack:6405ifshownThu10cartconsolidationpersistsOR11395standaloneWed9.
**TotalARS18183**(withadvertisedconnectorconsolidation)OR**23173**(standalone), plustravel. Notcombinedcheckoutquoteandnoothercartshippingguarantee. Existingalkaline4AAApowersupperwindow;4NiMHnotrequiredforthisregulatedroute. NiMH+charger19408.97remainsseparatefirstnominal5Vexperiment,notadditiveautomatically.

**Stillnotfullhardwareapproval:** engineerneedsconfirmLM2940upper-packoperatingwindowattargetload, outputcapESR(inexpensivegenericnotcertified), PPTCresistance/thermalderating/tripcoordination,closed-casefit/heat,andwholesafetap/disconnectbeforeUSB. Sourcesarenowrealandpriced;sourcefailureisnolonger“noL4940”. Cartnotmodifiedanduserpaymentnotinterrupted.
