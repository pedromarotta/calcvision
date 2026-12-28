# Board-specific wiring/software review — 11 Dec 2026

Scope: purchased2xESP32C3SuperMini and classicESP32CAMOV2640+CAMMB, monochromeTI84Plus. Exact physical PCB variants/revisions NOT identified from photos yet. No soldering/flash performed.

Logical signal mapping in existing local firmware (not approval to connect bare pins):
- C3SuperMini: numericGPIO4 -> verified bidirectional open-drain level interface -> TRS2.5mm tip; GPIO5 -> second channel -> ring; GND -> sleeve/common ground.
- ClassicAIThinker-compatibleESP32CAM: GPIO13 -> interface -> tip;GPIO14 -> interface -> ring;GND -> sleeve/common ground. KeepSDsocketEMPTY. Camera already connects via ribbon; no manual wiring of all camera signal pins.
- TRS tip=point,ring=middlemetalcontact,sleeve=base. Map cable conductors by resistance with power removed, never by insulation color. First use purchased plug/cable so no internal calculator pad identification is necessary.
- Firmware setLines and board_pins verified locally. Espressif GPIO docs confirmC3 reservedflash12–17 andUSB18/19; officialCameraWebServerAIThinker pin map matcheslocalcamera map.
- Interface purchased is advertised5V/3.3VI2C converter, not demonstrated safe with actualTIrail. MeasureTIidlevoltage,pullups and inspectPCB before assigningHV/LVreferences. ESPGPIO not5Vtolerant. DoNOTconnectHVto4AAApack or blindly feed5VtoTIlink. Module pullups/backfeed and unpoweredboard states need checks. No unconditional transistor-module wiring recipe or internalpad location approved. Photos of bothboardfaces,calculatorrearlabel andTIjackarea needed to finalize exact solderpoints.
- USBbenchpowerfirst;calculatorownbatteries. No batteryplus->3V3 or unverified simultaneousUSB+battery. NiMHsupplyrange remains unqualified.

Upstream inspected:
https://github.com/ivan-grebe/ti84-ai README explicitlyS3Sense, notC3; XIAOD0tip/D2ring are boardlabels notSuperMiniGPIOaliases. S3camera/power map cannotflashclassicCAM. Repo provides directOpenAI and configportal.
https://github.com/chromalock/TI-32 localpinned6fa0eeaa888b31a1b1c7a06295dd5fb71cde7e3f: sourceesp32usesTIPD1/RINGD10; documentation.md requiresNodebackend/sameLAN. server/routes/chatgpt.mjs textsystempromptonlyDo not use emojis; no explicitoutputcap there.

Recommendation: reuseexistingprotocolandtestedlocalports, notstartfromscratch/notflashwrongbinary.
- Text:firmware/esp32c3_text +validation/plan_b/AITEXT.8xp +validation/plan_b/server.mjs. C3->MacNode->API,allLANreachable;phonehotspotalone notenoughwithoutMac/backend. APIkeyonMac,LANHTTPbenchonly. UppercaseASCIIquestion240chars;responses1536max,pages96chars(6x16). Nativefunctiontokensnotfullysupported,spellSQRT/SIN.
- Camera:firmware/esp32cam_calcvision plusmatchingTIprogram fromexistingprotocol. DirectHTTPSprovider,hotspotinternet+APIkeycanavoidMacatruntimeafterflashing,notphysicallytested. TLS/NTP,PSRAM,cameraactualvariant mustpass. Existingprompt shared/system_prompt.txt generatedtoprompt.h;edit source/regenerate,notgeneratedheader.
- DoNOTmixTIAI/AITEXTprogramanddifferentprotocolfirmware arbitrarily. No APIcharge/networkrequest/credentialsread inthisreview.

Conciseness proposal (not yet implemented): shortdefault<=240characters,finalresultfirstwithunits,1–3essentialworkedsteps,plainASCII,nomarkdown/LaTeX,calculatornotation^sqrt()/fractionsparenthesized,askclarificationifambiguous;DETAILSoptional. Enforcecompleteoutputbudgetandpaginationinsoftware,inadditiontoprompt/provider-specifictokenlimits. Preserveanexplicittruncationstate,not silentlyclipmath. C3existingpromptunder1200chars,max_completion_tokens500;cameraexistingprompt10lines/22charassumptiondoesnotguaranteeoneTIhomescreenpage.

Fresh verification11Dec:shvalidation/plan_b/test.shPASS6Nodegroups,independent4pageTIStringoracle,actualsketchcallbackmock;pytesthost/testsvalidation/plan_a240PASS4.29s. ThisdoesNOTvalidateactualGPIOwaveforms,electricalsafety,cameracapture,phonehotspotrouting,liveAPI,physicalTIexecution,internalfit/power/runtime.
