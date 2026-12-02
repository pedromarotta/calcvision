# CalcVision: an AI study tutor for the TI-84 Plus

Point a tiny camera at a practice problem and press **ENTER** on your graphing calculator. A vision model returns a short, step-by-step worked solution, which you page through right on the calculator screen. If the answer is a function, press **GRAPH** to plot it.

It is built for **studying and homework help**. The calculator program is plainly named `AITUTOR`, every screen says "AI TUTOR", and the start screen says **NOT FOR EXAMS**. The device has no hidden modes. It is a visible camera board on a cable, and it must not be used in exams. IB exam rules forbid stored content and require exam mode anyway.

Built for ShipBA 26 (Buenos Aires, 13 Dec 2026).

```
 [TI-84 Plus] --2.5mm link--> [ESP32-S3 + OV2640] --Wi-Fi/HTTPS--> [vision LLM]
   AITUTOR      Send(/Get(       ArTICL CBL2 + camera            Gemini / Claude / OpenAI
```

## Repo map

| Path | What |
|---|---|
| `host/` | Python harness: `vision.py` (photo or webcam to LLM to calculator pages), `simulator.py` (virtual calculator + virtual ESP32 over a simulated TI link), test images, 226 pytest tests |
| `firmware/esp32s3_calcvision/` | Arduino sketch for ESP32-S3: camera, Wi-Fi, HTTPS to the LLM, the same formatter in C++, ArTICL CBL2 link |
| `calculator/` | `AITUTOR.tib` (TI-BASIC source) and `AITUTOR.8xp` (ready to send with TI Connect) |
| `shared/` | The system prompt and TLS root CAs, shared by the harness and the firmware |
| `docs/` | `research.md` (which calculator, prior art), `protocol.md`, `wiring.md`, `results.md` |

## Quickstart (no hardware)

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python host/make_test_images.py            # synthetic IB problems
.venv/bin/python -m pytest                            # 226 tests

# virtual calculator, canned answer
.venv/bin/python host/simulator.py --image host/test_images/derivative.png --mock

