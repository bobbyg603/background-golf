#!/usr/bin/env python3
"""
Generate web-sized images for the GitHub Pages site in docs/img/, and the
slideshow in docs/index.html.

    python3 scripts/make_site_assets.py        # everything
    python3 scripts/make_site_assets.py 23     # only photo 23's images

Either way the markup between the "slides" and "crop" comments in
docs/index.html is rewritten from credits.json, so a replaced photo gets the
right course, place, photographer, license and phone crop.

Produces:
    large-NN.webp       every photo (1600px wide)
    phone-NN.webp       every photo as the phone pack crops it (600px)
    thumb-NN.webp       every photo, for the strip (320px)
    crop-desktop.webp   the example in the "Phone crops" section
    crop-phone.webp     the same photo as the phone pack crops it
    social.jpg          1280x640 card for og:image and GitHub's social preview

social.jpg is also copied to preview/social-preview.jpg, which is the file to
drag into Settings -> General -> Social preview (GitHub exposes no API for it).
"""
import glob, html, json, os, shutil, sys
from PIL import Image, ImageDraw, ImageFont
from render import TARGETS, crop_left

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "wallpapers", "16x9")
SRC_IOS = os.path.join(ROOT, "wallpapers", "ios")
OUT = os.path.join(ROOT, "docs", "img")
PAGE = os.path.join(ROOT, "docs", "index.html")
FONT = os.path.join(ROOT, "docs", "fonts", "hanken-grotesk.woff2")
ROWS = {r["number"]: r for r in json.load(open(os.path.join(ROOT, "credits.json")))}

# The order of the slideshow. The first photo is also the one on the social card.
# Photos of the same course are kept apart.
SLIDES = [
    46, 15, 30, 51, 13, 23, 12, 39, 28, 1, 17, 45, 20, 27, 34, 25, 43, 32, 31, 6,
    37, 52, 16, 21, 44, 18, 54, 59, 42, 8, 50, 55, 4, 36, 14, 60, 48, 24, 7, 33,
    40, 53, 57, 9, 26, 41, 2, 22, 11, 38, 56, 19, 49, 5, 35, 29, 10, 58, 47, 3,
]
# Which part of a photo to keep when the window is too short for all of it:
# 0 = the top, 100 = the bottom. The rest use 50.
KEEP = {2: 80, 4: 100, 5: 100, 6: 70, 7: 90, 21: 90, 23: 60, 34: 70, 35: 90, 37: 100, 45: 0,
        46: 35, 49: 80, 50: 80, 51: 85, 57: 100, 59: 0}

# The example in the "Phone crops" section, and how to describe what a phone shows.
CROP_EXAMPLE = 15
CROP_SHOWS = "the clifftop course, the cliff and the beach below"
LARGE_W, PHONE_W, THUMB_W = 1600, 600, 320


def load_font(size, weight):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_axes([weight])
    return f


def source(src_dir, n):
    hits = sorted(glob.glob(os.path.join(src_dir, f"{n:02d} *.jpg")))
    if not hits:
        raise SystemExit(f"Missing photo {n:02d} in {src_dir}. Run scripts/render.py first.")
    return Image.open(hits[0]).convert("RGB")


def save(im, width, name, quality=70):
    h = round(im.height * width / im.width)
    im = im.resize((width, h), Image.LANCZOS)
    im.save(os.path.join(OUT, f"{name}.webp"), "WEBP", quality=quality, method=6)


def make_images(numbers):
    for n in numbers:
        im, phone = source(SRC, n), source(SRC_IOS, n)
        save(im, LARGE_W, f"large-{n:02d}")
        save(im, THUMB_W, f"thumb-{n:02d}", quality=62)
        save(phone, PHONE_W, f"phone-{n:02d}")
        if n == CROP_EXAMPLE:
            save(im, 900, "crop-desktop")
            save(phone, 300, "crop-phone")


