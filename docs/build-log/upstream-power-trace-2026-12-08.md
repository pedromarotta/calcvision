# Upstream power trace — 2026-12-08

## Result first

**Upstream does NOT establish an external converter as universally necessary.** TI-32's actual PCB sends its external supply straight to a XIAO C3's5 V pad and relies on the XIAO's onboard power circuitry. Current ivan-grebe instructions explicitly connect calculator battery+ directly to XIAO S3 Sense VUSB(5 V), ground toGND, and require fourNiMH. Neither design specifies our proposed extra buck/buck-boost, LiPo, fuse, disconnect, protection diode or extra bulk-capacitor package as project-specific external power BOM. Those were OUR engineering additions, not copied upstream requirements.

**This is evidence of topology/instructions, not certification of arbitrary battery voltage, cloning it onto SuperMini/classicCAM, or proof that all claimed internal camera builds were physically demonstrated.** Important history: ivan-grebe removed an explicit hardware-untested disclaimer onNov27; that textual deletion alone is not a physical verification result.

No shopping/cart changes, purchases or new architecture proposed. Only this report written in final form. Raw-source line references below exclude web-fetch wrappers. Commits pinned at review time.

## 1. ChromaLock TI-32: actual KiCad/PCB, not a guessed BOM

Pinned commit **6fa0eeaa888b31a1b1c7a06295dd5fb71cde7e3f**.

Primary board: https://github.com/chromalock/TI-32/blob/6fa0eeaa888b31a1b1c7a06295dd5fb71cde7e3f/pcb/cheating-calc.kicad_pcb

Exact external power trace, using actual PCB pad nets:
- L228–235: **J1 pad3 -> GND(net7); J1 pad4 -> +5V(net5)**. J1pad1/2 areRING/TIP.
- L441–446: **U1 XIAO pad12 -> +3.3V; pad13 -> GND; pad14 labelled5V -> +5V**.
- Thus **J1pad4 -> the same net as XIAO5Vpad14**, with NO separately inserted regulator/diode/fuse/switch in that carrier net. J1pad3 -> XIAOGNDpad13. The name“+5V” is a netlabel, NOT proof its actual voltage is regulated5 V.
- U1 value atL386 is **MOUDLE-SEEEDUINO-XIAO-ESP32C3**. Legacy footprint pinfunction text includes oldPA labels, so use named boardpad functions/net evidence rather than pretending these are current ESP32 numericGPIOs.
- External board components: **U1 XIAO C3; Q1/Q2 MMBF170; R1–R4; J1**. Q1/Q2 gates connect3.3 V; sources connectGPIOlinkside; drains connectTIlinkside. R1/R2 pullGPIOlines toward3.3 V; R3/R4 pullTI-side lines towardthe+5Vnet. They are **link-level translation components**, not four power-regulation resistors. The resistor values in CAD are simply“R”, not a specified1kohm BOM.
- No additional external bulk capacitor, charger, LiPo or DC-DC power module appears in this carrier schematic/PCB. XIAO's own onboard components are inside U1 and must not be described as“no regulator at all.”

**Battery endpoint limitation:** current repository wiringinstructions are incomplete: documentation.mdL22–29 says“Add Wiring Picture / Insert image here” and refers users to their hardware datasheet. The CAD itself names an external5V/GND connector, not the physical TI battery solder pad. It establishes the straight-through carrier supply topology; it does **not** independently identify battery chemistry, measured pack voltage or exact TI motherboard pad. README links ChromaLock's video Bicjxl4EcJg; this narrow run did not inspect its full footage/subtitles, so I do not assign a battery-terminal fact solely from that link.

### Actual media inspected

Viewed pinned **pcb/built.png** directly:
https://raw.githubusercontent.com/chromalock/TI-32/6fa0eeaa888b31a1b1c7a06295dd5fb71cde7e3f/pcb/built.png

It visibly shows assembledTI-32V0.1carrier, a **SeeedStudio XIAO ESP32-C3** markedmodule, four axialresistors, two smallSOT23devices and externalantenna. Four empty pads are silkscreened5V/GND/TIP/RING. No separate converter/module visible. This is genuine assembled-PCB evidence; **the photo is outside the calculator, and the empty input pads do not show the battery connection**. It cannot establish installedpower/runtime or a cameraS3build. Do not label the C3 photograph as S3Sense evidence.

### Which onboard regulator?