# real model: Google Gemini (default, gemini-3.5-flash, about 2 s per answer)
security add-generic-password -s GEMINI_API_KEY -a "$USER" -w   # paste an AI Studio key
.venv/bin/python host/simulator.py --image host/test_images/quadratic_photo.jpg
.venv/bin/python host/vision.py host/test_images/*.png --llm-model gemini-3.5-flash-lite  # faster, lighter
# without GEMINI_API_KEY, `auto` tries ANTHROPIC_API_KEY, OPENAI_API_KEY, then the local `claude -p` CLI
.venv/bin/python host/vision.py host/test_images/*.png --json out.json
.venv/bin/python host/vision.py --webcam 0            # needs: pip install opencv-python
```

Simulator keys: Enter = snap / next page, `b` = back, `g` = graph, `0` = last answer, `q` = quit. Use `--keys ENTER,RIGHT,GRAPH,CLEAR` for a scripted run, `--bit-errors 1e-4` to see retries on a noisy link, `--provider gemini|anthropic|openai|claude-cli|mock`, and `--llm-model` to pick another model.

API keys (`GEMINI_API_KEY`, `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`) are read from the environment first, then from the macOS Keychain. They are never printed or committed, and the Gemini key travels only in the `x-goog-api-key` header, never in a URL.

## Quickstart (hardware)

1. Wire the board as in [docs/wiring.md](docs/wiring.md). **Measure the link line voltage first.**
2. Install the firmware dependencies:
   ```bash
   arduino-cli core install esp32:esp32
   arduino-cli config set library.enable_unsafe_install true
   arduino-cli lib install --git-url https://github.com/KermMartian/ArTICL.git
   arduino-cli lib install ArduinoJson
   ```
3. Copy `firmware/esp32s3_calcvision/secrets.h.example` to `secrets.h` and fill in Wi-Fi and the API key. The default provider is Gemini (`LLM_PROVIDER 2`, model `gemini-3.5-flash`); 0 = Anthropic, 1 = OpenAI.
4. Build and flash:
   ```bash
   arduino-cli compile --fqbn "esp32:esp32:XIAO_ESP32S3:PSRAM=opi,PartitionScheme=huge_app" firmware/esp32s3_calcvision
   arduino-cli upload  --fqbn "esp32:esp32:XIAO_ESP32S3:PSRAM=opi,PartitionScheme=huge_app" -p /dev/cu.usbmodem* firmware/esp32s3_calcvision
   ```
5. Send `calculator/AITUTOR.8xp` to the calculator with TI Connect. Then run `PRGM > AITUTOR`.
6. Press `0` first. It should show "NO ANSWER YET", which proves the link works. Then press ENTER.

If you edit `shared/system_prompt.txt`, run `python host/gen_firmware_assets.py` to update the firmware header. A test fails if they drift.

## Demo script for the judges (about 2 minutes)

1. **Hook (15 s).** "Graphing calculators are in every IB student's bag. They're great at arithmetic, and they're terrible at explaining why. We turned one into a tutor."
2. **Show the hardware (15 s).** A TI-84 Plus with a thumb-sized ESP32-S3 camera board on its link cable. Point out the AITUTOR start screen: "AI TUTOR, NOT FOR EXAMS".
3. **Live solve (45 s).** Hold a printed IB problem (quadratic or derivative) under the camera and press ENTER. The screen shows TAKING PHOTO..., then THINKING... with a seconds counter. The worked steps appear about 4-6 s later. Page with the arrow keys and read one step aloud ("product rule: d/dx(uv) = u dv + v du").
4. **Graph (15 s).** Press GRAPH. The calculator plots the derivative it just explained, using its own native graphing.
5. **How it works (20 s).** The calculator runs plain TI-BASIC `Send(`/`Get(`. The board emulates TI's old CBL2 lab sensor, so the calculator needs no hacks or jailbreak. The answer is formatted for a 96x64 screen: ASCII math in TI notation, 22 characters per line, sent as native TI strings.
6. **Backup.** If Wi-Fi or the calculator fails, run `host/simulator.py` on the laptop with the projector. It is the same protocol over a simulated link, with a real model.

**Pre-demo checklist:**
- Phone hotspot, with the SSID already in `secrets.h`.
- A charged power bank for the board.
- A spare calculator with AITUTOR loaded, and a spare cable.
- Printed problems in large font.
- Run the "0 = last answer" link test once.

## Parts list (Argentina, Dec 2026)

Prices are rough. MercadoLibre blocks automated reads, so re-check listings before buying. Dollar figures use the dólar MEP rate of about ARS 1,660 per USD (dolarapi.com, 1 Dec 2026).

| Part | Qty | ARS (approx.) | USD (approx.) | Notes |
|---|---|---|---|---|
| TI-84 Plus / Silver Edition, **used**, local seller | 1-2 | 40k-120k each (estimate) | 25-75 | Must have the 2.5 mm I/O port. A new import is about ARS 200k (USD 120), probably too slow to arrive. **Not a CE.** |
| Seeed XIAO ESP32S3 **Sense** (OV2640, 8 MB PSRAM) | 1 (+1 spare) | ~69k (Desertcart AR, listing unclear) | ~15 (RobotShop) | Default target. A Freenove ESP32-S3-WROOM CAM also works (Desertcart AR ~107k). |
| 2.5 mm 3-conductor plug or TI link cable to cut | 1-2 | 3k-10k (estimate) | 2-6 | Must be TRS. 4-pole aux cables have failed before. |
| 2-channel bidirectional level shifter (BSS138 / TXS0102) | 1 | 2k-5k (estimate) | 1-3 | Only if the lines measure about 5 V (see wiring.md). |
| 100 ohm and 4.7k resistors, jumper wires, heat-shrink | - | 2k | 1 | |
| USB-C power bank (or 3.7 V LiPo for the XIAO) | 1 | 10k-20k | 6-12 | Powers the board. The calculator stays on AAA cells. |
| **Total, one unit** | | **about ARS 130k-230k** | **about USD 80-140** | |

Price sources: [docs/research.md](docs/research.md), [RobotShop XIAO ESP32S3 Sense](https://www.robotshop.com/es/products/seeedstudio-xiao-esp32s3-sense-wifi-ble-ov2640-mic-8mb-iot-embedded-ml), [Desertcart AR XIAO listing](https://www.desertcart.com.ar/products/565596651-seeed-studio-xiao-esp32c3-tiny-mcu-board-with-wi-fi.md), [Desertcart AR Freenove S3 CAM](https://www.desertcart.com.ar/products/518670132-esp32-s3-wroom-cam-board-dual-core-32-bit-240.md).

## Design notes

- **Why the TI-84 Plus and not the CE?** The CE line never had the 2.5 mm I/O port, so it would need USB host and a C program, which requires a jailbreak on current OSes. The TI-84 Plus port with ArTICL CBL2 is proven by TI-32, WIFI-84 and TI-84_ESP32. Details are in docs/research.md.
- **Why strings?** Native TI strings are what TI-32 and WIFI-84 proved over CBL2. Fixed-width lines let the calculator draw line I with a single `sub(`. Uppercase single-byte tokens avoid the known lowercase trouble.
- **Same formatter on both sides.** The C++ port is tested to give byte-identical output to the Python version.
- **Models.** The default is Google `gemini-3.5-flash` with minimal thinking: 10/10 correct on the test images at a median of 2.4 s (docs/results.md). `gemini-2.5-flash` is closed to new keys, and `gemini-3.8-flash` was overloaded when tested. Anthropic `claude-opus-5-5` at effort `low` (`LLM_PROVIDER 0`) and OpenAI `gpt-5-mini` (`LLM_PROVIDER 1`) remain available.

## Open risks

See the end of [docs/results.md](docs/results.md) and [docs/protocol.md](docs/protocol.md). In short:
- The link voltage needs measuring.
- Real ArTICL throughput on the ESP32-S3 is unmeasured.
- `Get(Str1)` with long strings is proven only up to TI-32's 100 characters (ours are up to 176).
- The firmware's direct Gemini call compiles and matches the harness request (checked by a test), but has not run on a board yet. The Gemini free tier is rate limited (see docs/results.md).

## Credits

[ArTICL](https://github.com/KermMartian/ArTICL) by Christopher Mitchell (KermMartian), [esp32-camera](https://github.com/espressif/esp32-camera), [tivars_lib_py](https://github.com/TI-Toolkit/tivars_lib_py), and TI link protocol documentation from WikiTI and the TI-83+ Link Protocol Guide. Prior art: TI-32, WIFI-84, TI-84_ESP32 (no code copied).
