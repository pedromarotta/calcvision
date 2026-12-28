# Validation acceptance — Plan A / B

User request: validate both routes, not another purchase review. Both must input mathproblem, obtain AIresponse, show it on original TI84screen, preserve normal TIoperation.

## Available hardware checked
Dec8 local system_profiler SPUSBDataType reported only host buses; /dev/cu.* no ESP/TIUSBserial device. Cannot flash, measure voltage/current, capture realOV2640, verify realTIlink or closed-shellfit in this run. No software pass substitutes for those.

## Executable development checks
- Separate exact builds for classic ESP32CAM and C3SuperMini, no S3mislabel.
- Explicit GPIO collision review (camera/PSRAM/flash/boot/USB), no unverified GPIO1/2copy.
- Typed TIpayload->networkrequest->modelresponse->TIpaging mock tests; cameraJPEG->networkrequest->modelresponse->TIpaging mock tests.
- Error tests offline/timeout/malformedresponse and >1page response.
- Any mocked provider must be labeled, not presented as liveAIaccuracy. Mathcorrectness is separate from integration.

## Physical acceptance gates still required
1. USBflash/serialboot actual purchased board; OV2640capture for camera.
2. Multimeter and actual pullup/reference check; stable TIbidirectionaltransfer. Correct interface not absolute-max3.6rule.
3. Realprompt entered with TIkeys or realcamera, actualIAresponse on TILCD incl symbols/multipage.
4. Proposedregulatedbattery system first validated on bench; startup and sustained simultaneousWiFi/camera load, voltage sag, TIresets, heat and runtime. No sharing battery and USB before backfeed evaluation.
5. Componentenvelope/clearance measured including lens/regulator/levelshifter/insulation/wiring, detachedshellaperture design then fullclosed-caseoptics and WiFitest. A lens opening does alter externalappearance and cannot be called identical.
6. Calculatornormaloperations/reboot preserved; no claim undetectable.

Result terms: BUILD_PASS / MOCK_INTEGRATION_PASS / HARDWARE_NOT_TESTED / BLOCKED. Only actual physical E2E success permits HARDWARE_PASS. No upload/money/spend in this request.
