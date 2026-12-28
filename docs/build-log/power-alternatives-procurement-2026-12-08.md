# Power alternatives procurement — Dec8 12:40–12:45 ART

## Concrete progress, not complete autonomy approval
Read-only sourcing. No cartwrites/purchases/sellercontacts; usercheckoutt13untouched. Reusedt14nofocus/newtabs. OriginalTI4AAAretained. Distinguish buyableparts from fullymatchedtestedBOM.

## Route1 — independent1SLiPo + MT3608→regulated5V: actually buyable local test candidate
### Cell
LEONTECS102050, exactMLA1450260839 / MLAU1170974313,1S3.7V1000mAh, **50×20×10mm**, sellerclaims integratedoverchargeprotection, >50available, **14999.99ARS**.
https://www.mercadolibre.com.ar/bateria-recargable-litio-37-1000mah-dron-auricular-leontecs/up/MLAU1170974313?wid=MLA1450260839
ActualshippingcalculatorCP1112: homeWed9 orThu10 **6990ARS** (sameprice); delivered21989.99. Notmerelysearchsnippet. /tmp/poweralt08-cell.json.
**Unknowns:** no manufacturercontinuousdischargecurrent,C-rate,maxchargecurrent,overdischarge/shortcircuitcutoffs orphysicalprotectionPCBdetails. “Protectionagainstovercharge”doesNOTproveallprotection.1000mAhnotcurrentrating. Connectorleadclearancebeyond50×20×10notknown. Treatasrealstockcandidate,notcertifiedsafecompletepack.

### Boost, valid for1S (not4AAA)
NubbeoMT3608USB-C exactMLA1781328820 / MLAU375818424, **3499ARS**, >50stock; **30×17×6mm**. Inputpads2–24V, adjustableboostoutputto28V, set5.00Vwithmeterbeforeload. USB-Cinputis5VpowerINPUT, notbatterychargeport!
https://www.mercadolibre.com.ar/fuente-step-up-mt3608-booster-usb-c-28v-dc-arduino-nubbeo/up/MLAU375818424?wid=MLA1781328820
Actualshippingframe1112: homeWed9 orThu10 **4990ARS** =>8489delivered. SellerpickupVillaLurofreeMon–Fri10–17/Sat10–13published; exactpickupaddressnotretrieved. /tmp/poweralt08-boost.json.
Sellerclaims2Aoutputbutno3V→5Vcontinuousloadcurve; chip'sswitchlimitNOT2A5Vguarantee. At5V0.6A and3Vinput/85%assumedefficiency, input~1.18A; at0.75A~1.47A. Thisiscalculationforqualification,notmeasuredcurrent/efficiency. Needloadstartup/WiFi/cameraflashofftests, sourceoverdischargeprotectionandthermalcheck. Topologyisappropriatefor3.0–4.2V→5V; **doNOTrejectbecauseold4AAAarchitectureusedbuckboost**.

### Charger option, external/disconnected only
TodoMicroSKU708TP4056microUSB **2293.20ARS,inStock**, planar20×15mm,heightnotstated. https://www.todomicro.com.ar/708-modulo-de-carga-de-bateria-de-litio-con-entrada-micro-usb.html . Input4.5–5.5V,4.2Vtermination;currentRPROGdependentup to1A,actualinstalledsettingunverified. Cellmusthaveallowedchargecurrentidentifiedandchargeradjustedaccordingly. Noassumptionthatdefault1Aissafe. Datasheetdoesnotproveboardprotection/powerpath. Disconnectcellfromboost/ESPwhilecharging;notpass-through. ExistingmicroUSBdatacablecanpowerchargerfromregulated5VUSB;walladapternotassumed.
PublishedlocalpickupbranchesincludeCorrientes640piso4of7,Mon–Fri8–18,Tel0115263-9793; otherbranchesontheproductpage. **Branchstock/reservationandready-for-pickuptimenotconfirmed**; doNOTclaimtodaypickupguaranteed. NoSKU708delivery1112quoteobtained.
TodoMicroMT3608SKU226alsoinstock2901.60ARS; https://www.todomicro.com.ar/226-fuente-step-up-mt3608-arduino.html ; usefulsame-storeconsolidationwithchargerbutdimensions/3Vcurrentnotpublishedthere, noactualshippingquote. SKU226+708goods5194.80 vsNubbeo3499+7082293.20goods5792.20:597.40lessgoods,NOTvalidateddeliveredcomparison.

