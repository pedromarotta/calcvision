#!/bin/bash
# No global installs/config changes and no upload. Optional isolated classic SDK.
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p validation/plan_a/artifacts firmware/esp32cam_calcvision/build
extra=()
sdk="$PWD/validation/plan_a/artifacts/sdk/esp32-libs"
if [[ -d "$sdk" ]]; then
 extra+=(--build-property "runtime.tools.esp32-libs.path=$sdk")
fi
arduino-cli compile --fqbn esp32:esp32:esp32cam:CPUFreq=240,FlashFreq=80,FlashMode=qio,PartitionScheme=huge_app,DebugLevel=none \
 --build-path "$PWD/firmware/esp32cam_calcvision/build" "${extra[@]}" \
 firmware/esp32cam_calcvision 2>&1 | tee validation/plan_a/artifacts/build.log
