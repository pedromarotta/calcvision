#!/usr/bin/env python3
"""Generate synthetic IB-style problem images into host/test_images/."""
from __future__ import annotations

import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).resolve().parent / "test_images"

PROBLEMS = {
    "quadratic": ["IB Math AA SL - Paper 1", "", "Q3. Solve for x:", "",
                  "    x^2 - 5x + 6 = 0", "", "Show your working."],
    "derivative": ["IB Math AA HL", "", "Q5. Differentiate with", "respect to x:", "",
                   "    f(x) = 3x^2 sin(x)"],
    "integral": ["IB Math AA SL", "", "Q7. Evaluate", "",
                 "     3", "    /", "    | (2x + 1) dx", "    /", "     0"],
    "kinematics": ["IB Physics SL - Mechanics", "", "Q2. A ball is dropped from rest.",
                   "Ignoring air resistance and taking", "g = 9.8 m/s^2, find the distance",
                   "it falls in 3.0 s."],
}


def font(size: int):
    for name in ("/System/Library/Fonts/Supplemental/Arial.ttf",
                 "/System/Library/Fonts/Helvetica.ttc",
                 "/Library/Fonts/Arial.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if Path(name).exists():
            return ImageFont.truetype(name, size)
    return ImageFont.load_default()


def render(lines: list[str], size=(800, 600)) -> Image.Image:
    img = Image.new("RGB", size, "white")
    d = ImageDraw.Draw(img)
    f = font(34)
    y = 40
    for ln in lines:
        d.text((40, y), ln, fill="black", font=f)
        y += 46
    return img


def photo_like(img: Image.Image, seed: int = 7) -> Image.Image:
    """Paper-ish tint, rotation, perspective-ish blur and sensor noise."""
    rng = random.Random(seed)
    tinted = Image.blend(img, Image.new("RGB", img.size, (236, 228, 205)), 0.25)
    rot = tinted.rotate(-8, expand=True, fillcolor=(90, 85, 80))
    rot = rot.filter(ImageFilter.GaussianBlur(1.2))
    px = rot.load()
    w, h = rot.size
    for _ in range(w * h // 6):
        x, y = rng.randrange(w), rng.randrange(h)
        r, g, b = px[x, y]
        n = rng.randint(-40, 40)
        px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)), max(0, min(255, b + n)))
    # uneven lighting: darken one side
    shade = Image.linear_gradient("L").rotate(90).resize(rot.size)
    dark = Image.new("RGB", rot.size, (30, 30, 30))
    return Image.composite(rot, dark, shade.point(lambda v: 140 + v * 115 // 255))


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for name, lines in PROBLEMS.items():
        render(lines).save(OUT / f"{name}.png")
    photo_like(render(PROBLEMS["quadratic"][2:] + ["", "(phone photo)"])).convert("RGB").save(
        OUT / "quadratic_photo.jpg", quality=80)
    print("wrote", sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