def social_card():
    """1280x640: the page's first screen in miniature, on white."""
    W, H, EDGE, TOP = 1280, 640, 52, 206
    ink, soft = (21, 32, 26), (91, 102, 96)
    im = Image.new("RGB", (W, H), (255, 255, 255))
    photo = source(SRC, SLIDES[0])
    photo = photo.crop((0, 0, photo.width, round(photo.height * 0.91)))  # above the printed credit
    w, h = W - 2 * EDGE, H - TOP
    photo = photo.resize((w, round(photo.height * w / photo.width)), Image.LANCZOS)
    top = (photo.height - h) // 2
    im.paste(photo.crop((0, top, w, top + h)), (EDGE, TOP))

    d = ImageDraw.Draw(im)
    d.text((EDGE, 36), "background.golf", font=load_font(27, 600), fill=ink)
    r = ROWS[SLIDES[0]]
    credit = f"{r['course']}. Photo: {r['photographer']}, {r['license']}"
    d.text((W - EDGE, 44), credit, font=load_font(17, 400), fill=soft, anchor="ra")
    d.text((EDGE - 4, 94), "60 free golf course wallpapers", font=load_font(76, 500), fill=ink)

    im.save(os.path.join(OUT, "social.jpg"), "JPEG", quality=86, optimize=True)
    shutil.copy(os.path.join(OUT, "social.jpg"),
                os.path.join(ROOT, "preview", "social-preview.jpg"))


def escaped(n):
    return {k: html.escape(str(v)) for k, v in ROWS[n].items()}


def thumb_position(focus):
    """object-position that centers a phone strip thumbnail (46x72, from a 16:9 image) on `focus`."""
    shown = (46 / 72) / (16 / 9)
    return round(100 * min(max((focus - shown / 2) / (1 - shown), 0), 1))


def thumb(n):
    r = escaped(n)
    keep = f' data-keep="{KEEP[n]}"' if n in KEEP else ""
    focus = ROWS[n].get("phone_focus")
    style = f' style="--focus: {thumb_position(focus)}%"' if focus else ""
    return (
        f'        <li><a href="img/large-{n:02d}.webp" data-phone="img/phone-{n:02d}.webp"'
        f' data-place="{r["location"]}" data-credit="{r["photographer"]}, {r["license"]}"'
        f' data-source="{r["source_page"]}" data-note="{r["note"]}"{keep}>'
        f'<img loading="lazy" src="img/thumb-{n:02d}.webp" width="320" height="180"{style}'
        f' alt="{r["course"]}"></a></li>'
    )


def slides_html():
    n = SLIDES[0]
    r = escaped(n)
    return "\n".join([
        f'      <div class="frame" id="frame"><picture>'
        f'<source media="(max-width: 699px)" srcset="img/phone-{n:02d}.webp">'
        f'<img src="img/large-{n:02d}.webp" fetchpriority="high" alt="{r["course"]}. {r["note"]}">'
        f'</picture></div>',
        f'      <p class="caption" id="caption"><b>{r["course"]}</b> <span>{r["location"]}</span>'
        f' <a href="{r["source_page"]}">{r["photographer"]}, {r["license"]}</a></p>',
        '      <ul class="strip" id="strip">',
        *[thumb(n) for n in SLIDES],
        '      </ul>',
    ])


def crop_edges(n):
    """How far the phone crop is from each side of the 16:9 version, in percent."""
    w, h = map(int, ROWS[n]["original_resolution"].split("x"))
    phone_w, phone_h = TARGETS["ios"]["size"]
    width = h * phone_w / phone_h
    left = crop_left(w, width, ROWS[n].get("phone_focus", 0.5))
    shown = min(w, h * 16 / 9)
    margin = (w - shown) / 2
    return 100 * (left - margin) / shown, 100 * (w - margin - left - width) / shown


def crop_html():
    left, right = crop_edges(CROP_EXAMPLE)
    course = escaped(CROP_EXAMPLE)["course"]
    return f'''      <div class="crop">
        <figure>
          <div class="marked" style="--left: {left:.2f}%; --right: {right:.2f}%"><img loading="lazy" src="img/crop-desktop.webp" width="900" height="506" alt="{course}, with a tall rectangle marking {CROP_SHOWS}"></div>
          <figcaption>Desktop</figcaption>
        </figure>
        <figure>
          <img loading="lazy" src="img/crop-phone.webp" width="300" height="650" alt="The phone version, showing {CROP_SHOWS}">
          <figcaption>Phone</figcaption>
        </figure>
      </div>'''


def write_page():
    with open(PAGE, encoding="utf-8") as f:
        page = f.read()
    for name, markup in (("slides", slides_html()), ("crop", crop_html())):
        start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
        head, rest = page.split(start)
        tail = rest.split(end)[1]
        page = f"{head}{start}\n{markup}\n      {end}{tail}"
    with open(PAGE, "w", encoding="utf-8") as f:
        f.write(page)


def main():
    wanted = [int(a) for a in sys.argv[1:]] or sorted(ROWS)
    os.makedirs(OUT, exist_ok=True)
    make_images(wanted)
    if SLIDES[0] in wanted:
        social_card()
    write_page()
    total = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT))
    print(f"{len(wanted)} photos, docs/img/ is now {total / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
