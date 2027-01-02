#!/usr/bin/env python3
"""
Generate the site favicons and Apple touch icon.

The mark is a golf flag: heavy, high-contrast shapes so it still reads at
16x16, where any photographic or finely detailed icon turns to mush.

Writes into docs/:
    favicon.svg          modern browsers, scales perfectly
    favicon.ico          16/32/48, for older browsers and bookmarks
    apple-touch-icon.png 180x180, full-bleed (iOS applies its own rounding)
    icon-192.png         Android home screen / web app manifest
    icon-512.png         Android splash / high-DPI
"""
import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs")

YELLOW = (255, 208, 30)
INK = (23, 24, 26)
DARK = (23, 24, 26)

# Geometry on a 0-100 grid, shared by the SVG and the raster versions.
POLE_X, POLE_Y, POLE_W, POLE_H = 40.0, 18.0, 5.5, 60.0
FLAG = [(45.5, 20.0), (78.0, 31.5), (45.5, 43.0)]
BASE_CX, BASE_CY, BASE_RX, BASE_RY = 42.75, 79.0, 20.0, 6.5

SVG = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
  <rect width="100" height="100" rx="22" fill="rgb{YELLOW}"/>
  <ellipse cx="{BASE_CX}" cy="{BASE_CY}" rx="{BASE_RX}" ry="{BASE_RY}" fill="rgb{DARK}" opacity=".22"/>
  <rect x="{POLE_X}" y="{POLE_Y}" width="{POLE_W}" height="{POLE_H}" rx="2.4" fill="rgb{INK}"/>
  <polygon points="{' '.join(f'{x},{y}' for x, y in FLAG)}" fill="rgb{INK}"/>
</svg>
"""


def rounded_mask(size, radius):
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size - 1, size - 1], radius=radius, fill=255)
    return m


def render(size, rounded=True, supersample=4):
    """Draw the mark at size px, supersampled for clean edges."""
    S = size * supersample
    k = S / 100.0
    im = Image.new("RGBA", (S, S), YELLOW + (255,))
    d = ImageDraw.Draw(im)

    d.ellipse([(BASE_CX - BASE_RX) * k, (BASE_CY - BASE_RY) * k,
               (BASE_CX + BASE_RX) * k, (BASE_CY + BASE_RY) * k],
              fill=DARK + (56,))
    d.rounded_rectangle([POLE_X * k, POLE_Y * k,
                         (POLE_X + POLE_W) * k, (POLE_Y + POLE_H) * k],
                        radius=2.4 * k, fill=INK + (255,))
    d.polygon([(x * k, y * k) for x, y in FLAG], fill=INK + (255,))

    im = im.resize((size, size), Image.LANCZOS)
    if rounded:
        im.putalpha(rounded_mask(size, round(size * 0.22)))
    return im


def main():
    os.makedirs(OUT, exist_ok=True)

    with open(os.path.join(OUT, "favicon.svg"), "w") as f:
        f.write(SVG)
    print("wrote docs/favicon.svg")

    # .ico carries several sizes; keep the rounding so it reads as an app mark
    ico = render(64)
    ico.save(os.path.join(OUT, "favicon.ico"),
             sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
    print("wrote docs/favicon.ico")

    # iOS masks its own corners, so hand it a full-bleed square on opaque yellow
    touch = render(180, rounded=False).convert("RGB")
    touch.save(os.path.join(OUT, "apple-touch-icon.png"), "PNG", optimize=True)
    print("wrote docs/apple-touch-icon.png")

    for s in (192, 512):
        render(s).save(os.path.join(OUT, f"icon-{s}.png"), "PNG", optimize=True)
        print(f"wrote docs/icon-{s}.png")


if __name__ == "__main__":
    main()
