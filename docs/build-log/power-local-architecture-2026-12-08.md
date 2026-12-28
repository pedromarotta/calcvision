# Local power architecture redesign — 2026-12-08

## Actionable decision for sourcing now

**Do not require the exotic5 V buck-boost. Source ONE assembled MP1584 adjustable buck as qualified development stock, set to3.30 V, for ONE sequential CAM-or-C3 power branch from the existingfourAAA.** This route is electrically coherent only with the board's onboard LDO isolated/removed before external3.3 V injection, a conservative supervised input cutoff, and actual load/startup tests. It is NOT a promise that the existing clone boards can be injected without modification, that alkaline runtime is useful, or that the complete assembly fits.

The MP1584 primary datasheet was actually read. It specifies **4.5–28 V operating input**; its low UVLO threshold is NOT permission to operate below4.5 V. It also specifically recommends an externalbootstrapdiode when Vin<=5 V or Vout/Vin>65%. Therefore, for a common module whose extra bootstrap circuit is unknown, choose a conservative operating rule **regulator VIN >=5.2 V**, output3.30 V; ratio<=63.5%. Do not source a module on an assumed3 V startup claim. With a series reverse-polarity Schottky, battery cutoff will be around **5.5–5.7 V UNDER LOAD**, depending on measured diode drop. **The actual cutoff datum is5.2 V at the regulatorVIN**, not a guessed fixedpackvoltage. Freshfouralkaline is the appropriate test chemistry for this deliberately restrictedwindow. FourNiMH often falls below this operatingwindow quickly; it is NOT the default cell choice for this version.

Sourcing brief: assembled genuine/identifiableMP1584EN-class buck, input documented>=4.5–28 V, adjustable3.3 V, manufacturer-circuit-compatible onboard capacitors/inductor/Schottky, supply **>=0.75 A continuous atVin5.2–6.6 V/Vout3.3 V** plus testedtransientmargin; prefer >=1 A thermallydemonstrated attheseconditions, not advertised3 A. Require seller's actual PCB+componentheight dimensions and exact offerdelivery<=WedDec9. Large module is acceptable for developmentstock but cannot be called an internal-fit pass. No local seller, stock or delivery was checked by this review; parent sourcing owns that step.

This deliberately uses only part of theAAA dischargecurve. If useful autonomy cannot be demonstrated before the5.2 V cutoff, reject it as an internaldemo supply rather than operating the IC out ofspec. A sourced lower-Vin buck with documented startup/regulation and identified board power isolation would improve this, but must not be inferred from aMini360 title.

## Actual board evidence and external3.3 V requirements

**ESP32-CAM:** finally obtained and read the actual manufacturer-authored **ESP32_CAM_V1.6 schematic**, not only aproductpage: https://raw.githubusercontent.com/SeeedDocument/forum_doc/master/reg/ESP32_CAM_V1.6.pdf . It shows **U2 AMS1117**,5 V input and3V3output, ESP32/PSRAM3V3, downstreamXC6206-2.8 V andXC6206-1.2 V camera rails. Therefore a regulated3.3 V source at the3V3 rail can supply core, PSRAM andcamera regulators. It is not equivalent to random3.3 V injection into an unknownrail.5 V camera-reset/pull-up andflash paths in the actualrevision must be checked; keep theflashLED off and verify reliablecamerareset/startup with5 V unpowered. A3V3 label alone is not proof allclone revisions are identical.

The external3.3 V rail drives theOUTPUT ofU2. An AMS1117 family's unspecified/revision-dependent reverse behavior is not approved sourceisolation. **Remove/isolateU2's outputconnection (or removeU2) on the receivedCAMboard after identifying it and verifying traces.** Do not merely open theupstreambattery switch and assume no reversepath. Confirm3.3 V cannot backfeed theunpowered5 V network in a harmful way. Preserve thedownstreamcamera regulators and3V3decoupling; do not remove them.

**C3 SuperMini:** no exactprimaryschematic/regulatorpart has been established for theactualselectedclone. The pinout exposes3V3/5V/GND but cannot prove theLDO orUSB powerpath. **Identify the actualregulator marking and trace3V3/USB5V before modification; isolate/remove its onboardregulator output as needed.** NeitherXIAOC3's TLV75733 norCAM's AMS1117 identifies thisboard. No generic“bothboards use AMS1117” claim is justified. The selected3.3 V supply architecture remains applicable once thistracecheck is passed; an unopenedclone-specificunknown cannot be eliminated withmore genericcapacitors.

