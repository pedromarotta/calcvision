# Plan B executable validation — 2026-12-08

## Results

- MOCK_INTEGRATION_PASS: six Node test groups + independent TIString 4-page oracle + actual sketch callback/worker mock tests.
- TI program built: validation/plan_b/AITEXT.8xp, 297 token bytes, exact tokenizer roundtrip. It has actual Input QUESTION -> Str0 -> Send(Str0), polling and original home-screen Output paging. Not executed on TI hardware/emulator.
- BUILD_PASS: real Arduino ESP32-C3 target compiled and linked: sketch1071931 bytes (81% of1310720), staticRAM39708 bytes (12%, leaving287972). ELF inspected as32-bit RISC-V RVC soft-float; .bin generated. Existing core4.0.0 lacked C3 tools; installed checksum-verified C3 compiler/libs only under ignored validation/plan_b/build/tools with per-command path overrides, no global edits. First full extraction exhausted free space; only generated non-C3 multilib/picolibc caches removed, then extraction resumed retaining C3. Final disk recovered; no user files deleted.
- HARDWARE_NOT_TESTED. No ESP/TI connected according to parent USB enumeration. No flash, physical key input, voltage/current, radio, LCD, timing or fit proof. No live/paid AI calls; no credentials read or changed.

## What was implemented

New firmware/esp32c3_text only: text-only ESP32-C3 firmware, numeric GPIO4 tip / GPIO5 ring, native USB CDC kept on GPIO18/19. No camera/S3/shared changes. Study tutor visibly marked NOT FOR EXAMS. Adapted actual chromalock/TI-32 v0.1 commit 6fa0eeaa888b31a1b1c7a06295dd5fb71cde7e3f, not an invented link protocol. Read actual esp32 callbacks, command handlers, launcher source and server/routes/chatgpt.mjs. Source/license attribution and full GPLv3 copy included. Upstream checkout ignored inside validation/plan_b/upstream; its secrets files were not opened or used.

Keep TI32 C=2 real command, string argument, S completion, E error, Str response and HTTP GET /gpt/ask?question=. Explicitly implement C=15 page argument (upstream MAXCOMMAND=14 otherwise rejects it), add N page count. Max question240 / answer1536 / page96 ASCII characters, six16-character rows of original monochrome TI84 homescreen, row7 prompt. Uppercase arithmetic/token whitelist rejects unsupported input rather than silently replacing mathematical tokens with ?. Native function tokens not supported: spell SQRT/SIN in uppercase letters. Lowercase input unsupported. Decoder consumes byte length correctly; independent tivars token oracle verifies return bytes.

Single-core C3 worker performs WiFi/HTTP while loop services CBL2, result passed by queue, no S3 core1 pinning. Input command timeout10s; WiFi10s; connect3s; read15s; backend provider12s/route13s. Queue failure and unsupported/out-of-range pages are explicit. Exact physical CBL2 scheduling is still unproven.

Backend validation/plan_b/server.mjs: zero npm dependencies, mock by default, binds127.0.0.1. /gpt/ask plain-text fixed Content-Length matching firmware. OpenAI adapter exists, live mode requires explicit --live, OPENAI_API_KEY and PLANB_MODEL. No auto-discovery of existing credentials. No prompt/key logging. Plain HTTP carries question on private LAN; it is not secure/public production transport. No public exposure/port forwarding. Never put API key in board.

## Reproduce offline

Run from /Users/mac/Documents/github/calcvision:

    sh validation/plan_b/test.sh
    # If C3 tools absent: python3 validation/plan_b/install_local_tools.py
    sh validation/plan_b/build.sh

Exact build FQBN: esp32:esp32:esp32c3:CDCOnBoot=cdc,FlashMode=dio,FlashSize=4M. Arduino core4.0.0, riscv32 compiler15.2.0 (esp-15.2.0_20251204), installed ArTICL. Build command/script expands local runtime.tools.esp-rv32.path and runtime.tools.esp32c3-libs.path overrides; output build/c3. Logs: validation/plan_b/logs/build-local.log; initial missing-tools failure build.log; board profile board.json; artifact hashes artifacts.sha256. Uses existing .venv (tivars), clang++17, Node22.12.0. Logs validation/plan_b/logs/tests.log. ASan/UBSan host callback/protocol pass in sanitizers.log (fixed an initial mock queue overread; production queue already uses sizeof(Result)). Actual firmware header is compiled by CLI test; callback test includes actual .ino with mocked Arduino/network/BCD transport. It does NOT simulate GPIO waveforms or execute TI OS. Test groups cover TI-typed fixture -> C++ decode/URL -> localhost HTTP -> C++ pages/TI tokens, bad input lengths/tokens, oversized/duplicate requests, provider payload, offline/timeout/malformed provider/JSON and >1 page. Independent TIString detokenization recovers all four pages. Callback/worker tests cover C=2, S/E/N, C=15, Str1 index/header, page errors, input timeout, HTTP timeout status, malformed content type/body. These are mock tests, not live model accuracy.

## Bench setup after hardware arrives

1. Verify actual SuperMini PCB pins/revision/4MB flash and DATA USB enumeration. GPIO4/5 avoid C3 straps2/8/9, BOOT9/LED8, USB18/19, flash12–17 and UART20/21. GPIO4/5 are alternative JTAG; no external JTAG used. Never copy XIAO D1/D10 labels. Verify TRS continuity; sleeve GND.
2. Measure TI pullups/reference and build a validated bidirectional open-drain level interface. ESP GPIO not5V tolerant. No direct hookup authorized. USB bench power only; isolate battery branch while using USB. Internal autonomous power/fit remain separate blockers.
3. Copy config.local.h.example -> config.local.h (ignored); WiFi2.4GHz, Mac private LAN URL. Never use127.0.0.1 for board SERVER.
4. Start mock backend explicitly on private LAN: PLANB_HOST=<Mac-LAN-IP> node validation/plan_b/server.mjs. Allow local firewall only as needed. Same LAN/hotspot; client isolation may block board-to-Mac traffic. Backend remains running until Ctrl-C; not started persistently by this task.
5. Install AITEXT.8xp with TI Connect over miniUSB. Run PRGM AITEXT; Input SOLVE X^2+2*X-3=0 in caps. Get multi-page answer prominently MOCK ONLY. Verify original TI math operation before/after exit/reboot.
6. Only after mock electrical/link proof, explicitly authorize/configure live adapter/model and run node validation/plan_b/server.mjs --live. All live charges/math quality remain untested. Do not treat fixed quadratic canned mock as arbitrary question solving.

Remaining: physical board flash/boot and GPIO/link timing, actual typed keys/LCD pages, live provider correctness, antenna inside shell, regulated battery power, backfeed, thermals/runtime and fit. No HARDWARE_PASS claimed.
