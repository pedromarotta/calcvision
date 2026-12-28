# Concrete power candidate: S09 fixed5 V — 2026-12-08

## Decision to parent/sourcing

**S09 V8.0 fixed5 V automatic step-up/step-down,19x14x4 mm, published3–15 V input/600mA maximum output is a reasonable compact engineering candidate for ONE selected ESP board from the TI's existingfourAAA.** Source the5 V variant, not3.3/4.2/9/12 V. It is materially simpler than the earlierMP1584-to3.3 V/LDO-modification proposal. **No boardLDOidentification/removal is required for ordinary5 V input.**

My educated assessment: it is plausible for C3text operation and worth a controlledCAM flash-offcapture/upload test. That is not a quantified >50%success probability, certified0.6 Acontinuous at everyinput, or guaranteedclosed-caseautonomy. A low-inputload failure is a test result to respond to—not an excuse to claim it was fullyqualified in advance. Two simultaneouslyoperatingESPboards are **not** within this one-module recommendation; build/testonebranchat a time or sourceone module perindependentunit.

**Latest usercondition:** existingusefulkitmaybebought independently of unresolvedpower. Do notholdthatpurchasehostagetothisreport. This childmade no purchase/cartchange. Parent'sdesignatedbrowserexecutorownsanytransaction. Localprice, stock andarrival are procurementpeer's responsibility; noArgentina-deliveryclaimwasverifiedhere.

## New concrete evidence, not another generic audit

### Supplier-authored S09 family userguide — primary product documentation

https://www.handsontec.com/dataspecs/module/SO9-DC%20Converter.pdf

Actuallyretrieved/readPDFtextandOCRofpages2–3:
- p1:3–15 Vinput,0.6 A,75%efficiency,<50mVppnoise,19x14x4 mm,200uAtypnoload.
- p2: edgepadsVIN+/VIN-/VOUT+/VOUT-/EN; ENconnectedtoVIN+enablesoutput; trueautomaticstep-up/downisdocumented.
- **Importantlimitation:** documentcover/SKUPSU-1014is12 Vvariant, whilep3tableincorrectlylists3.3 V. Itis evidenceoftheS09family/package/powerclass, **not cleanstandalonecertificationof a5 VSKU'sfullloadcurve**. No guarantee fabricatedfromthisinternallyinconsistentguide. Controllerpartnumberandcomponent-levelschematicarenotresolvedbytheguide; its“Schematics”isconnectiondiagram.

### Exact5 V product variant and published envelope — secondary supplier specification

https://www.bastelgarage.ch/components/power-supplies-electricity/dc-dc-converter-step-down/s09-5v-step-up-down-converter-3-15v-to-5v-600ma

Exactproductcode420668,markingS09V8.0:
-3–15 Vinput;fixed5 Voutput;600mAmaximum;
-outputaccuracy±0.1 V;ripple<50mV;75%efficiency;
-19x14x4 mm;ENtoVIN+foron;
-**explicitlywarnslesscurrentmaybeavailableatlowinputvoltage**.

Secondvariantretailer:
https://scccltd.com/products/3-3v-5v-0-5a-step-up-down-module

Offersdistinct3.3 V/5 Vvariants,19x14x4.2 mm,600mAmaximum. Its2.5 Vinputclaimislessconservativethan3 Vabove; thisrecommendationuses**3 Vminimumfamilyclaim**, not2.5 V. No needtorunAAApackthatlowanyway.

### Actualmodulephotosinspected, not labelalone

https://www.bastelgarage.ch/image/cache/catalog/Artikel/420661-420670/420667-92000-1000x1000.jpg
https://www.bastelgarage.ch/image/cache/catalog/Artikel/420661-420670/420668-92003-1000x1000.jpg

Topphotoisfamilyimagewhosefilenamereferences3.3 VSKU; itshows **twoinductors,small6pincontroller,diodeandceramiccaps**. ArrangementisconsistentwithnoninvertingsmallSEPIC-typebuck/boost, **notasingleinductorboost-onlyMT3608board**; thecompletePCBnetlist/controllerIDwerenotestablished. Theactual5 Vbackphotomarks5inavarianttable. Inspectvariantandmeasureoutputbeforeconnection; do notjumperarbitrarypadsassumingselectablevariants.