After modifications, onboardUSB/CAM-MB may no longer supplyboardpower. Duringprogramming provide theexternal3.3 V source withsharedground; use verified3.3 VUARTlogic where relevant, and isolate anyprogrammer5 Vpowerwire. NativeC3USBdata can be retained only afterchecking theexactUSB5 Vrail's remainingpaths. Benchflashing beforemodification is simpler. DisconnectTIlink during service untilpowered/unpowered backfeed isverified. **No simultaneousUSB5 V/onboardLDO/external3.3 Vconnection by assumption.** If the user does not accept board-levelsoldermodification, thisarchitecture is NOT a drop-inreplacement; fall back to a proper5 V supply, not an electricallyunsafe shortcut.

## Why LDO, Mini360 and5 V buck are not interchangeable

- A3.3 VlinearLDO from6.6 V dissipates **1.65 W at0.5 A**, **2.48 W at0.75 A**. SmallAMS1117/TLV1117modules cannot be assumed thermallysafe insideplastic. LM1117primaryreference specifies dropout1.2 V at800mA; no reason to choose this hotterpath overbuck. Even a lower-dropoutLDO still dissipates(Vin-3.3)*I. Reject as the minimuminternalcamera supply absent fullthermaldesign.
- MP1584's4.5 Vminimum andbootstrapconditions above are directlydatasheet-backed. Its marketed3 A does not establish a tinyclonePCB's continuouscamera capability. No numericmaxdutycycle guarantee is fabricated here: ratio/biasconditions andtestwindow areused instead.
- Common“Mini360/MP2307” listings frequently quote4.75 Vminimum (sometimes4.5 V). MPSwebsite andmultiplePDFmirrors were blocked/invalid inthisrun; **I did not retrieve a validprimaryMP2307datasheet**. Do not pretend thispart was fullyverified. A sourcedgenuineMP2307synchronousmodule with actualdatasheet confirmingVinminimum,bootstrap/startup and3.3 Vcapacity could be an equal/better replacement; use its documentedminimum +margin atregulatorinput and its actualmodulethermaldata. It is not automaticallya3 Vinputbuck or100%dutyregulator. Parent should send exactoffer+datasheet forreview rather than assume allMini360clones match.
- A5 Vbuck suppliedbyfourAAA needs inputheadroom ABOVE5 V and remains subject to itsminimumVin/bootstrapconditions. A conservativehighcutoff may allow a veryshortfreshalkaline test, but throwsaway evenmore batteryenergy and still needs thermalchecking of theboardLDO. It is not ourrecommendedlocalarchitecture.
- **No rawfourAAAinto5 Vpin**, includingNiMH, and no3.3 Vbuck outputinto5 Vpin; that would cascade onboardLDOdropout and invitebrownouts.

## Quantified load, battery window and thermal budget

Provisionalqualification:3.3 Vnominal, module outputset **3.30 V**, verify startup/settledoutput andloadtransients remain within theactualESP32/ESP32-C3/PSRAMlimits; use **3.0–3.6 V as the usualESP32supply envelope**, not anallowedrippletarget. Target littleovershoot andlowdroop; confirmcamera2.8 Vrail remainshealthy atload. Datasheet/referencevalues are not actualclone measurements.

Designestimate **0.5 Acontinuous at3.3 V =1.65 W**, sourcecapability>=0.75 Acontinuous withtestedWiFipeaks; >=1 A demonstrated capability givesbetter margin. ActualCAM5 Vpublished180mAflashoff is NOT directlya3.3 Vmaxload measurement. At5.2 VregulatorVIN and80–90%efficiency,0.5 Aoutput requires **0.35–0.40 A input**,0.75 Aoutput requires **0.53–0.60 A**;1 Aoutput about0.71–0.79 A. At80%efficiency,converterheat is **0.41 W at0.5 A**, **0.62 W at0.75 A**. Adddiodeheat,TIload andwiringloss. Thesearecalculations withassumed efficiency, not guaranteeddatasheetperformance. Testrepeatedcamera+HTTPS requests beforeinternalinstallation.

