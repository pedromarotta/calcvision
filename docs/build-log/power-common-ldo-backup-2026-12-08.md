# Common LDO substitutes and compact branch protection — 2026-12-08

## Procurement decision, no unavailable-L4940 dependency

**First substitute to source: LM2940CT-5.0 / LM2940CT-5.0/NOPB, TO220, fixed5 V,1 A class**, with its required capacitor network. It is a reasonable **four-alkaline upper-voltage-window experiment** at0.3–0.5 A, not full-range5 V fromfourAAA. Do not substitute ordinary7805/78L05 or an8/9/12 V variant. Existing matched-NiMH nominal5 V controlled direct test remains first overall; no LDO required for that branch.

**Second substitute: LM2937ET-5.0 / LM2937ET-5.0/NOPB, TO220,500mA**, easier capacitor ESR requirements but less peak margin. Prefer LM2940 for CAM; LM2937 is reasonable for a measured C3/flash-offCAM load that demonstrably remains within500mA and thermal limits. Do not promise0.5 A plus larger peaks from a500mA part. No localavailability orarrival invented; procurement peer must match actualoffers/stock.

## Primary datasheets actually read

TI LM2940-N/LM2940C:
https://www.ti.com/lit/ds/symlink/lm2940c.pdf

- Recommended input6–26 V; full specified electrical table includes6.25 V minimum for the5 V variant. At1 A dropout0.5 Vtypical/1 Vmaximum across the stated temperature range; at0.1 A110mVtypical/200mVmaximum. **No invented guaranteed0.3/0.5 A interpolation.** Typical lower-current dropout can extend useful input range, but measure it.
- Initialtest fromfourfreshalkaline: input6.6/6.25/6.0 V, then cautiously5.8/5.6 V only while measuringactualoutput/3V3. Startingaround6.0 V can work at0.3–0.5 A, but it is **not the full6.25 V table guarantee**. TI warns dynamic performance is better with2 V headroom, unavailablefromfourAAA; therefore testactualbursts, not onlydummyDCload. Stopwhenrail/regulationorTIoperationfails.
- COUT **>=22uF**, **ESR0.1–1.0ohm across the expected temperature range**, physicallyclose. This isexplicitSection8/9 guidance, not a guessedcurve. CIN0.47uF is required for a remote/unfiltered supply; useit locally for thebatterylead prototype.
- Quiescent current is mA, not microamp:10mAtypical at the specified5mAload/highheadroom condition;30mAtypical/60mAmaximum at1 A and5 Vheadroom. **Not a guaranteedIq at0.5 A with1 Vheadroom**. Ground current can grow near dropout. Measureinputcurrent andphysicalswitchoffafteruse.

TI LM2937:
https://www.ti.com/lit/ds/symlink/lm2937.pdf

- TO220500mA; SOT223 variant400mA, not equivalentcapacity. Recommended inputVout+1 V to26 V; dropout at500mA0.5 Vtypical/1 Vmaximum;50mA110mVtypical/250mVmaximum. Thusroughly6 Vnominalinput is theconservative5 Vheadroom case; below that is a measuredexperiment, not guaranteedfull-temperature operation.
- COUT **>=10uF**, **ESR0.01–3ohm** overexpectedambient, placedatpins. Inputreference0.1uF; useitattheinput. Readtheapplicationsection, not justfrontpage“allESRbelow3ohm” prose—theapplicationalso states10mohmminimum.
- LowloadIq2mAtypical/10mAmax atspecifiedhighheadroomcondition; at500mA/highheadroom10mAtypical/20mAmax. Near-dropoutactualcurrentrequiresmeasurement.

## Minimal practical capacitor BOM

**LM2940 path:**1xregulator +1x0.47uFceramicinput +1x**47uF16 V or25 V** output capacitor whoseactualdatasheet ESR is0.1–1ohm attherelevantfrequency/temperature.47uF givescapacitancetolerancemargin over22uF;47uF alone does **not** proveESR. A genericunknown22uF±20% couldfallbelow22uF; do not freeze thatasguaranteedminimum.

AknownlowESR47uF cap plus a **0.22ohm seriesresistor in the CAPACITOR branch only** can provide damping ifcapESR+resistor staysbelow1ohm andabove0.1ohm. Do **not** insert0.22ohm into thewholeESPpowerfeed bymistake. Thisis anengineering implementation option, notautomaticstability: theboard'sinputcapacitors also parallelthenetwork, soverifytherailwiththeactualboardattached. IfprocurementhasnoESR-qualifiedcapacitor, buyacommon47uFelectrolytic asdevelopmentstockandreport“stabilitytobetested,” not “TI-requiredESRproven.” No needforanexpensive10packorcertifiedassemblybeforebenchwork.

**LM2937 path:**1xregulator +1x0.1uFinput +1x22–47uF16 Vor25 Velectrolytic/tantalumwithESR0.01–3ohm. WiderESRwindowmakescommoditypartslessfussy, butactualpart/temperatureandloadcapacitancestillmatter. Capacitanceeffectivevalue mustremain>=10uF. Do not substitute arbitraryceramic-only outputandcallitaguarantedesignwithoutcheckingESR/capacitanceandactualwaveform.

