#!/usr/bin/env python3
"""
Generate web-sized images for the GitHub Pages site in docs/img/.

Produces:
    hero-NN.jpg    full-bleed hero rotation (1600px wide)
    card-NN.jpg    landscape gallery cards (640px wide)
    phone-NN.jpg   portrait cards showing the actual phone crop (360px wide)
    social.jpg     1280x640 branded card for og:image and GitHub's social preview

social.jpg is also copied to preview/social-preview.jpg, which is the file to
drag into Settings -> General -> Social preview (GitHub exposes no API for it).
"""
import glob, json, os, shutil
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "wallpapers", "16x9")
SRC_IOS = os.path.join(ROOT, "wallpapers", "ios")
OUT = os.path.join(ROOT, "docs", "img")
ROWS = {r["number"]: r for r in json.load(open(os.path.join(ROOT, "credits.json")))}

HERO = [20, 13, 25, 33, 38, 6, 8, 46]
CARD = [1, 6, 8, 11, 20, 25, 32, 37, 38, 39, 44, 46]
# Portrait variants: every gallery card (the phone-platform gallery swaps to
# these) plus the two extra courses shown in the desktop phone mockups.
PHONE = sorted(set(CARD) | {13, 20, 25, 33, 38})
HERO_W, CARD_W, PHONE_W = 1600, 640, 360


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
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default()


def save(src_dir, n, width, prefix, quality=78):
    hits = sorted(glob.glob(os.path.join(src_dir, f"{n:02d} *.jpg")))
    if not hits:
        print(f"  !! missing #{n:02d} in {os.path.basename(src_dir)}")
        return None
    im = Image.open(hits[0]).convert("RGB")
    h = round(im.height * width / im.width)
    im = im.resize((width, h), Image.LANCZOS)
    name = f"{prefix}-{n:02d}.jpg"
    im.save(os.path.join(OUT, name), "JPEG", quality=quality, optimize=True, progressive=True)
    return name


def social_card():
    """1280x640 branded card: photo, darkened, with the wordmark over it."""
    W, H = 1280, 640
    hits = sorted(glob.glob(os.path.join(SRC, "13 *.jpg"))) or \
           sorted(glob.glob(os.path.join(SRC, "20 *.jpg")))
    im = Image.open(hits[0]).convert("RGB")
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    l, t = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((l, t, l + W, t + H))
    im = ImageEnhance.Brightness(im).enhance(0.62)

    scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    for y in range(H):                       # gentle darkening toward the bottom
        sd.line([(0, y), (W, y)], fill=(12, 17, 14, int(150 * (y / H) ** 1.6)))
    im = Image.alpha_composite(im.convert("RGBA"), scrim).convert("RGB")

    d = ImageDraw.Draw(im)
    f_mark = load_font(84, "Bold")
    f_sub = load_font(31, "Regular")
    f_plat = load_font(24, "Regular")

    x, y = 78, 236
    # "background" white, ".golf" in the accent green
    d.text((x + 2, y + 3), "background", font=f_mark, fill=(0, 0, 0, 150))
    d.text((x, y), "background", font=f_mark, fill=(255, 255, 255))
    wmark = d.textbbox((0, 0), "background", font=f_mark)[2]
    d.text((x + wmark + 2, y + 3), ".golf", font=f_mark, fill=(0, 0, 0, 150))
    d.text((x + wmark, y), ".golf", font=f_mark, fill=(108, 198, 151))

    d.text((x + 1, y + 124), "60 free 4K golf course wallpapers",
           font=f_sub, fill=(0, 0, 0, 140))
    d.text((x, y + 123), "60 free 4K golf course wallpapers",
           font=f_sub, fill=(233, 242, 236))
    d.text((x, y + 176), "macOS  ·  Windows  ·  iPhone  ·  Android",
           font=f_plat, fill=(168, 190, 176))

    im.save(os.path.join(OUT, "social.jpg"), "JPEG", quality=88, optimize=True)
    shutil.copy(os.path.join(OUT, "social.jpg"),
                os.path.join(ROOT, "preview", "social-preview.jpg"))
    print("wrote docs/img/social.jpg (+ preview/social-preview.jpg)")


def main():
    if not os.path.isdir(SRC):
        raise SystemExit("Run scripts/render.py first.")
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(os.path.join(ROOT, "preview"), exist_ok=True)

    manifest = {"hero": [], "cards": [], "phone": []}
    for n in HERO:
        name = save(SRC, n, HERO_W, "hero")
        if name:
            manifest["hero"].append({
                "src": f"img/{name}", "course": ROWS[n]["course"],
                "location": ROWS[n]["location"],
            })
    for n in CARD:
        name = save(SRC, n, CARD_W, "card")
        if name:
            manifest["cards"].append({
                "src": f"img/{name}", "course": ROWS[n]["course"],
                "location": ROWS[n]["location"],
            })
    if os.path.isdir(SRC_IOS):
        for n in PHONE:
            name = save(SRC_IOS, n, PHONE_W, "phone", quality=80)
            if name:
                manifest["phone"].append({
                    "src": f"img/{name}", "course": ROWS[n]["course"],
                    "location": ROWS[n]["location"],
                })
    else:
        print("  !! wallpapers/ios missing — run scripts/render.py ios")

    social_card()

    with open(os.path.join(ROOT, "docs", "gallery.json"), "w") as f:
        json.dump(manifest, f, indent=2)

    total = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT))
    print(f"hero {len(manifest['hero'])}, cards {len(manifest['cards'])}, "
          f"phone {len(manifest['phone'])}, total {total / 1e6:.1f} MB -> docs/img/")


if __name__ == "__main__":
    main()