Thislevelofproductdocumentationandphysicaltopologyissufficientto **selectatestcandidate**. RequiringanindependentcertifieddatasheetfortheentiregenericPCBbeforeanypurchasewouldoverconstrainreasonableengineering. Itisnotsufficienttoskipcommissioningtestsorcallanunrelatedlocalmoduleequivalentfromitsredcolor.

## Compatibility and limits

KeepTIoriginalbatteryfeedintact. **AddaparallelprotectedESPbranchacrossthewhole4AAApack**, notintotheTIfeedandnotfromanindividualcelltap. TIcontinuesseeingitsnativebatteryvoltage; converterregulated5 VgoesonlytoselectedESP'sdocumented5 VinputandsharedGND. ThisdoesnotproveTIwillsurvivetheaddedloadwithoutbatterysag—testit.

A provisionalbenchtestenvelope **4.0–6.6 V atmoduleinput** coversusefulfourAAAexamplesabove/below5 V; actualbatterychemistry,maxvoltage,individualcellconditionandmanufacturerlimitsdeterminerealcutoffs.6.6 Visaconservativefreshalkalineengineeringexample,notallcells'certifiedmaximum.3 Vregulatorminimumis **not a permittedfourAAAdepletiontarget**. Stopforsag/TIreset,abnormalcellheatormismatch; do notextractuntilonecellreverses.

At5 Voutput,usingpublished75%efficiencyascalculationassumption:
-0.30 Aload=1.5 Wout;input **0.50 Aat4.0 V**,0.33 Aat6.0 V;converterheat0.50 W.
-0.50 Aload=2.5 Wout;input **0.83 Aat4.0 V**,0.56 Aat6.0 V;converterheat0.83 W.
-0.60 Amaximumclaim=3.0 Wout;input1.00 Aat4.0 V;converterheat1.0 W.

AddTIload,wiringlossandstartupinrush. Thesearecalculations,notrealcurrentsorthermaltests. **AAAabilitytosupplythecurrentwithoutlargevoltagecollapseisamorematerialriskthantheC3LDO'sunreadablemark.** CAMcurrentpublication180mAflashoff/310mAflashonwasnotapeakguarantee;Wi-Fi/HTTPS/captureburstsneedtesting. Keepflashoff. Ifactualdemandexceedssupplylimit,donotparalleltwoS09outputsoruseabiggercapacitorasacontinuouspowerfix.

**Whyarealbuck-boostusefulhere:**fourAAAcanstartabove5 Vandfinishbelow5 V. Ordinarybuck-only5 Vlosesregulationbelowrequiredheadroom;ordinaryboost-only5 VcanpasshighinputtooutputandcannotprotectC3fromfreshpackovervoltage. S09explicitlyregulatesacrossbothsides. No needtochooseaseparateLiPoandchargerjustbecausePololuisunavailable.

Directcellsarestillanoptiononlywithintheboard'spublished/verifiedrange; nominalfourNiMH4.8 VdoesnotprovethechargedpackisbelowC3'slisted5.5 Vmaximum. Thisreportdoesnotapproveout-of-limitrawcells. Do notreturntotheexternal3.3 V/LDO-removalarchitecturebydefault.

## Minimal practical BOM — one testable independent ESP branch

