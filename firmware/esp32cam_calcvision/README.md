# Classic ESP32-CAM Plan A port

AI-Thinker ESP32-CAM with OV2640 + removable CAM-MB programmer, standard monochrome TI-84 Plus. NOT S3, NOT CE. Experimental; no hardware success claimed.

## Attribution/reuse
Adapted sketch from ../esp32s3_calcvision/esp32s3_calcvision.ino. formatter.cpp/.h, charset.h, llm.cpp/.h, generated prompt.h/ca_roots.h and secrets.h.example copied byte-for-byte from that existing CalcVision firmware; regression tests detect drift. ArTICL is the separately installed Christopher Mitchell library, unchanged. Camera map follows Espressif CameraWebServer camera_pins.h CAMERA_MODEL_AI_THINKER.

Changes: actual classic pin map, GPIO13 tip / GPIO14 ring, no SD and no LED, require PSRAM, single SVGA JPEG frame buffer, malformed/truncated list rejection, camera/worker init guards, bounded NTP clock check before verified HTTPS. Keep microSD socket EMPTY; 13/14 are shared with SD. Avoid GPIO12/15 boot straps, GPIO0 camera clock/download, GPIO2/4 SD/flash, GPIO16/17 PSRAM, GPIO1/3 CAM-MB serial. Neither selected TI pin is a boot strap.

Build from repo root: bash validation/plan_a/build.sh. If the installed core lacks the classic SDK, first run python3 validation/plan_a/prepare_sdk.py (pinned vendor ZIP + checksum, local artifacts only). No upload. Tests: .venv/bin/python -m pytest -q host/tests validation/plan_a. Build uses placeholder configuration; no existing secret read/copied. For later hardware setup create private ignored secrets.h from the example.

Use bidirectional open-drain level translation and common ground; first measure TI voltages/pullups. Do not directly connect unverified rails. CAM-MB need not fit inside. Disconnect external battery output before USB; isolate TI link until backfeed is checked. Do not disable brownout. Camera quality, live API/TLS, RF, link throughput, power and installed fit remain unvalidated.
