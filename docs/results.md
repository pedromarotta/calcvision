# Results (2026-12-01)

## Test suite

`.venv/bin/python -m pytest` runs **205 tests, all passing**:
- **Formatter:** no non-ASCII, no LaTeX or backslashes, every line within the width at 16, 22, 24 and 26 columns, word-aware wrapping, long-token breaks, pagination, Y1 extraction.
- **Token table:** checked against TI's tokenizer through tivars, including lowercase and function tokens.
- **Link layer:** TI real BCD encoding, DBUS packets and checksums, simulated Send/Get exchanges.
- **Protocol end to end with a mock model:** paging, plotting, BUSY polling while the worker thread runs, errors, IDLE, truncated payloads retried and then given up after 3 tries, and a noisy wire with random bit errors.
- **C++ firmware against Python:** the formatter output and the token bytes match exactly.
- **TI-BASIC program:** it tokenizes to `.8xp` and round-trips, every `Disp` string fits 16 columns, and it uses the protocol commands and status codes.

## Firmware build

`arduino-cli` 1.x with the esp32 core 4.0.0 and ArTICL (git master), plus ArduinoJson 7.4.3:

- `esp32:esp32:XIAO_ESP32S3:PSRAM=opi,PartitionScheme=huge_app`: **compiles**, 1,171,192 bytes (37% of flash), 61 KB globals.
- `esp32:esp32:esp32s3` with `-DBOARD_FREENOVE_ESP32S3_CAM`: **compiles**, 1,206,624 bytes (38%).

The disk was nearly full (1.8 GB free), so only the ESP32-S3 toolchain and libraries were installed: the core plus `esp-x32`, `esp32s3-libs` and `esptool`. The RISC-V toolchain was skipped. The firmware has not run on hardware yet.

## Real end-to-end LLM calls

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
   - The request is built exactly like the harness: same prompt, model, effort and refusal fallback. But it has not run, because no API key was on this machine.
   - Check the serial log for `ERROR HTTP 4xx`. The API's error JSON is printed there.
7. **Calculator settings.** `String>Equ(` writes Y1, and AITUTOR toggles FnOff/AxesOff while showing text. The program turns axes and functions back on at exit, but it overwrites the student's Y1 when they press GRAPH.