### Honest route cost/envelope
Cell+Nubbeoboost **18498.99goods+11980actualseparateshipping=30478.99ARS**, bothWed9confirmedat1112. AddSKU708goods2293.20 gives **32772.19ARS plus unquotedchargertransport**, BEFOREmatchedswitch/keyeddisconnect/fuse/wire/resistorifneeded. NotafinalcompleteBOMtotal.
Cellandboostside-by-sidehypotheticalminimumfootprint50×37mm,height10mmBEFOREwire/insulation/clearance; stacked50×20×16mmBEFOREclearance. Thesearepackingcalculations,NOTproofTIcavityfit; donotcompresspouch. Chargingexternallymeanschargerneednotfitinside.
**Outstandingqualification:** cellcurrent+protection+chargecurrent; 3Vboostloadcapability; actualfreenon-AAAinternalspace. Noinventedprobabilityorfullkitapproval.

## Route2 — differentboard with documented1Sbattery input, no5Vboost needed forA
ActualnonCandy **SeeedXIAOESP32-S3Plus** HobbyTronicaMLA2246063713/catalogMLA81243255, **29990ARS**, >25stock,21×17.8mm, sellerattributefullheight5mm. IncludesU.FLantennaandlooseheaders; **NOcamera**.
https://www.mercadolibre.com.ar/p/MLA81243255?wid=MLA2246063713
Actual1112shippingcalculator **Wed9free orThu10free**, notgenericsearch. Datasheet/wiki https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/ documentsBAT3.7V, USB5V, lithiumchargemanagement, Pluscharge100mA, typicalWiFiactive81mA. Thisisarealpowerarchitectureadvantage: compatible1ScellfeedsBAT, avoidingexternal5VboostandseparatechargerforONEboard. Needprotectedcellpolarityandallowedchargecurrentchecked; doNOTinferbuilt-inchargechipprovidesbatterydischargeprotection. DoNOTwire1Sto5Vpinordirect4AAAtoBAT. Underconservativeproceduredisconnectbatterywhileprogramminguntilpowerpathconfirmed.
WithaboveLEONTECSbattery: **51979.99ARS delivered** (29990+14999.99+6990). Samecellqualificationandfitunknowns; notapprovedcompleteA+B. **Firmwareport/pinmappingrequiresengineerapproval**: S3isnotC3binarycompatible. PlusB2BspecificallyNOTcompatiblewithXIAOSensecameraboard, socannotclaimthissolvesexistingclassicCAMorBbypluggingcamera. Donotreplacecurrent2SuperMinisoraddthiswithoutuser/engineerdecision.

StandardoriginalS3nonCandySEMAKMLA1882863671/catalogMLA2117543153 **37500ARS,+25stock**,21×17.5mm; actuallisting**Fri11free**, late. SKU100092361Tape&Reel**doesnotincludeantenna/headers**. Rejecteddeadline despiteearliersearchsnippetWed9. https://www.mercadolibre.com.ar/p/MLA2117543153?wid=MLA1882863671 . SEMAKalsoexposesnonCandyXIAOC3offerMLA3732461046 **39900ARS** via https://www.mercadolibre.com.ar/p/MLA2101468175?wid=MLA3732461046&pdp_filters=seller_id:194979492 ; notopened/datedthispass,sodonotclaimtimelystock. Candyexcluded. /tmp/poweralt08-xiao.json,/tmp/poweralt08-plus.json.

## Route3 —2extraAAA and regulated1.5VAAA: technicallydistinct, NOTclosedlocalBOM
2independentAAAinseries~2–3.2VwouldallowboostwithouttouchingTI4AAA; needs2cellholderplusboostpluscellsandadditionalcavity. MT3608minimum2Vmeansnoend-of-dischargeguaranteefor2NiMHnear2V; no2AAAhighcurrent/lowVinperformanceverified. At5V0.6A,2Vinputand85%hypotheticalefficiencyrequires~1.76AfromAAAstring,notautomaticallysafe/currentcapableorlongruntime. Noqualifiedholder+cell+boostcompletequoteobtainedinboundedpass; donotclaimfullroute.
Regulated1.5VLiionAAAtheoreticallymaintains3.0Vwith2cells; mustverifypercellcontinuouscurrent,seriespermission,andlowbattcutoff. Four1.5VregulatedAAAis6VNOTregulated5V; stillnotdirectselectedboardinput. SearchfoundXTAR/EBLfamiliesbutnotactualArgentinaAAAvariantcurrent+stock+arrival≤10verified. DoNOTconfuseAAwithAAAor3.7V10440withregulated1.5VAAA. Noqualifiedlocalpackagepriceclaimed.

## Recommendation to parent
Mostconcretecurrenthardwarepathfortestingexistingboardsisindependent1S+MT3608withverifiedfaststockabove,butcellcurrent/protectionandfitremainexplicitunknowns. MostintegratedA-onlyalternativeisfastnonCandyXIAOS3Plus+1S,reducingpowermodulesbutrequiresfirmwareportanddoesnotreplaceCAM. Reportengineeringcandidatevsqualificationtruthfully. Neededvendorquestionnowisexactcellcontinuous/chargecurrent+protection,nottheunreadableonboardregulator. Noemails/messagesweresent; noexistingcheckoutchanged.
