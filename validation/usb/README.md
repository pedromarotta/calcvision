# TI-84 Plus over USB

Type a question on the calculator, answer it from a Mac, read it back on the calculator. Tested on a TI-84 Plus with OS 2.55.

## Set up once

```bash
brew install cmake ninja libarchive glib libusb pkgconf
validation/usb/build.sh
.venv/bin/python validation/usb/bridge.py install   # sends AIASK and AIREAD to the calculator
```

## Each question

1. On the calculator, run `AIASK`, type the question and press ENTER. Wait until it says `Done`.
2. On the Mac, run `.venv/bin/python validation/usb/bridge.py once --live`.
3. On the calculator, run `AIREAD`. ENTER moves to the next screen.

`AIASK` shows whatever answer is already in `Str8` when it finishes, so use `AIREAD` to see the new one.

Without `--live`, the answer comes from the mock server in `validation/plan_b/server.mjs`.

## Good to know

- The calculator has to be on its home screen during a transfer.
- Allowed characters are A-Z, 0-9 and `( ) + - * / ^ = < > . , :`.
- `Str7` holds the question and `Str8` the answer. The bridge overwrites `Str8`.
- `bridge.py demo` loads a fixed answer instead of asking a model. That's what the ShipBA demo used.
- `bridge.py selftest` checks the text encoding without a calculator.
