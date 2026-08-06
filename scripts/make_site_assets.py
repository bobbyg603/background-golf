#!/usr/bin/env python3
"""Generate web-sized images for the GitHub Pages site in docs/img/."""
import glob, json, os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "wallpapers", "16x9")
OUT = os.path.join(ROOT, "docs", "img")
ROWS = {r["number"]: r for r in json.load(open(os.path.join(ROOT, "credits.json")))}

# Strongest images, chosen for the hero rotation
HERO = [20, 13, 25, 33, 38, 6, 8, 46]
HERO_W = 1600
CARD_W = 640
CARD = [1, 6, 8, 11, 20, 25, 32, 37, 38, 39, 44, 46]


def save(n, width, prefix, quality=78):
    hits = sorted(glob.glob(os.path.join(SRC, f"{n:02d} *.jpg")))
    if not hits:
        print(f"  !! missing #{n:02d}")
        return None
    im = Image.open(hits[0]).convert("RGB")
    h = round(im.height * width / im.width)
    im = im.resize((width, h), Image.LANCZOS)
    name = f"{prefix}-{n:02d}.jpg"
    im.save(os.path.join(OUT, name), "JPEG", quality=quality,
            optimize=True, progressive=True)
    return name


def main():
    if not os.path.isdir(SRC):
        raise SystemExit("Run scripts/render.py first.")
    os.makedirs(OUT, exist_ok=True)

    manifest = {"hero": [], "cards": []}
    for n in HERO:
        name = save(n, HERO_W, "hero")
        if name:
            manifest["hero"].append({
                "src": f"img/{name}", "course": ROWS[n]["course"],
                "location": ROWS[n]["location"],
                "credit": f'{ROWS[n]["photographer"]} · {ROWS[n]["license"]}',
            })
    for n in CARD:
        name = save(n, CARD_W, "card")
        if name:
            manifest["cards"].append({
                "src": f"img/{name}", "course": ROWS[n]["course"],
                "location": ROWS[n]["location"],
            })

    # social preview card
    hits = sorted(glob.glob(os.path.join(SRC, "20 *.jpg")))
    if hits:
        im = Image.open(hits[0]).convert("RGB").resize((1200, 630), Image.LANCZOS)
        im.save(os.path.join(OUT, "og.jpg"), "JPEG", quality=82, optimize=True)

    with open(os.path.join(ROOT, "docs", "gallery.json"), "w") as f:
        json.dump(manifest, f, indent=2)

    total = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT))
    print(f"hero {len(manifest['hero'])}, cards {len(manifest['cards'])}, "
          f"total {total / 1e6:.1f} MB -> docs/img/")


if __name__ == "__main__":
    main()