This cutoffmeans nohonest runtimecan be inferred from“AAA800mAh.” Alkalinecapacityat~0.4–0.6 A and thefractionremainingabove~5.5–5.7 V pack varywidely. It might support ashortdemonstration or might sagbelowcutoffimmediately onoldcells. Specifymatchedfreshcells, measureactualVinunderload, andstopwhenthe5.2 Vcriterionfails. Noanomalouscellheat/repeatedbrownoutallowed. Noautomaticundervoltagecutoffisclaimed: superviseddevelopmentonlyuntilimplemented/tested.

## Minimum coherent BOM — ONE internallyselectedboard at a time

1. **1 assembledMP1584buck** qualifiedasabove; adjustonbenchBEFOREconnectingtheboard, mark3.30 V, securetrimmeragainstaccidentalrotationwithcompatibleinsulatingmethodaftertest. Inspectunloadedandloadedvoltage; aDMMcannotruleoutfastspikes.
2. **1 Schottkyreversepolarityelement** rated>=1 Acontinuous withdocumentedlowdropat0.6–0.8 A andadequateinputvoltagerating;1N5819electricalclassisonecandidate, butactualthermal/packagehandlingmustpass. Betterlowdropidealdiodeifavailableisoptional, notashoppingbarrier. Sourceinputrange/cutoffincludesitsdrop.
3. **1 physicaldisconnect** rated>=1 A DC withactualdocumentedvoltage/currentrating and**1 polarizeddisconnectpair**; disconnectelectronicsbranchfromcellsandprogrammerpowerduringwork. Use2 Aratedswitchifthatistheverifiedavailablepart, notsmall0.3 Asignalrating.
4. **Coordinatedbranchfaultprotection, not arbitrary2 Afuse.** Provisionalqualificationoutput<=0.75 Acontinuous impliesworstplannedinput~0.60 A+inrush. Startwitha**1 A DC-ratedfuse** whoseactualtime/currentcurveallowsmeasuredstartup/shortWiFitransientsbutclearsthebranchfault, andwhoseI²t/interruptingcapabilitysuitsthecellsandwire. Use24AWGpowerwireand>=1 Aratedallconnectors/switch. Ifnormalinputapproaches/exceeds0.8 Aorstartupnuisanceblows, investigatecurrent/inrushfirst; do notblindlyupfuse. PPS/PPTCsubstitutionrequiresitshot/coldhold/tripcurve. Fuseprotectswiringupstream, convertercurrentlimitprotectsdownstream; neitherprotectsfroma3.3 Vtrimerror. Actualfuse/holdercurveandpackagearerequiredsourcingdetails.
5. **1x47uF>=16 V inputbulk +1x220–470uF>=6.3 V outputbulk +2x100nFceramic**, supplementedonboardmoduleceramicsremaininginplace. CorrectpolarityandlowESRcompatiblewiththeactualconverter;bulkisdevelopmentstock, finalvaluesevaluatedforstart/inrush/ripple/stability. ExistingCAMonboarddecouplingisretained. No claimthat470uFisprovennecessaryorfitsspace.
6. Short**24AWGflexiblecopperpowerwire**,red/black;modestlengthonly. ExistingDupontcanbeclippedforTIP/RINGsignals; noextrafinewirerollrequired. Existingkitpowerwiremaycountifactuallysuitable. Kapton/heatshrink/strainreliefalreadycovered. Fuseholders/caps/switchheightmustbeaccountedfor.
7. FreshmatchedfourAAAasneededafterinventory;optional4AAAholderforoff-calculatortest,notsecondinternalbatterybank. Realrails/loadtransientverificationbeforetappingTIbatterycontacts. Nevercurrent-meteracrosscells.

Thisisa **singlebuild sequentialfallback**:powerwiring/regulatorusedwithCAMfirst, thentransferredtoC3ifneeded. Two owned calculators and two C3 boardsdonotrequiretwopowersubsystems. **Twoindependentlyoperableinternalunits require2completebranches**,pluscellinventoryforeach;donotclaimthatfromonebranch.