The TI-32 CAD treatsXIAOC3 as a wholemodule; it does NOT specify that module's internalLDOrevision. Manufacturer **current XIAOC3v1.3** schematic previously read identifies **U2 TLV75733PDBVR**. Trace for that documentedrevision is5V/VBUS power circuitry ->3.3 Vregulator -> module3V3/ESP32-C3, with manufacturer's additional onboard charger/powerhandling. However the photographed2024TI-32 XIAO revision has not been established; **do not retroactively assert its historical chip is thecurrentv1.3part**.

TLV757P's1.45–5.5 Voperatinginputlimit is a manufacturer-rating fact for thatpart. A directconnection diagram neither raises thatlimit nor provesfreshalkaline compatibility. This distinction does not imply an externalbuckboost was actually used upstream.

## 2. ivan-grebe/ti84-ai: explicit directbattery instructions, S3 only

Pinned HEAD **7eade9ce4e513be8980b3b80b3c777a017808eb3**.
Primary: https://github.com/ivan-grebe/ti84-ai/blob/7eade9ce4e513be8980b3b80b3c777a017808eb3/README.md

Exact trace in README:
- L3: internal **XIAO ESP32S3 Sense**, OV5640camera.
- L31: useS3Sense, NOTC3; configuredfirmwaredoesnotrunonC3.
- **L33:**“UseNiMH rechargeableAAA batteries(1.2Veach). TheESP32 runs straight off thecalculator'sbatteries.” Warns fourfreshalkaline can exceed6 V; describesfourNiMH asabout4.8 V.
- **L40:**“Red,to battery+ | VUSB(5V) | Power”.
- **L41:**“Black,to ground | GND | Ground”.
- L141: removeonebattery tocompletelykillESPpower.

Therefore **TI4AAApack+ -> wire -> XIAOS3VUSB(5V); TIground -> wire -> XIAOGND; then XIAO onboard5V-to3.3 Vpowercircuit supplies MCU/Sensecamera**. No separate converter instructed. No separatepower-switchpart: removingacell is thedocumentedharddisconnect. Camera is onSenseexpansion, notclassicAIThinkerCAM.

**Exact S3 regulatorchip limitation:** upstreamREADME/config doesnotidentify it. ManufacturerXIAOS3v1.1/v1.2schematicPDFs were retrieved, but readabletext/OCR fromtheavailablePDF didnotresolve thepowerpartlabels; thisrun doesnotconclusively name thatchip. It would be wrong tofill thiswithC3'sTLV75733orCAM'sAMS1117. Manufacturerwiki doescall3V3 theonboardregulatedoutput and5V/VBUS thepowerinput; it also calls for an externalseriesdiode whenfeedingthe5Vpin. **That manufacturer'sdiode instruction is not present in ivan's explicitwiringtable**, so do notclaimtheprojectactuallyincludesonewithoutadditionalmedia.

Manufacturer resource: https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/ ; schematic retrieved at https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32S3/res/XIAO_ESP32S3_SCH_v1.2.pdf . Chiplabel remains unconfirmed here, not silentlyguessed.

### History changes confidence in“demonstrated”

Commit **24c64062d70b174c52e2c5bd9441d501ca9d0384**,2026-11-27, message **“Remove untested wiring disclaimer from README”**. The precedingpinnedrevision **86f33f479189bcf9b2d32e32ccfd330fa1331d51**, README **L43**, explicitlysaid:

> “Not yet tested on hardware. These pins are based on the video's diagram, not a confirmed build.”

It suggests swappingTIP/RING pins andreflashing onERR:LINK. Thebatterytable andNiMH instruction were already there. CurrentREADMEremoval increasesclaimstrength in prose but doesnotprovide a hardwaretestlog, installphoto, railmeasurements orruntime. The citedinstallationvideo originallyusesC3andnocamera;README says cameramounting islefttobuilder. **Report the directbattery hookup as explicitupstreaminstruction, not independentlydemonstratedclosedS3camera success.** No actual battery-current/voltage trace was found in reviewedfiles.

## 3. dotkaio fork: currentCE workflow is not standardTI84internalproof

Pinned HEAD **7a1b00d42f6ecdf7f5e4a9b9b11c6e2446b610af**.
Primary: https://github.com/dotkaio/ti84-ai/blob/7a1b00d42f6ecdf7f5e4a9b9b11c6e2446b610af/README.md