1. **1x S09fixed5 V19x14 mm** automaticbuck-boost,matchingvariant/topology;notadjustablebuckorboost-onlysoldasambiguous“stepupdown.” No mandatoryPololu.
2. **Shortappropriateinsulatedpowerwire** andsolder/heatshrink/strainrelief. Existingkitwirecountsifitsgauge/conditionandtestedsupplydropareadequate; no obligatorynewroll. AvoidlooseDupontastrunkpermanentpower.
3. **1physicalpolarizeddisconnect** inESPpowerbranch,oranequallyunambiguousservicedisconnect,soUSB/CAM-MBcannotenergizetheAAAbank. Aconvenientratedswitchisoptional;ENcanreduceidlebutENaloneis **notUSBsourceisolation**. TIlinkdisconnectduringinitialserviceuntilsignalbackfeedischecked.
4. **Coordinatedbranchshortprotectionnearbatterytap**, sizedforactualwire/currentandinrush. AcompactDCfuse/PPTCispractical;donotfreezearbitrary2 Aratingwithoutcoordination. Cells/stockwiringareunfusedenergy sources; do notsolderanunprotectedlongbranchandcallitfinal. Appropriatesmallinsulation/holdermountingpartsincludedinphysicalenvelope.
5. **Outputbulkcapacitorasdevelopmentspare**, e.g.220–470uF>=10 V, **notprovenmandatoryfinalBOM**. Addonlyifloadtestindicatesneedandverifyregulatorstartup/stability/inrush. Existingboard/moduleceramicsstay. No prescribedexternalSchottky+capseverywherewithoutameasuredreason;seriesdiodedropalsocostsheadroom/heat.
6. Existingmatched4AAAthatstillpowerTI;freshcellsforloadtestifexistingonesarenothealthy. **Noextrabatterybank/TP4056/LiPocharger** forthisbranch.

Themodulehasonboardinductors,rectificationanddecoupling;thepurchaseneedisnotabarecontrollerchipplusacustomSEPICdesign. OneS09canbereusedsequentiallybetweenCAMandC3;twoindependentinstallationsneedtwobranches.

## Requiredquickcommissioning, beforeinstalledautonomyclaim

1. UnconnectedESP:checkcorrect5 Vvariant,polarity/outputwithcurrent-limitedbenchsource. Sweep4.0,4.8,5.0,5.5,6.6 V,includingpowercycling. AppropriatesourceindependentofunknownAAAforfirstcommissioning;nevercurrent-meteracrosscells.
2. Testdummyloadandactualboard:0.1 A,0.3 Aand0.5 Astepswherewithinactualmodulecapability;measureat**boardpins**,notonlyconverterpads. Observeoscilloscopeovershoot/dropifavailable;DMMcannotexcludefastspikes. Nominalpublished5.0±0.1 V/<50mVrippleisreference,targetnoreset/unstablerail. Do notintentionallytest6.6 Vdirectintoboard.
3. BootCAMflashoff,repeatcapture+Wi-Fi+HTTPSrequests;testC3text/serverflowseparately.Record3V3brownout/resetandpeakcurrent. Thermalcheckafterseveralminutes;plasticclosure/hotspotscanchangeit.
4. RealfourAAATIparallelbranch:turnTIon,runESPburstwhilecheckingpack/module/boardvoltagesandTIoperation. IfbothdrawdownpackandTIresets,sourcevoltageregulationalonehasnotclosedproblem. Stopbeforecellmanufacturerlimits;donotdisablebrownoutdetection.
5. DisconnectAAAEPSbranchbeforeUSB/CAM-MB;confirmnopowerbackfeed. Fitmock-upincludesmodule4mmheight,capacitorifretained,fuse/disconnectandbendradius—notjustPCB19x14outline. Unmeasuredcasefitremainsunknown.

## Alternative component route, only if S09 supply/current test fails

AproperidentifiedTPS630xx-typeassembled5 Vbuck-boostwhoseactualinputrangeincludesthe**fresh4AAAmaximum**andwhoseoutputcurrentfitsisanequalengineeringcandidate;TPS63020's5.5 VmaxisnotafullfreshalkalinechoicejustbecauseitsnameissimilartoTPS63070. Inputrangeandoutputcapabilitymattermorethanbrand. LargerXL6009SEPICmodulescanqualifyonlyabovetheiractualminimumstartupvoltageandmustnotbeconfusedwithsingle-inductorboostboards. Neitherisneededmerelytopurchasetheusefulkitnow.

## Status and exact boundary

**Engineeringcandidate identified:**S09fixed5 V. No demandforvendorboardLDOID,firmwaremodificationsorfullmodulecertification. **Localarrivalnotverifiedbythischild**;procurementpeerownsactualoffer/variant/arrival. **Autonomynotyettested**, andsharedAAAcurrent/thermal/casefitremainphysicaltests—notblockersagainstbuyingthealreadyusefulkitundertheuser'srevisedcondition. No speculativeprobabilityassigned. ThisreportdoesnotreopenTI-32historyorclaimapurchaseoccurred.
