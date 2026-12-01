# CalcVision research note (2026-12-01)

Project: an openly labelled AI **study tutor** for practice problems. An ESP32-S3 camera board plugs into a graphing calculator's link port. A TI-BASIC program `AITUTOR` asks the ESP32 to photograph a problem. The ESP32 sends the photo to a vision LLM and streams a short step-by-step solution back to the calculator screen. Hackathon demo: Buenos Aires, 13 Dec 2026.

Every factual claim cites a URL. **UNVERIFIED** marks anything I could not confirm.

---

## (a) Which calculator to buy in Argentina

### Does the TI-84 Plus CE have the 2.5 mm I/O port? No.

- The original TI-84 Plus CE (2015) dropped the 2.5 mm "I/O" serial port that the TI-84 Plus C Silver Edition had. Only mini-USB remains. https://en.wikipedia.org/wiki/TI-84_Plus_CE_series ; https://en.wikipedia.org/wiki/TI-84_Plus_series
- So the port was not removed in a later revision. **No CE variant ever had it**: CE, CE-T (2016, EU, adds a Press-to-Test LED), revision M+ (2019, new PCB and flash), CE Python / CE-T Python (2021), or TI-83 Premium CE. The Wikipedia articles describe none of these as restoring it. https://en.wikipedia.org/wiki/TI-84_Plus_CE_series
- Your belief that "newer CE models removed it" is slightly off. The whole CE line never had it. The last colour TI-84 with the port is the **TI-84 Plus C Silver Edition**. https://github.com/ajcord/WIFI-84 says it supports "calculators with I/O ports, i.e. those up to the TI-84+CSE".
- People in the community confirm that ArTICL does not reach the CE. "I've seen ArTICL, but that only works for the IO port, which the CE doesn't have" (Cemetech, 2018). https://www.cemetech.net/forum/viewtopic.php?t=14741&start=0
- In 2026 TI released the **TI-84 Evo**, which has USB-C and moves Python there. The CE Python is reported as discontinued in 2026. https://en.wikipedia.org/wiki/TI-84_Plus_CE_series ; https://education.ti.com/en/products/calculators/graphing-calculators/ti-84-evo . I found no evidence of a 2.5 mm port on the Evo (**UNVERIFIED**, but not expected).
- Models that do have the 2.5 mm port and work with ArTICL/CBL2: TI-83 Plus, TI-84 Plus, TI-84 Plus SE, TI-84 Plus Silver Edition, TI-84 Plus C SE. ArTICL ships TI-84+CSE variable-type IDs (`VarTypes84PCSE`) in `CBL2.h`. https://github.com/KermMartian/ArTICL/blob/master/CBL2.h

### Casio fx-CG50

- It has a 3-pin serial port plus USB. https://www.casio.com/sg/scientific-calculators/product.FX-CG50/
- The protocol is completely different from TI's: asynchronous UART. Community sources give bit-rate code 5 = 9600 baud with `Send38k`/`Receive38k`. https://classpaddev.github.io/wiki/hardware/serial ; https://community.casiocalc.org/topic/8013-is-fx-cg50-9600-baud-serial-output-possible ; https://cahute.org/topics/protocols/transport.html
- Arduino projects exist for the fx-9750/9860. fx-CG50 compatibility is only "likely". https://forum.arduino.cc/t/hacked-arduino-casio-calculator-data-logger-new-exploit-for-timed-sensor-readings/1411044
- ArTICL and CBL2 do not apply here, so we would have to rewrite the link layer. Not recommended with 12 days left.

### MercadoLibre Argentina prices

- Live MercadoLibre pages returned HTTP 403 to both `curl` and the fetch tool. The API also returned 403 (`api.mercadolibre.com/sites/MLA/search`).
- The figures below come from **search-engine snapshots of listings**, so their dates are unknown. **Re-check on the site before buying.** Some may be stale, especially very cheap used listings.
- FX rate: **dólar MEP (bolsa) venta ARS 1,659.7 per USD**, 2026-12-01 20:57Z. For reference: oficial venta 1,640, blue venta 1,665, tarjeta 2,132. Source: https://dolarapi.com/v1/dolares

