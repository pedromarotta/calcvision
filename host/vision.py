#!/usr/bin/env python3
"""Send a photo (file or webcam) to a vision LLM; print calculator-ready pages.

  python host/vision.py host/test_images/derivative.png
  python host/vision.py photo.jpg --provider openai --width 26 --lines 10
  python host/vision.py --webcam 0 --mock
  python host/vision.py host/test_images/*.png --json out.json   # batch + latencies
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from calcvision import formatter, vision  # noqa: E402


def run_one(jpeg: bytes, provider: str, hint: str, width: int, lines: int, model=None):
    res = vision.solve(jpeg, provider=provider, hint=hint, model=model)
    pages, y1 = formatter.format_answer(res.text, width, lines)
    return res, pages, y1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("images", nargs="*")
    ap.add_argument("--webcam", type=int)
    ap.add_argument("--provider", default="auto", choices=["auto", "gemini", "anthropic", "openai", "claude-cli", "mock"])
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--llm-model")
    ap.add_argument("--width", type=int, default=formatter.DEFAULT_WIDTH)
    ap.add_argument("--lines", type=int, default=formatter.DEFAULT_LINES)
    ap.add_argument("--json", help="write results (raw + formatted + latency) here")
    a = ap.parse_args(argv)
    provider = "mock" if a.mock else a.provider
    if provider == "auto":
        try:
            provider = vision.available_provider()
        except RuntimeError as e:
            sys.exit(f"{e} Or add --mock for a canned answer.")
    print(f"provider: {provider}", file=sys.stderr)

    try:
        jobs = [(p, Path(p).stem, vision.load_jpeg(p)) for p in a.images]
    except OSError as e:
        sys.exit(f"Cannot open the image: {e}")
    if a.webcam is not None:
        jobs.append(("webcam", "", vision.webcam_jpeg(a.webcam)))
    if not jobs:
        ap.error("give an image path or --webcam")

    out = []
    for name, hint, jpeg in jobs:
        res, pages, y1 = run_one(jpeg, provider, hint, a.width, a.lines, a.llm_model)
        print(f"\n=== {name}  ({res.provider}/{res.model}, {res.seconds:.1f} s, {len(jpeg)//1024} KB)")
        for i, pg in enumerate(pages, 1):
            print(f"--- page {i}/{len(pages)}")
            print("\n".join(pg))
        if y1:
            print(f"--- plot: Y1={y1}")
        out.append({"image": name, "provider": res.provider, "model": res.model,
                     "seconds": round(res.seconds, 2), "jpeg_bytes": len(jpeg),
                     "raw": res.text, "pages": pages, "y1": y1})
    if a.json:
        Path(a.json).write_text(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
