# Results (2026-12-01, Gemini added 2026-12-02)

## Test suite

`.venv/bin/python -m pytest` runs **226 tests, all passing**:
- **Formatter:** no non-ASCII, no LaTeX or backslashes, every line within the width at 16, 22, 24 and 26 columns, word-aware wrapping, long-token breaks, pagination, Y1 extraction.
- **Token table:** checked against TI's tokenizer through tivars, including lowercase and function tokens.
- **Link layer:** TI real BCD encoding, DBUS packets and checksums, simulated Send/Get exchanges.
- **Protocol end to end with a mock model:** paging, plotting, BUSY polling while the worker thread runs, errors, IDLE, truncated payloads retried and then given up after 3 tries, and a noisy wire with random bit errors.
- **C++ firmware against Python:** the formatter output and the token bytes match exactly.
- **Gemini provider (no network):** request shape (system instruction, inline JPEG, low temperature, capped output, minimal thinking), key only in the `x-goog-api-key` header, response parsing (thought parts skipped, blocked answers become a polite refusal), retries on 429/5xx, fallback from thinking level `minimal` to `low`, `auto` prefers Gemini, and the firmware request matches the harness.
- **TI-BASIC program:** it tokenizes to `.8xp` and round-trips, every `Disp` string fits 16 columns, and it uses the protocol commands and status codes.

## Firmware build

`arduino-cli` 1.x with the esp32 core 4.0.0 and ArTICL (git master), plus ArduinoJson 7.4.3. Rebuilt on 2026-12-02 with the Gemini provider (the default, `LLM_PROVIDER 2`):

- `esp32:esp32:XIAO_ESP32S3:PSRAM=opi,PartitionScheme=huge_app`: **compiles**, 1,176,020 bytes (37% of flash), 61 KB globals.
- `esp32:esp32:esp32s3` with `-DBOARD_FREENOVE_ESP32S3_CAM` (default partition): **compiles**, 1,206,160 bytes (92% of the default 1.25 MB app partition; use `PartitionScheme=huge_app` for headroom).

The disk was nearly full, so only the ESP32-S3 toolchain and libraries were installed: the core plus `esp-x32`, `esp32s3-libs` and `esptool`. The RISC-V toolchain was skipped. The firmware has not run on hardware yet.

TLS stays verified. `generativelanguage.googleapis.com` serves an ECDSA chain (WE2, then GTS Root R4, cross-signed by GlobalSign Root CA) or an RSA chain (WR2, then GTS Root R1). `shared/ca_roots.pem` now holds GTS Root R4, GlobalSign Root CA and GTS Root R1, checked with `openssl s_client` on 2026-12-02.

## Real end-to-end LLM calls: Gemini (default since 2026-12-02)

Key: `GEMINI_API_KEY` from the macOS Keychain (an AI Studio free-tier key). It is sent only as the `x-goog-api-key` header. The request is REST `generateContent` with the shared system prompt as `systemInstruction`, the JPEG inline, temperature 0.2, `maxOutputTokens` 1024 and the least thinking each model allows.

### Model choice

- `gemini-2.5-flash` is listed for this key, but calls return **HTTP 404: "no longer available to new users"**. So it was not an option.
- `gemini-3.8-flash` (newest listed) rejects thinking level `minimal` (HTTP 400; the code now falls back to `low`). It then returned **HTTP 503 "high demand"** after retries and a 101 s read timeout on the next image. It is unusable today.
- `gemini-3.5-flash` vs `gemini-3.5-flash-lite`: two passes over the 5 images each (10 calls per model).

| Model | Correct | Median latency | Range |
|---|---|---|---|
| gemini-3.5-flash | 10/10 | 2.4 s | 1.4-3.0 s |
| gemini-3.5-flash-lite | 10/10 | 1.8 s | 1.2-2.7 s |

**Default: `gemini-3.5-flash`.** Both are fully correct on these easy problems. The full model is the safer bet on harder IB problems and real camera photos, and lite saves only about 0.6 s out of a 7-10 s loop. Lite is one flag away: `--llm-model gemini-3.5-flash-lite` (or `LLM_MODEL` in `secrets.h`).

### `vision.py`, all 5 images, default settings

Command: `python host/vision.py host/test_images/* --json out.json` (provider `auto`, which picks Gemini).