| Model (port?) | Listing snapshot | ARS | ≈USD (MEP) | Source |
|---|---|---|---|---|
| TI-84 Plus Silver Edition, new, intl. purchase from USA (port: yes) | "Ti-84 Plus Silver" | 198,329 – 204,399 | 119 – 123 | https://listado.mercadolibre.com.ar/calculadora-ti-84-plus-silver-edition ; https://listado.mercadolibre.com.ar/calculadora-ti-84-plus |
| TI-84 Plus / Silver Edition, used (port: yes) | various | 10,000 – 40,000 (likely stale) | 6 – 24 | https://listado.mercadolibre.com.ar/calculadora-ti-84-plus-silver-edition |
| TI-84 Plus C Silver Edition, used (port: yes, colour) | one listing | 25,000 (likely stale) | 15 | same as above |
| TI-84 Plus CE, local new (port: **no**) | two listings | 149,000 – 226,599 | 90 – 137 | https://listado.mercadolibre.com.ar/ti-84-plus-ce |
| TI-84 Plus CE, catalogue product page (port: **no**) | MLA24474100 | 568,699 (469,999 before national taxes) | 343 (283) | https://www.mercadolibre.com.ar/calculadora-grafica-en-color-texas-instruments-ti-84-plus-ce/p/MLA24474100 |
| Casio fx-CG50, new (port: Casio 3-pin) | range | 189,985 – 489,899 (outliers up to 850,039) | 114 – 295 | https://listado.mercadolibre.com.ar/fx-cg50 |
| Casio fx-CG50, used | one listing | 210,000 | 127 | https://listado.mercadolibre.com.ar/fx-cg50 |

- Availability: international-purchase listings and some local ones show long delivery. One CE listing showed about 19 days, which is **too slow for 13 Dec**. Prefer a local seller with "llega mañana" / pickup in CABA. Delivery time comes from search snapshots (**UNVERIFIED** live).

### Use in IB and Argentine schools

