#!/usr/bin/env python3
"""Virtual calculator + virtual ESP32 over the simulated TI link.

  python host/simulator.py --image host/test_images/quadratic.png --mock
  python host/simulator.py --image photo.jpg --provider gemini --llm-model gemini-3.5-flash
  python host/simulator.py --webcam 0 --model ti84plus
  python host/simulator.py --image x.png --mock --keys ENTER,RIGHT,GRAPH,CLEAR

Interactive keys: Enter=ENTER/next page, b=back, g=GRAPH, 0=last answer, q=CLEAR.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from calcvision import sim, vision  # noqa: E402
from calcvision.link import Wire  # noqa: E402

KEYMAP = {"": "ENTER", "b": "LEFT", "g": "GRAPH", "0": "0", "q": "CLEAR", "n": "RIGHT"}


def interactive_keys():
    while True:
        try:
            k = input("key [Enter=snap/next, b=back, g=graph, q=quit] > ").strip().lower()
        except EOFError:
            yield "CLEAR"
            return
        yield KEYMAP.get(k, "ENTER")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--image")
    src.add_argument("--webcam", type=int)
    ap.add_argument("--provider", default="auto", choices=["auto", "gemini", "anthropic", "openai", "claude-cli", "mock"])
    ap.add_argument("--mock", action="store_true", help="same as --provider mock")
    ap.add_argument("--model", default="ti84plus", choices=list(sim.MODELS))
    ap.add_argument("--llm-model", default=None, help="override the provider's model id")
    ap.add_argument("--baud", type=float, default=1200.0, help="effective link bytes/s")
    ap.add_argument("--bit-errors", type=float, default=0.0, help="per-bit error rate on the wire")
    ap.add_argument("--keys", help="comma-separated scripted keys, e.g. ENTER,RIGHT,GRAPH,CLEAR")
    a = ap.parse_args(argv)
    provider = "mock" if a.mock else a.provider
    if provider == "auto":
        try:
            provider = vision.available_provider()
        except RuntimeError as e:
            sys.exit(f"{e} Or add --mock for a canned answer.")

    if a.image:
        hint = Path(a.image).stem
        try:
            jpeg = vision.load_jpeg(a.image)
        except OSError as e:
            sys.exit(f"Cannot open the image: {e}")
        get_jpeg = lambda: jpeg  # noqa: E731
    else:
        hint = ""
        get_jpeg = lambda: vision.webcam_jpeg(a.webcam)  # noqa: E731

    def solver(jpeg):
        return vision.solve(jpeg, provider=provider, hint=hint, model=a.llm_model)

    wire = Wire(bytes_per_s=a.baud, bit_error_rate=a.bit_errors)
    esp, calc, wire = sim.build(get_jpeg, solver, wire=wire, model=a.model)
    keys = iter(a.keys.split(",")) if a.keys else interactive_keys()
    calc.run(keys)

    if esp.result:
        t = esp.timings
        link_s = calc.link_s["answer"]
        render_s = calc.chars_rendered * sim.RENDER_S_PER_CHAR[a.model]
        print("\n--- timings ---")
        print(f"provider        {esp.result.provider} ({esp.result.model})")
        print(f"capture         {t.get('capture', 0):6.2f} s  (camera grab, modeled on laptop)")
        print(f"upload+LLM      {t.get('upload+llm', 0):6.2f} s  (measured; JPEG {esp.result.image_bytes//1024} KB)")
        print(f"format          {t.get('format', 0)*1000:6.1f} ms")
        print(f"link transfer   {link_s:6.2f} s  (simulated @ {a.baud:.0f} B/s: answer pages + plot, "
              f"{calc.stats['retries']} retries)")
        print(f"busy polling    {calc.link_s['poll']:6.2f} s  ({calc.stats['polls']} polls, overlaps the LLM wait)")
        print(f"render          {render_s:6.2f} s  (estimate, {calc.chars_rendered} chars on {a.model})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