Addexistingperfboard,shortappropriatewire,insulation/strainrelief, DCswitch/physicalservicedisconnect andONEcoordinatedbranchprotectiondevice. No LDOremoval/3V3injection. WholeTIpackfeedsTInormally; regulated5 VfeedsonlyESP. DetachCAM-MBforbatteryoperation;disconnectbatterybranchbeforeUSBservice. Neverchargealkaline/NiMHthroughUSB.

## Thermal/load budget, not an optimistic sealed-box claim

At6.6 Vin/5 Vout, externalpassheat0.48 W at0.3 A or0.80 W at0.5 A **plusVin*Iq**. ExampleIq20mAadds0.132 W;thisisexplanatory,notaguaranteed0.5 AIq. CAMonboard5-to3.3 VLDOaddsabout0.51/0.85 W atthesame3V3current. Totalnear1.1–1.8 Wcanbecometoohotinsideplastic.

**ImportantLM2940thermalwarning:** datasheet's23.3°C/WTO220numberisassociatedwithspecificreference/heatsinkconditions in itslayout/thermaldiscussion; do nottreatitasmeasuredfreeairorsealedTIcaseperformance. Useactualpackage/mountingthermalconditionsandtemperaturetest. LM2937TO220tablegives77.9°C/Wunderitsreferenceconditions;0.8 Wwouldcorrespondtoabout62°Crisethere, beforeIq/closedcaseeffects. Thesearecalculationexamples,notmeasuredjunctiontemperatures. Recommendedjunctionoperationto125°Cisnotacomfortabledesigntarget; thermalshutdownisnotnormaloperation.

## Compact low-cost branch protection: one unit, not mandatory 10pack

**PreferredPPTCsearchtarget: MF-R110,1.10 Ahold/2.20 Atripat23°C**, oractualdocumentedequivalent. Onepartonthebattery+ESPbranchnearthetap. Itcanprotectshortinsulated22AWGcopperbranchwiringfromgrossfaults;itdoesnotguaranteeMCUsurvival,reversepolarityprotectionorbatteryoverdischargecutoff.

BournsmanufacturerPDFactuallyread:
https://www.bourns.com/docs/product-datasheets/mf-r.pdf

MF-R110:
-1.10 Ahold/2.20 Atripat23°C;0.85/1.70 Aat50°C;0.75/1.50 Aat60°C. Thisleavesbetter0.5 A+Iqhotmarginthan075/050variants. Confirmactualbranchbursts/inrushandactualambient.
-initialR0.10–0.18ohm,posttrip1-hourRmax0.27ohm. At0.5 Avoltdrop0.05–0.09 Vinitial,upto0.135 Vusingposttripmax;heat0.025–0.045 Winitial. In a narrowNiMHdirectwindoweventhisdropmatters—measurevoltage**afterthefuse**,notonlypack.
-maxtriptime6.6 sat5.5 Atest, **NOT6.6sat2.2 A**. Itripisnotafastprecisecurrentlimit. IfAAAshortcircuitcurrentcannotreachtripregion,itisnotaguaranteedimmediatecutoff. Shortprotectedleads/insulationandactualfaultcoordinationremainnecessary;donotdeliberatelyshortthebatteryforatest.

MF-R075 isanalternative **onlyifmeasuredloadandambientallow**:hold0.75 A/trip1.5 Aat23°C, buthold0.54 Aat50°C/0.47 Aat60°C—marginalfor0.5 Aplusgroundcurrent. R0.18–0.40ohminitial,max0.60ohmposttrip;at0.5 A0.09–0.20 Vinitialdrop,upto0.30 Vposttrip. **Do notchoosea0.5 AholdPTCforaconstant0.5 Abranch**;hotderatingandripplewillnuisance-trip.

**AlternativeifPPTCunavailable/tooohmic:** ONE1 Afastleaded/axialfusewithdocumentedDCrating>=12 Vandadequatebreakingcapacityforthechosenbattery,oronecheap5x20fuse+holderifspaceallows. Checkactualtime-currentcurveandinrush;1 Aisapracticalsearchratingfora0.3–0.5 Abranch,notcertifiedcoordinationwithunknownpeaks. Aproperaxialfusecanbesmallerthanholder;don'tsolderdirectlyontoglassendcaps. NoexactlocalfuseSKU/priceverifiedhere. Preferasinglepart+onecheapphysicaldisconnectoveranexpensive10pack;noarbitraryrequirementforafancyprotectionmodule.

22AWGdoesnotmagicallyapproveeveryconnector/unknownsmallerpigtail. Allconductors/contactsonthebranchmusttoleratethechosenfaultcurveandnormalcurrent. Putprotectivedevice**before**theexposedbranchlength;itdoesnotprotectunfusedwirebetweenpackandit. PTCitselfheatswhentripped;keepitawayfrompouchcells/plasticanddonotencaseitinsulatinggluewithoutthermalreview.

## Bounded conclusion

Procurementcansearch**LM2940CT-5.0 +0.47uF +47uFappropriateESR +singleMF-R110orequivalent**,withLM2937ET-5.0+0.1uF+22–47uFasasecond500mAoption. Thisprovidescommonpartsforavalidupper-alkaline-windowdevelopmentbackup,notuniversal5 Vautonomy. MaintainNiMHdirectasfirstcontrolledexperiment. Essentialtest:actualregulatedoutput/3V3duringWi-Fi/capture,lowloadstartup/oscillation,after-protectionvoltdrop,inputcurrentandthermalrisenearendwindow. No hardwaretest,localarrivalclaim,purchase,externalmessageornewagentused.
