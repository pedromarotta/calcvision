# CalcVision link protocol

Two layers, both simulated byte-for-byte in `host/calcvision/link.py` and exercised by `host/tests/`.

## Layer 1: TI link (DBUS), handled by ArTICL `CBL2`

The ESP32 acts as a CBL2 data-collection device, so the calculator only needs the built-in TI-BASIC `Send(` and `Get(` and no assembly. This layer is what ArTICL implements (`CBL2.cpp`, `TICL.cpp`).

Packet: `[endpoint][command][len lo][len hi] + data + [sum lo][sum hi]`. Data and checksum appear only on VAR, DATA, RTS and REQ. The checksum is `sum(data) & 0xFFFF`, and the receiver checks it. Every packet is ACKed (`0x56`).

| Command | Byte | Used for |
|---|---|---|
| VAR | 0x06 | variable header reply to REQ |
| CTS | 0x09 | clear to send |
| DATA | 0x15 | variable body |
| ACK | 0x56 | acknowledge |
| ERR | 0x5A | checksum error |
| EOT | 0x92 | end of transmission |
| REQ | 0xA2 | calculator `Get(` |
| RTS | 0xC9 | calculator `Send(` |

Exchanges (the calculator always starts):

```
Send(L1)   calc RTS(hdr) -> dev ACK, CTS -> calc ACK, DATA -> dev ACK -> calc EOT -> dev ACK
Get(X)     calc REQ(hdr) -> dev ACK, VAR(hdr) -> calc ACK, CTS -> dev ACK, DATA -> calc ACK
```

Variable bodies:
- **Real list:** `[n lo][n hi] + n reals`. A real is 9 bytes (TI-82/83/84 format): `[sign][0x80+exp][7 bytes BCD = 14 digits]`. Some endpoints use ArTICL's 10-byte TI-85 layout; the firmware decodes both (`realToLL`).
- **String:** `[n lo][n hi] + n token bytes`.

Bits are self-clocked over two open-drain lines (tip, ring). Speed is whatever both ends sustain: about 1 KB/s is documented for older models, and no published 84+/ArTICL figure exists (see research.md). The simulator assumes 1200 B/s plus 4 ms per packet. **Measure on day 1.**

## Layer 2: CalcVision application protocol

Every exchange is driven by the calculator:

```
Send(L1)    command list        calc -> ESP32
Get(L1)     status {T,A,B,N}    ESP32 -> calc
Get(Str1)   only if N>0         ESP32 -> calc (N tokens)
```

Using strings for text and reals for control is the pattern TI-32 and WIFI-84 proved over CBL2.

### Commands (calc -> ESP32, real list)

| List | Name | Meaning |
|---|---|---|
| `{1,W,H}` | SNAP | take a photo and solve; wrap to W chars, H lines per page |
| `{2,P}` | PAGE | the next reply is page P (1-based) |
| `{4,P}` | PLOT | the next reply is the Y1 expression (P ignored) |
| `{9}` | BYE | forget the answer (optional) |

A SNAP that arrives while a job is running is ignored, so double-pressing ENTER is safe.

### Status (ESP32 -> calc, 4-element real list)

| T | Name | A | B | N |
|---|---|---|---|---|
| 10 | BUSY | stage: 1 photo, 2 upload/Wi-Fi, 3 thinking, 4 formatting | seconds since SNAP | 0 |
| 11 | PAGE | page number | total pages | tokens in Str1 (= W x lines on page) |
| 12 | ERROR | 0 | 0 | message length |
| 13 | PLOT | 1 if a graph exists, else 0 | 0 | expression length |
| 14 | IDLE | 0 | 0 | 0 (nothing solved yet) |

### Payload (Str1)

- **PAGE:** the page's lines, each padded with spaces to exactly W tokens and concatenated. The calculator shows line I with `Text(6I,0,sub(Str1,W(I-1)+1,W))`, so no separator token is needed.
- **Text tokens:** single-byte uppercase tokens only by default (`A-Z 0-9 space + - * / ^ = ( ) . , ! ? < > : [ ] { }`); anything else becomes `?`. Lowercase is optional (2-byte `0xBB xx` tokens, `LOWERCASE` flag in the firmware); TI-32 reported trouble with lowercase over CBL, so it is off. The table is verified against TI's tokenizer (via tivars) in `test_charset.py`.
- **PLOT:** real function tokens (`sin(` 0xC2, `sqrt(` 0xBC, `e^(` 0xBF, `pi` 0xAC, negation 0xB0, and so on), so `String>Equ(Str1,Y1)` gives a graphable Y1.

### Integrity and retries

1. **Link layer:** ArTICL and the TI OS checksum and ACK every packet.
2. **Application layer:** the calculator checks `length(Str1)=N`. On a mismatch it repeats the whole exchange (Send, Get, Get) up to 3 times, then shows `LINK ERROR`. The ESP32 keeps the answer, so pressing `0` (last answer) after restarting the program fetches it again with no new LLM call.
3. **Tests:** `test_link_protocol.py` covers corrupted packets (a bad checksum raises), truncated payloads (retried, then given up after 3), a noisy wire with random bit errors (still delivers), BUSY polling while the worker thread runs, error display, and IDLE.

On real hardware, a DBUS-level failure inside `Get(` stops the program with the OS `ERR:LINK`. TI-BASIC cannot catch that, so recovery is: quit, rerun AITUTOR, press `0`.

### Sizes and timing (TI-84 Plus, W=22, H=8)

- Command: 2-3 reals, about 60 bytes on the wire.
- Status: 4 reals, about 60 bytes.
- Page: at most 176 tokens, about 190 bytes.
- One page fetch is about 330 bytes, roughly 0.3 s at 1 KB/s.
- Drawing a page with `Text(` takes an estimated ~0.7 s on a 15 MHz TI-84 Plus (unmeasured).
