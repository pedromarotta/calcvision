# CalcVision

We wanted a TI-84 Plus to explain math instead of only computing it. So we opened one up, put a Wi-Fi board next to the batteries, and started teaching it to talk to an AI.

Built for ShipBA, a hackathon in Buenos Aires, in December 2026.

<p>
  <img src="docs/photos/calculator.jpg" width="38%" alt="TI-84 Plus showing sin(X)=X/100 in front of a pixel art ShipBA poster">
  <img src="docs/photos/bench.jpg" width="42.5%" alt="The calculator opened on a table, with an ESP board sitting in the battery side of the case">
</p>

<img src="host/test_images/quadratic_photo.jpg" width="45%" alt="Test image of the problem: solve x^2 - 5x + 6 = 0">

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

A generated test image goes in, and this comes out: page 1 of 2 of a real Gemini answer, on the simulator's screen, not on the calculator itself.

## What works today

| Piece | Status |
|---|---|
| Photo of a problem to worked steps, sized for the calculator screen | Works on a laptop. All 5 test images right, twice in a row, in about 2.4 s each |
| Type a question on the calculator, answer it from a Mac over USB, read it on the calculator | Works on a real TI-84 Plus, with a canned answer |
| Same thing with a real model answering | Works on the Mac side (`bridge.py once --live`). Not tried on the calculator yet |
| ESP32-C3 board asking a Mac over Wi-Fi | Works, with a canned answer |
| Board wired inside the calculator, no Mac | Not yet. The firmware compiles, the wiring isn't done |

![Showing the calculator on the projector at ShipBA](docs/photos/demo.jpg)

This is the demo at ShipBA.

## Try it without a calculator

Needs Python 3.10 or newer.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt

# a virtual calculator on a simulated link cable. The answer is canned, so no key needed
# Enter takes the photo, g draws the graph, q quits
.venv/bin/python host/simulator.py --image host/test_images/derivative.png --mock

# a real answer, the way the calculator would show it. Needs a key or the claude command
.venv/bin/python validation/usb/bridge.py ask "2*X+6=10"

# your own photo, JPEG or PNG. Also needs a key or the claude command
.venv/bin/python host/simulator.py --image your_photo.jpg

# run the tests
.venv/bin/python -m pytest
```

The `ask` command prints something like this:

```
Q: 2*X+6=10
1. LINEAR EQ:
2*X+6=10
2. SUBTRACT 6
BOTH SIDES
3. 2*X=4
...
ANS: X=2
```

Real answers need `GEMINI_API_KEY`, `ANTHROPIC_API_KEY` or `OPENAI_API_KEY`, from the environment or the macOS Keychain. Without a key it falls back to the `claude` command if you have it installed. With neither, it stops and tells you.

To use a real calculator over USB, see [validation/usb](validation/usb/README.md).

## How it fits together

```
TI-84 Plus  --link cable-->  ESP32 board  --Wi-Fi-->  vision model
            --USB--------->  Mac          ---------->
```

The calculator runs plain TI-BASIC, with no jailbreak. The board pretends to be a CBL2, the lab sensor TI sold in the 2000s, so the calculator's own `Send(` and `Get(` commands just work.

Things we learned on the way:

- The screen is 16 characters by 8 lines. Most of the work is making an answer fit, not getting one. AITUTOR uses the small graph font, which fits about 22, so the simulator screen is wider.
- The formatter exists twice, in Python and C++, and the tests check that both give the same bytes.
- `Pause` and `Pause ` (with a space) are different to the tokenizer. The wrong one compiles fine and crashes on the calculator.
- One ESP32-C3 wouldn't join Wi-Fi until we *lowered* its transmit power to 8.5 dBm. We still don't know why.
- The newer TI-84 CE would be harder. It has no 2.5 mm link port.

## Where things are

| Path | What's there |
|---|---|
| `host/` | Python: photo to answer, the formatter, the simulator, tests |
| `firmware/` | Arduino sketches for the ESP32-S3, ESP32-CAM and ESP32-C3 |
| `calculator/` | AITUTOR, the TI-BASIC program for the camera board, which is not wired in yet |
| `validation/usb/` | The USB bridge, plus AIASK and AIREAD, the programs used on the real calculator |
| `validation/plan_a`, `validation/plan_b` | Offline checks for the ESP32-CAM and ESP32-C3 boards. `plan_b` also holds the mock server |
| `shared/` | The prompt and the certificates |
| `docs/` | [Protocol](docs/protocol.md), [wiring](docs/wiring.md), [research](docs/research.md), [measurements](docs/results.md) |

## Next

- [ ] Run the live version on the calculator
- [ ] Measure the link port voltage and add a level shifter
- [ ] Solder the board in and close the case

It's a study tool. The first screen says NOT FOR EXAMS, and we mean it.

## Credits

[ArTICL](https://github.com/KermMartian/ArTICL) by Christopher Mitchell, [TI-32](https://github.com/chromalock/TI-32) by ChromaLock, [tilibs](https://github.com/debrouxl/tilibs), [tivars_lib_py](https://github.com/TI-Toolkit/tivars_lib_py) and [esp32-camera](https://github.com/espressif/esp32-camera). The ESP32-C3 sketch and `validation/plan_b` adapt TI-32 and are GPL-3.0, as is the USB bridge.
