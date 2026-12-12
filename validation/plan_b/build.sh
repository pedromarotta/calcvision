#!/bin/sh
# GPL-3.0-only. Run from repository root. No global toolchain/config writes.
set -eu
ROOT="$(pwd)"
TOOLS="$ROOT/validation/plan_b/build/tools"
RV="$TOOLS/esp-rv32/riscv32-esp-elf"
LIBS="$TOOLS/esp32c3-libs/esp32c3-libs"
# Some upstream archives have no top-level folder.
[ -d "$LIBS/bin" ] || LIBS="$TOOLS/esp32c3-libs"
[ -x "$RV/bin/riscv32-esp-elf-g++" ] || { echo "Missing local C3 tools: run python3 validation/plan_b/install_local_tools.py"; exit 1; }
arduino-cli compile --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc,FlashMode=dio,FlashSize=4M \
 --build-property "runtime.tools.esp-rv32.path=$RV" \
 --build-property "runtime.tools.esp32c3-libs.path=$LIBS" \
 --build-path "$ROOT/validation/plan_b/build/c3" firmware/esp32c3_text
