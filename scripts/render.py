#!/usr/bin/env python3
"""
Render wallpapers from the originals in ./originals at every target aspect ratio,
burning a course + photographer + license credit into the bottom-right corner.

Usage:
    python3 scripts/render.py              # render every size
    python3 scripts/render.py 16x9         # render one size

Requires: Pillow  (pip install Pillow)
Originals not present? Run scripts/fetch_originals.py first.
"""
import glob, json, os, re, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG = os.path.join(ROOT, "originals")
OUT = os.path.join(ROOT, "wallpapers")
CREDITS = json.load(open(os.path.join(ROOT, "credits.json")))

TARGETS = {
    "16x9":  (3840, 2160),   # most external monitors, Windows, TVs
    "16x10": (3456, 2234),   # MacBook Pro / 16:10 panels
}

# Credit styling, expressed as fractions of image width so it scales with the target
COURSE_SIZE  = 0.0098
CREDIT_SIZE  = 0.0064
MARGIN       = 0.023
COURSE_ALPHA = 235
CREDIT_ALPHA = 158


def load_font(size, weight="Regular"):
    try:
        f = ImageFont.truetype("/System/Library/Fonts/SFNS.ttf", size)
        try:
            f.set_variation_by_name(weight)
        except Exception:
            pass
        return f
    except Exception:
        pass
    for p in ("/System/Library/Fonts/HelveticaNeue.ttc",
              "C:/Windows/Fonts/segoeui.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default()


def draw_credit(im, course, photographer, lic):
    W, H = im.size
    s1 = max(20, round(W * COURSE_SIZE))
    s2 = max(14, round(W * CREDIT_SIZE))
    margin = round(W * MARGIN)
    gap = round(s1 * 0.28)

    f1, f2 = load_font(s1, "Medium"), load_font(s2, "Regular")
    l1 = course
    l2 = f"{photographer} · {lic}" if photographer else lic

    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    b1 = d.textbbox((0, 0), l1, font=f1)
    b2 = d.textbbox((0, 0), l2, font=f2)

    y2 = H - margin - (b2[3] - b2[1]) - b2[1]
    y1 = y2 - gap - (b1[3] - b1[1]) - b1[1]
    x1 = W - margin - (b1[2] - b1[0]) - b1[0]
    x2 = W - margin - (b2[2] - b2[0]) - b2[0]

    # layered shadow keeps the text readable over bright sand and sky
    for dx, dy, a in ((0, 2, 90), (0, 3, 60), (1, 1, 70)):
        d.text((x1 + dx, y1 + dy), l1, font=f1, fill=(0, 0, 0, a))
        d.text((x2 + dx, y2 + dy), l2, font=f2, fill=(0, 0, 0, a))
    d.text((x1, y1), l1, font=f1, fill=(255, 255, 255, COURSE_ALPHA))
    d.text((x2, y2), l2, font=f2, fill=(255, 255, 255, CREDIT_ALPHA))

    return Image.alpha_composite(im.convert("RGBA"), layer).convert("RGB")


def main():
    wanted = sys.argv[1:] or list(TARGETS)
    rows = {r["number"]: r for r in CREDITS}
    if not os.path.isdir(ORIG):
        sys.exit("No ./originals directory. Run scripts/fetch_originals.py first.")

    upscaled = []
    for name in wanted:
        if name not in TARGETS:
            sys.exit(f"Unknown target {name!r}. Choose from: {', '.join(TARGETS)}")
        W, H = TARGETS[name]
        outdir = os.path.join(OUT, name)
        os.makedirs(outdir, exist_ok=True)
        count = 0
        for n in sorted(rows):
            hits = sorted(glob.glob(os.path.join(ORIG, f"{n:02d} -- *")))
            if not hits:
                print(f"  !! missing original for #{n:02d} {rows[n]['course']}")
                continue
            r = rows[n]
            im = Image.open(hits[0]).convert("RGB")
            scale = max(W / im.width, H / im.height)
            if scale > 1.0:
                upscaled.append((name, n, r["course"], round(scale, 3)))
            im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
            l, t = (im.width - W) // 2, (im.height - H) // 2
            im = im.crop((l, t, l + W, t + H))
            im = draw_credit(im, r["course"], r["photographer"], r["license"])
            safe = re.sub(r"[/:]", "-", r["course"])
            im.save(os.path.join(outdir, f"{n:02d} {safe}.jpg"),
                    "JPEG", quality=92, optimize=True, progressive=True)
            count += 1
        print(f"{name:6s} {count:3d} rendered -> wallpapers/{name}/")

    if upscaled:
        print(f"\nUpscaled from source ({len(upscaled)}):")
        for name, n, course, sc in sorted(upscaled, key=lambda x: -x[3]):
            print(f"  {name:6s} #{n:02d} {course[:40]:40s} x{sc}")


if __name__ == "__main__":
    main()