## Alternatives requiring more parts, not selectedbydefault

**Separate2AAA->5 Vboost:** nominal2–3.3 Vinputdemandsaboostthatstartswithactualminimumunderload, notcommonMT3608advertising3 Vminimumwithoutproof. At2 V/80%and2.5 Woutputneeds **1.56 AfromAAA**,evenharderforcells;newholder+twoAAAoccupyspaceplusregulator. ExistingTIremainsfourAAA. Noverifiedinternalenvelopeandnodocumentedlocallyavailableboostestablished, soNOTtheminimumrecommendation.

**Protected1SLiPo->5 Vboost:** electricallycrediblewithactual3.2–4.2 Vcellrangeanddocumentedboost>=0.5 Acontinuous/1 Atransientat5 V,matchingprotectedcellratingandcharger. At3.2 V/85%,2.5 Wneeds **0.92 A**,5 Wstressneeds **1.84 A**. A500mAhpackmustreallytolerate~2Cnormal/~4Cstress,notjustclaimcapacity. Chargerchargecurrentmustmatchcell;unplugloadandchargeexternallyunlessrealpowerpathimplemented. Packprotectionisnotchargercontrol. Exactcell/charger/protectorstockanddimensionsnotestablished;donotbuyrandompouch/TP4056andclaimcompletefit.

## Genuine blockers remaining, narrowly stated

- **Boardpowerisolation:**CAMschematicisnowknown;actualCAMrevisionandC3regulatortrace/markingmustbecheckedbeforeexternal3.3 Vconnection. Needboardmodificationacceptanceandexecution,notmoreexoticconvertershopping. DoNOTassertbothboardsalreadyverified.
- **Runtimeatconservativeinputcutoff:**demonstraterepeatedcaptures/HTTPSwhileMP1584VIN>=5.2 V. Ifnewcellsfailthisimmediately,thisspecificsharedAAAplanisnotuseful;chooseverifiedlowerVinbuckorprotectedLiPoarchitecture,notundervoltageoperation.
- **Fullinternalphysicalenvelope:**exactoffermoduledimensions,caps/fuse/switch/wireplusactualCAM/lensheightmustfitremovedcoversafely;existingcaliperprovided. NoelectronicsdatasheetcanprovefitinunmeasuredTIcase. Sourcingstockcanproceed,butuser's“onlybuycompleteA+B”hardgatecannotbeapprovedwithoutacknowledgingthisphysicalrisk.
- **Firmware:**cameraCalcVisionclassicboardport/PSRAM/linkpinsandC3TI-32text+reachableMacserverpathremainaspreviouslydocumented;powerredesigndoesnotimplementthem. Neitherpathisguaranteedturnkeywithin1–2days.

## Sourceledger

- ActualCAMV1.6schematic(readPDFtext): https://raw.githubusercontent.com/SeeedDocument/forum_doc/master/reg/ESP32_CAM_V1.6.pdf . U2AMS1117andcameraXC6206railsconfirmed;notcertificationofcartclone.
- ActualMPSMP1584Rev1.0manufacturerPDFviaComponents101mirror(readPDFtext): https://components101.com/sites/default/files/component_datasheet/MP1584-Datasheet.pdf .4.5–28 Voperatingrange,input/outputcapacitorrequirements,bootstrapwarningandthermal/currentarchitectureexamined.
- Modulepage/PCBillustration(secondary,notlocalstock): https://components101.com/modules/mini-mp1584-dc-dc-3a-adjustable-buck-module .Itincorrectlycallsadjustment“boost”insomeprose;MP1584isBUCKonly.
- TIlinearcomparison: https://www.ti.com/product/LM1117 ; https://www.ti.com/product/TLV1117 .TheseareNOTproofactualSuperMinichipisTI/AMS.
- EarlieractualXIAOschematic/TI-32andlocalfirmwarefindingsin docs/power-and-build-closure-2026-12-07.md remainboard-specific,nottheSuperMinisupplyproof.

Noactualnewlocaloffer/price/deliverywasverified.Nocartchanges/nopurchases.Onlythisrequestedreportwritten.Qualifiedstockselectionisnotapprovaloftheuser'scompleteinternalfit/delivery/firmwaregate.