- L3–8: nowtargets **TI84PlusCEPython**, XIAOS3Sense, nativeTIAICEprogram, USBhost/CDC.
- **L25–29:** firstbenchtest usescalculatorUSBOTGhost -> USBdatacable -> XIAO; explicitlyrequiresverifyingVBUS/powerbudget beforeWi-Fi/camera and says old2.5mm/TIBASICinstructionsarelegacy.
- L46–63: legacysectionstillnamesstandardnonCETI84Plus/S3Sense andlinkTIP/RING/GND. **No exactbattery+ -> boardpowerpintable here**.
- L172: legacytext sayspopabattery tocompletelykillESP;“A1.5Vor1.2Vbatteryworks.” This isnot aprecise maximumwholepackrating anddoesnotjustifyfourfreshalkalineontheS3input. Do nottransportCEUSBpowerinstructions to standardTI84 hardware.

History: READMEchangedtowardCEat **970b3c3ab3d694c404691dc171d27c7de5e3e6c3**,2026-12-02,“SaveTI-84CE mathdemoandbenchworkflow”; previousskeletoncommit **7dd28921d25bf668683432522c7b506b8a6a1dd7**. Olderheritedrevision **07293a53ca6149ceca34adf57e02e63656bcbbc6**, README L23–35, identifiesnonCE/S3/internal-link andTIPD0/RINGD1 butstilldoesnotprovide exactbatteryterminalwiring. ItsL141 hastheremovebattery/1.5Vor1.2Vsentence. **Internalpowerroute is not fullydocumented there; do notinventonefromtheforkname.**

## 4. What this does NOT establish about the selected stock

- **SuperMiniC3:** notXIAOC3; upstreamcarrier/modulelabeldoesnotidentifyitsLDO, charger, fuse, diode or5Vrailrating. No exactcloneprimaryschematic was established. Directbatterycloningstillneeds theactualboard/part/ratingtrace.
- **ClassicESP32-CAM:** notXIAOS3Sense. ItsmanufacturerV1.6schematicactuallyshows **U2AMS1117 from5Vto3V3**, thenXC6206camera1.2/2.8 Vrails. Thisisboard-levelevidencefromthatschematic, notproofthatupstreamTI-32/ti84-ai usedclassicCAMinternally. Reference https://raw.githubusercontent.com/SeeedDocument/forum_doc/master/reg/ESP32_CAM_V1.6.pdf . No exactclassicCAMbatteryconnection isdemonstrated bythesethreeprojectfiles.
- **Actualreceivedclonevsreference:** comparecomponentmarkings/revisionandpowertraces. ProjectsuccesswithoneXIAOdoesnotvalidateanotherregulatorboard, and thefactthatregulationisonboardmeansexternalregulationisnotautomaticallynecessaryin everycase.

## Corrections to earlier blanket claims

1. **Overstated:**“internalpower isunsolved because noexternalregulatorwasbought” / “external5Vbuckboost iscriticalforeverybuild.” **Correct:** upstreamalreadyincludesregulationONtheXIAO andexplicitlyinstructsdirectNiMHpackconnectionforS3. ExternalregulatorisnotpartofthatdocumentedminimumBOM. Ourselecteddifferentboardsstillneedproperratingverification,not adefault insistenceonspecialPololuhardware.
2. **Overstated:** extra2Afuse/switch/Schottky/bulkcaps/LiPoareasnecessaryupstreamcomponents. **Correct:** carrierhaslinkMOSFETs/resistors;directpowerinstructionsdonotshowthoseaddedpowerparts. Theywereourprotection/service/robustnessproposals. Anyfinalrecommendedadditionmustbejustifiedwithactualboardrating,source/load/wireandusergoals;notpassedoffashistoricalnecessity.
3. **Overstated:**“publishedinternalS3camera”provesclosedfitandtestedpower. **Correct:** readmeclaimsandtopologyexist;olderdisclaimerexplicitlydeniesconfirmedhardwarewiringanditsremovalaloneisnotatest. ActualTI-32assemblyphotoisC3outsidecase,notS3camera.
4. **Notretracted:** freshfouralkalinecanexceed5Vandpartoperatinglimitsstillapply.4x1.2VnominalNiMHdoesnotbyitselfprovepeakchargedvoltage/current/thermalheadroom. Needactualboarddatasheet/revisionandmeasurement;donotfillunknownswithaveryconfidentdirectconnectionrecipe.
5. **Notretracted:** benchUSBisnotproofofautonomousinternaloperation;classicCAM/C3firmwareportsandphysicalfitcannotbevalidatedbypowerBOMarithmetic.

**Practical takeaway:** startbyreproducing/understandingtheupstreamboard'sactualONBOARDpowerpath,thenverifythechosenalternative'sinputratingandrealcellrange. Donotaddregulatorstockasapreconditionjustbecauseitsabsencewascalledablockerearlier. Equally,donotinterpretthiscorrectionasanapprovaltoraw-feedtheunidentifiedSuperMiniorclassicCAMfromfreshAAA.
