#!/usr/bin/env python3
"""
Render wallpapers from the originals in ./originals at every target size,
burning a course + photographer + license credit into the bottom-right corner.

Usage:
    python3 scripts/render.py              # render every size
    python3 scripts/render.py 16x9 ios     # render specific sizes

Requires: Pillow  (pip install Pillow)
Originals not present? Run scripts/fetch_originals.py first.

Note on the phone sizes: every source photograph is landscape, so the portrait
targets are a hard crop at full height. Compared against blur-fill and
partial-crop alternatives, the full-bleed crop was clearly the best looking —
the others left the photo marooned in a large blurred field. The trade-off is
that a phone shows only about a third of a wide frame, so sweeping panoramas
lose their edges. Credits are composited after cropping, so they are never lost.

"phone_focus" in credits.json chooses which part a phone shows, so the golf
stays in the picture. It is where the middle of the crop sits across the photo:
0 is the left edge, 1 the right edge, and 0.5 (the default) the middle. The
desktop sizes ignore it and always crop from the middle.
"""
import glob, json, math, os, re, sys, unicodedata
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG = os.path.join(ROOT, "originals")
OUT = os.path.join(ROOT, "wallpapers")
CREDITS = json.load(open(os.path.join(ROOT, "credits.json")))

TARGETS = {
    "16x9":    {"size": (3840, 2160), "style": "landscape"},  # monitors, Windows, TVs
    "16x10":   {"size": (3456, 2234), "style": "landscape"},  # MacBook / 16:10 panels
    "ios":     {"size": (1290, 2796), "style": "portrait"},   # iPhone Pro / Pro Max
    "android": {"size": (1440, 3120), "style": "portrait"},   # Pixel / Galaxy flagships
}

# Credit styling as fractions of image width, so it scales with the target.
# Phones need proportionally larger text and a deeper bottom margin to clear
# the home indicator / gesture bar.
STYLES = {
    "landscape": {"course": 0.0098, "credit": 0.0064, "margin": 0.023, "bottom": 0.023},
    "portrait":  {"course": 0.0300, "credit": 0.0200, "margin": 0.060, "bottom": 0.090},
}

# Letters and punctuation that don't come apart into an ASCII character and an accent.
ASCII_SPELLINGS = str.maketrans({
    "Æ": "AE", "æ": "ae", "Œ": "OE", "œ": "oe", "Ø": "O", "ø": "o", "Ł": "L", "ł": "l",
    "Đ": "D", "đ": "d", "Ð": "D", "ð": "d", "Þ": "Th", "þ": "th", "ß": "ss", "ı": "i",
    "‘": "'", "’": "'", "–": "-", "—": "-",
})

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


def draw_credit(im, course, photographer, lic, style="landscape"):
    st = STYLES[style]
    W, H = im.size
    s1 = max(20, round(W * st["course"]))
    s2 = max(14, round(W * st["credit"]))
    margin = round(W * st["margin"])
    bottom = round(W * st["bottom"])
    gap = round(s1 * 0.28)

    f1, f2 = load_font(s1, "Medium"), load_font(s2, "Regular")
    l1 = course
    l2 = f"{photographer} · {lic}" if photographer else lic

    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    b1 = d.textbbox((0, 0), l1, font=f1)
    b2 = d.textbbox((0, 0), l2, font=f2)

    y2 = H - bottom - (b2[3] - b2[1]) - b2[1]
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


def crop_left(image_width, width, focus=0.5):
    """Left edge of a crop centered on `focus`, moved if needed to stay on the photo."""
    left = math.floor(image_width * focus - width / 2)
    return min(max(left, 0), image_width - width)


def wallpaper_name(row):
    """
    File name of a rendered wallpaper: "15 Golf d'Etretat.jpg".

    Plain ASCII, because the release ZIPs don't mark names as UTF-8 and Windows may
    garble accents. Only the file name changes; the course keeps its accents elsewhere.
    """
    course = re.sub(r"[/:]", "-", row["course"]).translate(ASCII_SPELLINGS)
    plain = "".join(c for c in unicodedata.normalize("NFD", course) if not unicodedata.combining(c))
    if not plain.isascii():
        raise ValueError(f"No ASCII file name for {row['course']!r}. Add its letters to ASCII_SPELLINGS.")
    return f"{row['number']:02d} {plain}.jpg"


def remove_older_names(outdir, number, name):
    """Delete this photo's renders under other names, so a pack never holds it twice."""
    for path in glob.glob(os.path.join(outdir, f"{number:02d} *.jpg")):
        if os.path.basename(path) != name:
            os.remove(path)


def main():
    wanted = sys.argv[1:] or list(TARGETS)
    rows = {r["number"]: r for r in CREDITS}
    if not os.path.isdir(ORIG):
        sys.exit("No ./originals directory. Run scripts/fetch_originals.py first.")

    upscaled = []
    for name in wanted:
        if name not in TARGETS:
            sys.exit(f"Unknown target {name!r}. Choose from: {', '.join(TARGETS)}")
        spec = TARGETS[name]
        W, H = spec["size"]
        style = spec["style"]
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
            focus = r.get("phone_focus", 0.5) if style == "portrait" else 0.5
            l, t = crop_left(im.width, W, focus), (im.height - H) // 2
            im = im.crop((l, t, l + W, t + H))
            im = draw_credit(im, r["course"], r["photographer"], r["license"], style)
            filename = wallpaper_name(r)
            im.save(os.path.join(outdir, filename),
                    "JPEG", quality=92, optimize=True, progressive=True)
            remove_older_names(outdir, n, filename)
            count += 1
        print(f"{name:8s} {count:3d} rendered at {W}×{H} -> wallpapers/{name}/")

    if upscaled:
        print(f"\nUpscaled from source ({len(upscaled)}):")
        for name, n, course, sc in sorted(upscaled, key=lambda x: -x[3]):
            print(f"  {name:8s} #{n:02d} {course[:40]:40s} x{sc}")


if __name__ == "__main__":
    main()
