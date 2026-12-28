# Plan A — classic ESP32-CAM validation (2026-12-08)

## Scope and verdict
Target: AI-Thinker **classic ESP32-CAM + OV2640**, removable CAM-MB programmer,
**standard monochrome TI-84 Plus** (not S3, CE or Silver Edition requirement).

- **BUILD_PASS**: actual classic Xtensa target, not the S3 build.
- **MOCK_INTEGRATION_PASS**: actual ported sketch worker + callbacks run natively
  with mocked camera/Wi-Fi/model/RTOS/CBL transport; real formatter and TI token encoder.
- **HARDWARE_NOT_TESTED**: no attached ESP/TI, no flashing. No live model call or
  photograph/math-accuracy claim. Internal autonomous installation is NOT validated.

Pre-build checkpoint: created isolated port and build directory; Arduino CLI and
core 4.0.0, ArduinoJson 7.4.3, ArTICL installed. Initial exact build failed because
only the S3 SDK was installed: runtime.tools.esp32-libs.path unresolved. Recovered
without touching global packages/config: fetched Espressif's exact classic SDK
4.0.0 ZIP (47,126,914 bytes) into validation/plan_a/artifacts, verified SHA256
2dd193923a6483a00116edfc7026a0789225e345785d4bd7a9871c5e14f8d927,
then passed its path as a per-build property. Existing shared compiler reused.

## Changed paths / sources
Only firmware/esp32cam_calcvision/, validation/plan_a/, and this report owned here.
Existing S3 firmware and all secrets left untouched; placeholder configuration used.

- Adapted S3 sketch, kept application protocol/camera-to-provider flow.
- Copied common formatter.cpp/.h, charset.h, llm.cpp/.h, generated prompt.h,
  ca_roots.h and public secrets.h.example byte-for-byte. Drift regression tests.
- ArTICL (Christopher Mitchell) remains separately installed and unmodified.
- Camera pins checked directly against installed Espressif core 4.0.0
  libraries/ESP32/examples/Camera/CameraWebServer/camera_pins.h,
  CAMERA_MODEL_AI_THINKER.

Camera: PWDN32, reset -1, XCLK0, SDA26/SCL27, D0..D7=5/18/19/21/36/39/34/35,
VSYNC25, HREF23, PCLK22. Actual board revision/clone still needs inspection.
TI link: **tip GPIO13, ring GPIO14**, common ground through verified bidirectional
open-drain voltage translation. Both avoid camera, flash6..11, PSRAM16/17,
boot straps0/2/5/12/15 and programmer UART1/3. **SD socket empty, no SD init**;
13/14 are NOT available if microSD is fitted. No status/flash LED driven.

Other fixes: PSRAM required; one SVGA JPEG buffer instead of two; camera-init
failure guards; null worker guard; truncated-list rejection; NTP time setup and
bounded clock check before CA-verified HTTPS. No setInsecure/brownout bypass.

## Reproduce
From repository root:

~~~sh
# Only if classic SDK unavailable (local artifacts, no global install):
python3 validation/plan_a/prepare_sdk.py
bash validation/plan_a/build.sh
.venv/bin/python -m pytest -q host/tests validation/plan_a
~~~

Exact build FQBN:
esp32:esp32:esp32cam:CPUFreq=240,FlashFreq=80,FlashMode=qio,PartitionScheme=huge_app,DebugLevel=none

build.sh uses isolated firmware/esp32cam_calcvision/build and optionally
--build-property runtime.tools.esp32-libs.path=<repo>/validation/plan_a/artifacts/sdk/esp32-libs.
No upload command. Huge-app partition: 3,145,728-byte application, 4MB flash, no OTA.
Build/test logs and isolated SDK ignored under validation/plan_a/artifacts/;
ELF/BIN/map ignored under firmware/esp32cam_calcvision/build/.

## Final executable evidence
- Exact board build exit 0: **1,243,727 / 3,145,728 bytes (39%)** program storage.
- Static globals **64,780 / 327,680 bytes (19%)**, reported remaining 262,900.
  NOT measured runtime heap: TLS/frame buffers/worker stack/JSON/base64 allocate later.
- Full offline suite **240 passed in 5.09 s** (226 existing + 14 new).
- ELF32 little-endian Tensilica Xtensa; board definition sets BOARD_HAS_PSRAM, 4MB flash.
- ELF size tool: text 1,068,782, data 204,624, bss 28,937 (these include mapped sections;
  do not confuse data total with runtime internal RAM use).
- Final application BIN 1,243,888 bytes, SHA256
  f43d55018ee09877f172bbd94a1f19d4e159f6fac03ad6e2e1af52b96f1a5316.
- bash syntax check and git diff --check passed; no S3 diff.

## Tests and what they establish
- Native harness includes the actual classic .ino: synthetic frame bytes reach
  askVisionLlm mock; real formatter -> **12 pages** -> real status/string callbacks.
  Checks BUSY/double SNAP, page numbers/clamping, exact padded token length <=176,
  plot payload, BYE, timeout, malformed JSON/empty-answer error propagation,
  camera failure, missing PSRAM, offline Wi-Fi, clock failure and short lists.
  Camera buffers checked returned on model success and error paths.
- Host integration exercises image bytes -> actual Gemini request builder ->
  **mock HTTP response** -> parser -> standard TI-84 simulator + multipage paging.
- Existing tests cover checksum corruption, retry limits, busy/error UI, token
  table against TI tokenizer, C++/Python formatter parity, request shape/parser
  and transient HTTP errors. Static tests pin classic map, GPIO exclusions,
  protocol codes and copied shared-source identity.
- The CBL native transport and TIVar helper are mocks; actual ArTICL physical
  handshake/timing is NOT exercised by native tests. Model API parsing is tested
  in the host implementation plus static/common-source checks, NOT native HTTPS.
- No provider/key used; synthetic marker bytes are not a decodable camera image.
  Passing mocks does not establish optical readability or mathematical correctness.

## Remaining physical acceptance (blocked: hardware absent)
1. Inspect purchased classic board, OV2640 marking and PSRAM; flash via CAM-MB only
   after authorized hardware setup. Check serial boot, camera init, real PSRAM free
   heap and minimum largest INTERNAL block while Wi-Fi/TLS runs.
2. Capture real SVGA JPEG of printed/handwritten math; inspect focus, exposure,
   text legibility, rotation and aperture. Measure repeated capture stability.
3. Measure TI tip/ring rails/pullups and translator behavior first. Then Get/Send
   on the real TI-84 Plus: 176-token pages, error/retry behavior, timing/throughput
   and at least 20 consecutive solve/page cycles. Check calculator normal use.
4. Configure private Wi-Fi/provider settings, confirm actual chosen model
   availability and CA/NTP/HTTPS behavior. Real photo -> real model -> original
   TI LCD, multi-page answer and symbols; independent math accuracy checks.
5. Bench regulated power: inrush, simultaneous camera/Wi-Fi current, droop,
   brownouts/TI resets, heat and runtime. Battery/USB disconnected physically
   until backfeed validated. Existing internal regulator procurement unresolved.
6. Measure complete installed envelope (lens, board, headers, wiring, translator,
   regulator, insulation). Closed-shell clearance, optical aperture, Wi-Fi RF
   and battery replacement verified. CAM-MB removable, not part of internal fit.

No physical fit, power safety, wire throughput or hardware E2E success inferred
from the successful compilation. Do not call this a completed internal device.