| Image | Latency (Gemini) | Latency (`claude -p`, 12-01) | JPEG | Correct? | Pages at 22x8 | Y1 |
|---|---|---|---|---|---|---|
| quadratic.png | 1.5 s | 10.1 s | 22 KB | yes (x=2, x=3) | 2 | X^2-5*X+6 |
| derivative.png | 1.7 s | 8.3 s | 22 KB | yes (6x sin x + 3x^2 cos x) | 2 | 6*X*sin(X)+3*X^2*cos(X) |
| integral.png | 2.7 s | 8.4 s | 17 KB | yes (12) | 2 | 2*X+1 (the integrand) |
| kinematics.png | 2.2 s | 9.8 s | 36 KB | yes (44.1 m) | 2 | 0.5*9.8*X^2 |
| quadratic_photo.jpg | 1.8 s | 5.2 s | 93 KB | yes, from the rotated, noisy photo | 2 | X^2-5*X+6 |

Median: **1.8 s with Gemini vs 8.4 s with `claude -p`** (about 4.5x faster; part of the CLI figure is its 2-4 s start-up).

### Raw model output, derivative.png (gemini-3.5-flash)

```
1. Product Rule:
   d/dx(u*v) =
   u*dv/dx + v*du/dx
2. Let u = 3*x^2
   and v = sin(x)
3. du/dx = 6*x
   by Power Rule
4. dv/dx = cos(x)
   by Trig Rule
5. Combine parts:
   3*x^2*cos(x) +
   6*x*sin(x)
ANS: 6*x*sin(x)+3*x^2*cos(x)
Y1=6*X*sin(X)+3*X^2*cos(X)
```

### Simulated full loop with Gemini, all 5 images

Command: `python host/simulator.py --image <img> --keys ENTER,RIGHT,GRAPH,CLEAR` (provider `auto`).

| Image | upload+LLM | Link (sim) | Busy polls | Render (est.) |
|---|---|---|---|---|
| derivative.png | 1.58 s | 1.51 s | 9 | 1.76 s |
| integral.png | 1.60 s | 1.47 s | 9 | 1.58 s |
| kinematics.png | 4.91 s | 1.44 s | 25 | 1.41 s |
| quadratic.png | 1.42 s | 1.36 s | 8 | 1.06 s |
| quadratic_photo.jpg | 1.86-2.08 s (3 reruns) | 1.36 s | 10 | 1.06 s |

Every run ended on the right answer page and plotted Y1. Screen for the photo:

```
+----------------------+
|AI TUTOR           1/2|
|1. FACTORING RULE     |
|2. FIND 2 NUMBERS THAT|
|MULTIPLY TO 6 AND     |
|ADD TO -5: -2 AND -3  |
|3. (X - 2)*(X - 3) = 0|
|4. ZERO PRODUCT RULE  |
|5. X - 2 = 0 OR       |
|X - 3 = 0             |
|<> PAGE GRAPH CLEAR   |
+----------------------+
```

**Expected time from ENTER to the first page with Gemini: about 4-6 s** (capture 0.25 s, model about 2 s, plus first-page link and render), against 7-12 s before.

### Free-tier rate limits (observed)

- About 45 Gemini calls in roughly 30 minutes: no HTTP 429 was seen with 3.5-flash or 3.5-flash-lite at one call every 2-3 s.
- One simulator run on `quadratic_photo.jpg` ended in a Gemini HTTP error (the status code was not logged at the time). A rerun 20 s later worked, and 3 more runs passed. The simulator now shows `ERROR HTTP <code>` and logs the detail, like the firmware.
- `gemini-3.8-flash` was overloaded (503) at the same time, so model load matters more than our own rate.
- For the demo: keep one model, don't hammer the key from several devices at once, and keep a paid key or the `claude -p` fallback (`--provider claude-cli`) ready.

## Earlier end-to-end LLM calls: `claude -p` (2026-12-01)

There is no `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` on this machine (env or Keychain), so these calls went through the documented fallback: `claude -p` (Claude Code CLI) reading the image file.

- The latency includes about 2-4 s of CLI start-up.
- A direct API call from the ESP32 skips that start-up but adds the TLS handshake and an 800x600 JPEG upload, so expect a similar total; measure it on day 1.
- The prompt at the time of this batch said 24 columns. It now says about 22.

