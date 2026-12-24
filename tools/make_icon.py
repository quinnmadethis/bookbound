"""Turn icon artwork into Bookbound's Dock icon.

    python tools/make_icon.py                  # uses icon.png in the repo root
    python tools/make_icon.py my-art.png       # or any other square-ish image

Writes bookbound/icon.png, which ships with the package. Rerun this whenever
the artwork changes, then commit both files.

Why this step exists: a Mac shows a running app's icon exactly as given, with
no automatic rounding. Real Mac icons sit on a rounded square ("squircle") with
a margin around it and a soft shadow underneath, following Apple's icon grid:
on a 1024px canvas, the shape is 824px wide with 100px of space on each side.
This script puts the artwork on that shape so Bookbound matches its neighbors.

Needs Pillow:  pip install pillow   (only for running this script; Bookbound
itself doesn't need it)
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
CANVAS = 1024
BODY = 824                  # Apple's macOS icon grid: 824px shape on a 1024px canvas
INSET = (CANVAS - BODY) // 2
ART_FILL = 0.74             # how much of the shape the artwork may fill (leave breathing room)
SUPERSAMPLE = 4             # draw the shape 4x bigger, then shrink: smooth edges


def squircle_mask(size: int, n: float = 5.0) -> Image.Image:
    """Apple's rounded square is a 'superellipse' (|x|^n + |y|^n = 1), not a
    plain rounded rectangle: its corners curve in more gradually."""
    big = size * SUPERSAMPLE
    r = big / 2
    points = []
    steps = 720
    for i in range(steps):
        t = 2 * math.pi * i / steps
        c, s = math.cos(t), math.sin(t)
        x = r + r * (abs(c) ** (2 / n)) * (1 if c >= 0 else -1)
        y = r + r * (abs(s) ** (2 / n)) * (1 if s >= 0 else -1)
        points.append((x, y))
    mask = Image.new("L", (big, big), 0)
    ImageDraw.Draw(mask).polygon(points, fill=255)
    return mask.resize((size, size), Image.LANCZOS)


def artwork_box(img: Image.Image, background: tuple[int, int, int]) -> tuple[int, int, int, int]:
    """The rectangle that actually has drawing in it (ignores the empty background)."""
    rgb = img.convert("RGB")
    diff = ImageChops.difference(rgb, Image.new("RGB", rgb.size, background)).convert("L")
    diff = diff.point(lambda v: 255 if v > 24 else 0)
    return diff.getbbox() or (0, 0, *img.size)


def make(source: Path, out: Path) -> None:
    art = Image.open(source).convert("RGBA")
    background = art.convert("RGB").getpixel((0, 0))       # the artwork's own background color

    # Crop to the drawing, then scale it to fit inside the shape with some room
    art = art.crop(artwork_box(art, background))
    limit = int(BODY * ART_FILL)
    scale = min(limit / art.width, limit / art.height)
    art = art.resize((max(1, round(art.width * scale)), max(1, round(art.height * scale))), Image.LANCZOS)

    # The shape, filled with the artwork's background color
    body = Image.new("RGBA", (BODY, BODY), background + (255,))
    body.alpha_composite(art, ((BODY - art.width) // 2, (BODY - art.height) // 2))
    body.putalpha(squircle_mask(BODY))

    # A soft shadow under the shape, like every other Mac icon
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    shadow_shape = Image.new("RGBA", (BODY, BODY), (0, 0, 0, 90))
    shadow_shape.putalpha(squircle_mask(BODY).point(lambda v: v * 90 // 255))
    shadow.alpha_composite(shadow_shape, (INSET, INSET + 12))
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(18)))
    canvas.alpha_composite(body, (INSET, INSET))

    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)
    print(f"Wrote {out.relative_to(ROOT)} from {source.name}")


if __name__ == "__main__":
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "icon.png"
    make(src, ROOT / "bookbound" / "icon.png")