- The IB "Use of calculators in IB DP examinations 2026 – version 1.0" lists as permitted "TI 84 – all models", "TI-83 Plus", and "FX-CG50 / FX-CG50AU / FX-CG20 / Graph 90+E updated to the latest operating system". The copy I read is hosted by a school, not by ibo.org: https://www.lo3.gdynia.pl/wp-content/uploads/2026/05/Use-of-calculators.pdf . TI's IB page: https://education.ti.com/en/resources/test-preparation/acceptance-ib-exams
- Which models Buenos Aires bilingual/IB schools actually use (St Andrew's, Northlands, Belgrano Day, Lincoln, Ward, Washington, and others): **UNVERIFIED**. I found no published book or supply lists. Guides say that schools usually specify the model. https://www.revisiondojo.com/blog/ib-math-exam-calculator-allowed-models-skills
- In 2026 the CE/CE Python/Evo is most likely what current students carry. That cannot be verified for BA, so ask a teacher or student contact.

### Recommendation for the 13 Dec demo

1. **Buy 2 × TI-84 Plus or TI-84 Plus Silver Edition (monochrome, 2.5 mm port), used, from a local CABA seller.** This is the exact platform where ArTICL plus an ESP32 is proven: TI-32 (ChromaLock), TI-84_ESP32 (tntren), and the ESP32-C3 messaging project on Cemetech. Budget roughly ARS 40k–120k each (USD 25–75) used. That range is a guess: the snapshots above are stale at the low end and new imports cost about ARS 200k. New intl. imports (~ARS 200k / USD 120) **will likely not arrive in time**.
2. If you want colour on stage, a used **TI-84 Plus C Silver Edition** also has the port and ArTICL type support. It is a stretch goal; test it before relying on it.
3. **Do not buy a CE, CE Python, Evo, or fx-CG50 for this demo.** The CE path needs USB host on the ESP32-S3 plus a C program on the calculator (see below), and the Casio path means a new protocol stack.
4. Also buy or cannibalise a **genuine 2.5 mm TI link cable**, or a 3-conductor 2.5 mm stereo plug. A cheap 4-pole aux cable did *not* work for one ESP32-C3 builder. https://www.cemetech.net/forum/viewtopic.php?p=316551

---

## (b) Open source we can reuse

**ArTICL** (https://github.com/KermMartian/ArTICL, forum https://www.cemetech.net/forum/viewtopic.php?t=10809):
- Arduino TI link library. `TICL` sends and receives raw packets.
- `CBL2` emulates a CBL2 so TI-BASIC `Send(` / `Get(` work with no calculator-side asm.
  - Register callbacks with `setupCallbacks(header, data, maxlen, onReceived, onRequest)`.
  - Call `eventLoopTick()` in `loop()`.
- `TIVar` converts reals, strings, and longs (`floatToReal8x`, `stringToStrVar8x`, `strVarToString8x`, and others).
- Default wiring: tip = D2 (red), ring = D3 (white), GND = base (copper). The MSP432 at 3.3 V needs 1 kΩ pull-ups from each line to +3.3 V because its internal pull-ups are weak.
- Bit-level code is open-drain emulation: `pinMode(OUTPUT)+LOW` pulls a line, `INPUT_PULLUP` releases it. Timeout is 100 ms per bit phase and 1 s to enter a get. Source: `TICL.h` / `TICL.cpp`.
- The README names only Arduino Duemilanove+ and MSP432. ESP32 use is community-proven (below), not official.
- Has a **CalcCam** example (Game Boy camera to calculator). `GetCalc(Pic1)` returns a 96×64 mono picture on 83+/84+, or 265×165 15-colour on the 84+CSE. `Send(L1)`/`Get(L1)` exchange an 8-element settings list. https://github.com/KermMartian/ArTICL/blob/master/examples/CalcCam/CalcCam.ino

**TI link protocol** (TI-83+/84+ Link Protocol Guide, https://merthsoft.com/linkguide/ti83+/packet.html):
- Packet layout: `[machineID][commandID][len lo][len hi][data…][checksum lo][checksum hi]`. Little-endian. The checksum is the low 16 bits of the sum of the data bytes and appears only when there is data.
- Machine IDs: 23h = PC sending 83+/84+ data, 73h = TI-83+/84+, 83h = TI-83. ArTICL adds CBL IDs, e.g. `CBL82 = 0x12`, `CBL85 = 0x15` (`TICL.h`).
- Commands: VAR 06, CTS 09, DATA 15, ACK 56, ERR 5A, RDY 68, EOT 92, REQ A2, RTS C9.
- Line behaviour: both lines idle high. A line reads high only if both ends release it, so either side can pull it low. Bit 0 = tip, bit 1 = ring. https://wikiti.brandonw.net/index.php?title=83Plus:Ports:00

**`Send(` / `Get(` in TI-BASIC:**
- `Send(` takes a *variable*: "a real number, list, matrix, string, equation, picture, or GDB". It does not take a literal expression. http://tibasicdev.wikidot.com/send
- `Get(` is "meant for use with the CBL… Usually, this data is a list". Listed as working on TI-83/84/+/SE/CSE and on CE with OS 5.1.5+, though on CE only over USB to TI devices. http://tibasicdev.wikidot.com/get
- Lists hold up to 999 elements, limited by RAM. http://tibasicdev.wikidot.com/lists
- Str0–Str9 are limited only by free RAM. http://tibasicdev.wikidot.com/strings

**Proven over CBL2 by TI-32's firmware:**
- Strings and Pics, not just lists. https://github.com/chromalock/TI-32/blob/main/esp32/esp32.ino
- `Send(` of real `C` selects a command. `Send(` of `Str`s passes arguments.
- `Get(Str1)` returns the answer text in **100-character pages**, with a `V` real to request page *n*.
- `Get(E)` / `Get(S)` return error and status reals.
- `Get(Pic1)` returns a 96×63 picture (756 bytes plus a 2-byte size).
- Firmware comment: "lowercase letters make strings weird". TI-32 drops lowercase characters. In TI-OS lowercase letters are 2-byte tokens; ArTICL's `TIVar` has an `isA2ByteTok` helper.

**Electrical (TI-84 Plus link port):**
- KermMartian says the port "uses 5V (TTL) communication" and that 3.3 V "could be made to work… if you used a level shifter".
- benryves says the outputs are "open collector so the high voltage level is dependent on the pull-up resistor inside the calculator".
- One user measured 3.278 V on a line. https://www.cemetech.net/forum/viewtopic.php?t=9281
- The exact pull-up voltage and value are **UNVERIFIED**. Measure them on our unit.
- TI-32's PCB uses **2 × MMBF170 N-MOSFET bidirectional level shifters (3.3 V ↔ 5 V) plus resistors** between the XIAO ESP32-C3 and tip/ring (KiCad schematic values: +3.3V, +5V, MMBF170, R). https://github.com/chromalock/TI-32/blob/main/pcb/cheating-calc.kicad_sch . Hackaday describes it as "a simple MOSFET-based level shifting circuit". https://hackaday.com/2024/09/29/internet-connected-ti-84-to-cut-your-academic-career-short
- Whether ESP32-S3 GPIO is 5 V tolerant is **UNVERIFIED** here; Espressif gives a 3.0–3.6 V supply range (https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html). Treat it as not tolerant and use a BSS138/MMBF170 shifter or a TXS0102 (https://ti.com/lit/gpn/TXS0102).

**ESP32/ESP8266 + ArTICL precedents:**
- TI-32 (ChromaLock, GPL-3.0): XIAO ESP32-C3, tip = D1, ring = D10, Node server proxies ChatGPT. https://github.com/chromalock/TI-32
  - It has `#define CAMERA` code for a XIAO ESP32-S3 (OV2640, JPEG, UXGA, PSRAM).
  - But `snap()`/`solve()` are stubs ("pictures not supported"), so **photo-to-solution was never finished there**. We would be the first.
- TI-84_ESP32 (tntren): Wemos D1 Mini32 wired inside a TI-84 Plus. Uses a modified ArTICL submodule, Str vars for Wi-Fi credentials and file names, and 128-byte chunks for app transfers. https://github.com/tntren/TI-84_ESP32
- WIFI-84 (ajcord): ESP8266 that "acts as a CBL2 device". Calls are token strings in Str vars, and replies come back as strings or reals. https://github.com/ajcord/WIFI-84
- ESP32-C3 + ArTICL messaging; a cheap aux cable failed. https://www.cemetech.net/forum/viewtopic.php?p=316551
- XIAO ESP32-C3 debugging thread: tip = GPIO4, ring = GPIO3; the advice was to check GND and lines held low. https://www.cemetech.net/forum/viewtopic.php?p=313821

**esp32-camera** (https://github.com/espressif/esp32-camera):
- Supports ESP32-S3. OV2640 up to 1600×1200, OV3660, OV5640.
- Supports JPEG, GRAYSCALE, and RGB565, with `frame2jpg` / `frame2bmp` helpers.
- Needs PSRAM except for JPEG at CIF or smaller.
- Example: `examples/camera_example`.

**CE path, for reference only:**
- CE C toolchain `usbdrvce` (host/device, "work in progress") and `srldrvce` (USB CDC serial). https://ce-programming.github.io/toolchain/libraries/usbdrvce.html ; https://www.cemetech.net/news/2018/10/910/_/commandblockguy-releases-ti-84-plus-ce-serial-library
- Ce-AI (DiabeticCamel): ESP32-S3 as USB host, CE C program using SRLDRVCE, bridged to Gemini, as described in search results. The repo returned 404 when I fetched it (**UNVERIFIED**, possibly removed): https://github.com/DiabeticCamel/Ce-AI
- Pico W Wi-Fi module for CE using TinyUSB. https://www.cemetech.net/forum/viewtopic.php?t=19904&start=0
- Spoofing a TI-Innovator Hub (USB serial, CRLF strings, `Send("…")`/`Get(`) was proposed on Cemetech, but I found no working public implementation (**UNVERIFIED**).
- Native C/asm was removed in CE OS 5.5.1/5.6+. It needs the arTIfiCE jailbreak, which v2.0 supports on 5.8.3/5.6.5. https://www.cemetech.net/news/2025/8/1051/_/artifice-v20-released-ti-84-plus-ce-jailbreak-for-583-and-565 ; https://yvantt.github.io/arTIfiCE . That is a poor demo story for an "open study tutor".
- I did not find any shipping SD-card or Wi-Fi *product* for the CE (**UNVERIFIED**).

**Emulators (no legal ROM-free path):**
- jsTIfied (browser) supports 83+/84+/84+SE/84+CSE but needs a ROM dumped from your own calculator via rom8x. Cemetech will not host ROMs because distributing them is illegal. It does not support the CE. https://www.cemetech.net/sc/ ; https://cemetech.net/forum/viewtopic.php?p=174575 ; https://www.cemetech.net/forum/viewtopic.php?p=297925
- CEmu (CE) is desktop Qt and has its own ROM dumper. https://ce-programming.github.io/CEmu/ ; https://www.cemetech.net/forum/viewtopic.php?p=297925
- TI gives CE OS files away free (https://education.ti.com/en/software/details/en/158B7669E4C0493A84D33D9A22FDBD3C/ti-84plusceoperatingsystem), but an OS file is not a ROM.
- So: buy the calculator, dump its ROM, and emulate for development.
- Emulators cannot emulate our ESP32 on the link port. Real-hardware testing is unavoidable.

**Link speed:**
- **No measured ArTICL or 84+ link-port throughput was found (UNVERIFIED).**
- The protocol is self-clocked: each bit is acknowledged, so it runs "at whatever speed both ends are able to handle".
- About 1 KB/s calc-to-calc on TI-82–86. The 84+ "should be faster (precise figures unavailable)". The gray Graph-Link is 9600 bps. https://www.ocf.berkeley.edu/~pad/faq/xfer.html
- Plan for ~1 KB/s and measure on day 1.

---

## (c) Design implications (based on what has been proven)

- **Hardware:** TI-84 Plus (or SE) plus ESP32-S3 camera board (XIAO ESP32S3 Sense, or ESP32-S3 + OV2640 with PSRAM).
  - Tip and ring go through a 2-channel MOSFET level shifter (TI-32 style, MMBF170/BSS138) or a TXS0102 to the 3.3 V GPIO, with a shared GND.
  - Measure line voltage first.
  - Power the ESP32 from USB, not the calculator battery, for the demo.
- **Firmware:** ArTICL `CBL2` with `setupCallbacks` + `eventLoopTick()`, copying TI-32's command dispatch (GPL-3.0; keep it attributed and GPL if we copy code).
- **TI-BASIC protocol, proven in TI-32:**
  - `1→C:Send(C)` starts SNAP+SOLVE. Use a real number for command IDs.
  - Poll `Get(S)` for status and `Get(E)` for error (reals).
  - Then `Get(Str1)` for page n of the answer, after `n→V:Send(V)`.
- **Data type:**
  - Use **Strings for text**: it is native, displays directly with `Disp`/`Output(`, and is proven in TI-32 and WIFI-84.
  - Use **reals for commands and status**.
  - Keep **lists of reals** as a fallback for raw bytes. One byte per element is under 999 elements, though each element costs a 9-byte real on the wire, so it is about 9× slower. ArTICL's CalcCam shows `Send(L1)/Get(L1)`.
- **Text constraints:** uppercase only, or handle 2-byte lowercase tokens in `stringToStrVar8x` (TI-32 just strips lowercase). Map math symbols to ASCII (`^`, `SQRT(`, `->`).
- **Paging:** the monochrome screen is 16×8 characters, so 100-character pages (TI-32's `PAGE_SIZE`) are about one screen. Prompt the LLM for ≤6 short steps of ≤100 characters each.
- **Image path:** capture JPEG (QVGA–SVGA) on the ESP32-S3 and send it over Wi-Fi to the vision LLM. The calculator never handles the photo.
  - Optional: return a 96×63 dithered preview via `Get(Pic1)` (756 bytes, proven in TI-32) so the student sees what was shot.
- **Timeouts:** the LLM call takes seconds and the link times out at 100 ms per bit and 1 s to enter a get. So reply to `Get(` immediately with a status and let the calculator poll. Don't block inside the callback; TI-32 queues long actions.
- **Cable:** real TI 2.5 mm 3-conductor cable or plug. Bring a spare calculator and a spare cable.
- **Honesty:** label it as a study tutor. The IB forbids storing exam questions in calculator memory and requires exam mode (https://studylib.net/doc/28499076/calculators-guidance-for-examinations-booklet-2026). Our device must not be used in exams, so say so on the splash screen.
- **Day-1 test:** measure ArTICL ESP32 throughput (bytes/s for a 100-character string `Get(`) and record it here. Nothing published gives a number.
