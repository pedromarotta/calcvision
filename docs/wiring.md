# Wiring: ESP32-S3 camera board to the TI-84 Plus link port

Target calculators: **TI-84 Plus, TI-84 Plus Silver Edition, TI-83 Plus, TI-84 Plus C SE**. These are the models with the 2.5 mm I/O port. The TI-84 Plus CE has no I/O port, so this wiring cannot work with it (see research.md).

## The plug

A 2.5 mm **3-conductor** (TRS) plug. Use a genuine TI link cable cut in half, or a 2.5 mm stereo plug. A cheap 4-pole aux cable failed for another builder.

| Plug contact | TI name (wire colour in TI cables) | Goes to |
|---|---|---|
| Tip | tip / "red" (bit 0) | `LINK_TIP_PIN` (XIAO D0 = GPIO1) through the shifter |
| Ring | ring / "white" (bit 1) | `LINK_RING_PIN` (XIAO D1 = GPIO2) through the shifter |
| Sleeve | ground ("copper") | ESP32 GND |

Both lines are **open-drain and idle high**. Either side pulls a line low, and the calculator supplies its own pull-ups. ArTICL drives a line with `pinMode(OUTPUT); LOW` and releases it with `INPUT_PULLUP`, which matches this.

## Step 0: measure first

With the calculator on and nothing plugged in except your plug, measure **tip to sleeve** and **ring to sleeve** with a multimeter.
- Reports disagree: KermMartian says the port is "5 V TTL", while one user measured 3.28 V.
- The ESP32-S3 GPIOs are 3.3 V parts. Treat them as **not 5 V tolerant**.

## Option A: lines idle at 3.6 V or below (direct, simplest)

```
TI tip  ----[ 100R ]----+---- GPIO1 (D0)
                        |
                      [4k7] to 3V3
TI ring ----[ 100R ]----+---- GPIO2 (D1)
                        |
                      [4k7] to 3V3
TI sleeve ------------------- GND
```

- The 100 ohm series resistors limit fault current and ESD.
- The ESP32's internal pull-ups (~45k) are weak. ArTICL's MSP432 port used 1 k to 3.3 V pull-ups, so add 1k–4k7 external pull-ups to 3V3 if edges look slow.

## Option B: lines idle near 5 V (level shifter, safe default)

Use a 2-channel bidirectional MOSFET level shifter. The common 4-channel "I2C logic level converter" module with BSS138 and 10 k pull-ups works. A TXS0102 also works. TI-32 used 2 x MMBF170 in the same arrangement.

```
                LV side (3.3 V)          HV side (5 V)
ESP32 3V3  ---- LV                      HV ---- ESP32 5V (USB VBUS)
ESP32 GND  ---- GND                    GND ---- TI sleeve
GPIO1 (D0) ---- LV1                    HV1 ---- TI tip
GPIO2 (D1) ---- LV2                    HV2 ---- TI ring
```

- The BSS138 circuit is open-drain friendly in both directions. Either side pulling low pulls the other side low, which is exactly what the TI protocol needs.
- Only use the 5 V HV rail if Step 0 really showed about 5 V. Otherwise use Option A, so you never push 5 V into a 3.3 V calculator port.

## Power

- For the demo, power the ESP32-S3 from **USB-C** (power bank or laptop). Wi-Fi TX and the camera peak at around 300–500 mA, which is far too much for the calculator's AAA cells.
- The only shared connection is GND through the sleeve.
- Optional: a small 3.7 V LiPo on the XIAO's battery pads (it has a charger) makes it cable-free.

## Board pins

All pins are in `firmware/esp32s3_calcvision/board_pins.h`.
- **XIAO ESP32S3 Sense (default):** camera on the B2B connector (OV2640). Link on D0/D1 (GPIO1/2). User LED on GPIO21.
- **Freenove ESP32-S3-WROOM CAM:** add `-DBOARD_FREENOVE_ESP32S3_CAM`. Camera pins as in the ESP32-S3-EYE. Link on GPIO1/2.

## Mounting for the demo

- Tape or 3D-print a clip that holds the board above the calculator's top edge, with the camera tilted down about 30° toward the desk.
- Or simply hold the board over the page on its short cable.
- SVGA (800x600) JPEG at quality 12 is enough for printed or neat handwritten problems at 15–25 cm.

## Bring-up checklist

1. Flash the firmware and open the serial monitor at 115200. You should see `ready: run AITUTOR`.
2. Send `AITUTOR.8xp` to the calculator with TI Connect (USB, mini-USB on the 84+).
3. Plug in the link cable and run AITUTOR, then press `0`. It should show `NO ANSWER YET`, which proves the link works without Wi-Fi or an LLM.
4. Press ENTER and watch the serial log (`[snap]`, `[llm]`, `[done]` with milliseconds).
5. Measure link throughput: time the jump from page 1 to page 2, and record it in docs/results.md.