| Image | Latency | JPEG | Correct? | Pages at 22x8 | Y1 |
|---|---|---|---|---|---|
| quadratic.png | 10.1 s | 22 KB | yes (x=2 or x=3) | 2 | X^2-5X+6 |
| derivative.png | 8.3 s | 22 KB | yes (6x sin x + 3x^2 cos x) | 2 | 6X*sin(X)+3X^2*cos(X) |
| integral.png | 8.4 s | 17 KB | yes (12) | 1 | - |
| kinematics.png | 9.8 s | 36 KB | yes (44.1 m, rounded to 44 m) | 2 | 4.9X^2 |
| quadratic_photo.jpg | 5.2 s | 93 KB | yes, from the rotated, noisy, shaded photo | 2 | X^2-5X+6 |

Median latency: **8.4 s**. Range: 5.2-10.1 s.

### Raw model output, derivative.png

```
1. Product rule:
d/dx(u*v)=u*dv+v*du
2. u=3x^2, du/dx=6x
3. v=sin(x)
4. dv/dx=cos(x)
5. Plug in:
6x*sin(x)+3x^2*cos(x)
6. Factor 3x:
3x(2sin(x)+x*cos(x))
ANS: 6xsin(x)+3x^2cos(x)
Y1=6X*sin(X)+3X^2*cos(X)
```

## Simulated full loop (calculator + ESP32 + link), real LLM

Command: `python host/simulator.py --image host/test_images/derivative.png --provider claude-cli --keys ENTER,RIGHT,GRAPH,CLEAR`

```
provider        claude-cli (claude CLI default)
capture           0.25 s  (camera grab, modeled on laptop)
upload+LLM        5.52 s  (measured; JPEG 22 KB)
format             2.1 ms
link transfer     1.48 s  (simulated @ 1200 B/s: answer pages + plot, 0 retries)
busy polling      5.85 s  (28 polls, overlaps the LLM wait)
render            1.58 s  (estimate, 396 chars on ti84plus)
```

- Capture time is modeled (OV2640 SVGA grab, about 0.25 s).
- Link time is simulated at 1200 B/s. No measured throughput figure for ArTICL on a TI-84 Plus has been published, so **measure it on day 1**.
- Render time is an estimate: about 4 ms per character for `Text(` on a TI-84 Plus.
- **Expected time from pressing ENTER to the first page: about 7-12 s.** Most of that is the model.
- **Sync tests:** the generated firmware headers (prompt, CA roots) and the protocol codes match the Python side.

## Open risks (verify on hardware, in this order)

1. **Link voltage.**
   - Measure tip and ring against the sleeve on the purchased TI-84 Plus, then choose Option A or B in wiring.md.
   - Don't connect 5 V to the ESP32 directly.
2. **ArTICL on the ESP32-S3.**
   - ESP32 use of ArTICL is community-proven (TI-32 on an ESP32-C3, TI-84_ESP32 on an ESP32), but not on the S3.
   - Wi-Fi interrupts could disturb the bit-banged timing. ArTICL's tolerances are generous (100 ms per bit phase), so this should be fine.
   - If it isn't, run the link on core 1 at a higher task priority.
3. **`Get(Str1)` page size.** TI-32 proved 100-character strings, and our pages are up to 176 tokens. If long strings fail, use H=4 (88 tokens per page) by changing `8->H` in AITUTOR.
4. **Real formats.**
   - Some TI endpoints use the 10-byte TI-85 real layout. The firmware decodes both, and encodes with ArTICL's `longToReal8x(model)`.
   - The status list is the first thing to check with the `0` key test.
5. **Text width.**
   - Small-font characters vary in width: most are 4 px, while M and W are wider.
   - 22 characters fit 94 px for typical text. A line full of wide letters may be clipped at the right edge.
   - If that happens, lower W to 20 in AITUTOR. The ESP32 wraps to whatever W the calculator sends.
6. **Direct API call from the ESP32.**
   - The Gemini request is built exactly like the harness (same prompt, model, temperature, output cap and thinking level; a sync test checks this), and the harness call is proven live. The firmware call itself has not run on a board yet.
   - It retries HTTP 429/5xx twice (2 s, then 4 s) and falls back from thinking `minimal` to `low` if a model rejects it.
   - Check the serial log for `ERROR HTTP 4xx`. The API's error JSON is printed there.
7. **Calculator settings.** `String>Equ(` writes Y1, and AITUTOR toggles FnOff/AxesOff while showing text. The program turns axes and functions back on at exit, but it overwrites the student's Y1 when they press GRAPH.
