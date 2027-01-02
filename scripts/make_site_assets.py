#!/usr/bin/env python3
"""
Generate web-sized images for the GitHub Pages site in docs/img/, and the
gallery markup in docs/index.html.

    python3 scripts/make_site_assets.py        # everything
    python3 scripts/make_site_assets.py 46     # only photo 46's images

Either way the gallery between the "gallery:start" and "gallery:end" comments in
docs/index.html is rewritten from credits.json, so a replaced photo gets the
right course, place, photographer and license.

Produces:
    hero-NN.jpg    first-screen photos (1600px wide)
    square-NN.jpg  the same photos cropped square for narrow screens (900px)
    thumb-NN.jpg   the same photos again, for the row under the large one (280px)
    lead-NN.jpg    the large photos in the gallery (1200px wide)
    card-NN.jpg    every photo, for the gallery (640px wide)
    phone-NN.jpg   every photo as the phone pack crops it (360px wide)
    social.jpg     1280x640 card for og:image and GitHub's social preview

social.jpg is also copied to preview/social-preview.jpg, which is the file to
drag into Settings -> General -> Social preview (GitHub exposes no API for it).
"""
import glob, html, json, os, shutil, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "wallpapers", "16x9")
SRC_IOS = os.path.join(ROOT, "wallpapers", "ios")
OUT = os.path.join(ROOT, "docs", "img")
PAGE = os.path.join(ROOT, "docs", "index.html")
FONT = os.path.join(ROOT, "docs", "fonts", "national-park.woff2")
ROWS = {r["number"]: r for r in json.load(open(os.path.join(ROOT, "credits.json")))}

# First-screen photos, in order, with the horizontal center of the square crop
# (0 = left edge, 1 = right edge). Keep in step with the thumbnails in index.html.
HERO = {15: 0.82, 23: 0.42, 30: 0.90, 51: 0.40, 17: 0.55, 45: 0.50, 12: 0.66}

# The gallery: a heading, then rows. Each row names its shape and its photos.
#   lead2  one large photo beside two stacked ones
#   lead4  one large photo beside a block of four
#   row    photos of equal width
GALLERY = [
    ("Ireland", [("lead4", [12, 20, 8, 18, 16]), ("row", [9, 10, 19])]),
    ("Scotland", [("lead4", [13, 14, 21, 24, 22])]),
    ("Norway, Sweden and Iceland", [("lead2", [28, 25, 6]), ("row", [7, 29, 26])]),
    ("France, Switzerland, Austria and Spain", [("row", [15, 30]), ("row", [34, 31])]),
    ("Canada", [("lead2", [1, 32, 33]), ("row", [4, 2, 5, 3])]),
    ("Hawaii", [("lead2", [39, 37, 38]), ("row", [36, 40, 35])]),
    ("Mainland United States", [("lead4", [51, 43, 42, 52, 44]), ("row", [11, 46, 50, 53]),
                                ("row", [48, 49, 41, 47])]),
    ("New Zealand, Japan, Australia, Egypt, South Africa and Thailand",
     [("row", [23, 17]), ("row", [27, 45, 54]), ("row", [55, 59, 60]), ("row", [57, 56, 58])]),
]
# Large photos: the first of each lead row, both photos of a two-photo row, and
# the first-screen photos, which the live wallpaper preview shows at this size.
LEAD = list(HERO) + [n for _, rows in GALLERY for kind, ns in rows
        for n in (ns if len(ns) == 2 else ns[:1] if kind != "row" else [])]
HERO_W, SQUARE_W, THUMB_W, LEAD_W, CARD_W, PHONE_W = 1600, 900, 280, 1200, 640, 360
SOCIAL = 30


def load_font(size, weight):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_axes([weight])
    return f


def source(src_dir, n):
    hits = sorted(glob.glob(os.path.join(src_dir, f"{n:02d} *.jpg")))
    if not hits:
        raise SystemExit(f"Missing photo {n:02d} in {src_dir}. Run scripts/render.py first.")
    return Image.open(hits[0]).convert("RGB")


def save(im, n, width, prefix, quality=78):
    h = round(im.height * width / im.width)
    im = im.resize((width, h), Image.LANCZOS)
    im.save(os.path.join(OUT, f"{prefix}-{n:02d}.jpg"), "JPEG",
            quality=quality, optimize=True, progressive=True)


def square(im, center):
    """A square from above the burned-in credit line, which a narrower crop would
    cut in half. The page prints the full credit under the photo."""
    side = round(im.height * 0.91)
    left = min(max(round(im.width * center - side / 2), 0), im.width - side)
    return im.crop((left, 0, left + side, side))


def make_images(numbers):
    for n in numbers:
        im = source(SRC, n)
        save(im, n, CARD_W, "card")
        if n in HERO:
            save(im, n, HERO_W, "hero")
            save(square(im, HERO[n]), n, SQUARE_W, "square", quality=74)
            save(im, n, THUMB_W, "thumb")
        if n in LEAD:
            save(im, n, LEAD_W, "lead")
        save(source(SRC_IOS, n), n, PHONE_W, "phone", quality=80)


def social_card():
    """1280x640: a yellow board with the site name, beside an undarkened photo."""
    W, H, BOARD = 1280, 640, 470
    yellow, ink = (255, 208, 30), (23, 24, 26)
    im = Image.new("RGB", (W, H), yellow)
    photo = source(SRC, SOCIAL)
    s = H / (photo.height * 0.91)            # stop above the burned-in credit
    photo = photo.resize((round(photo.width * s), round(photo.height * s)), Image.LANCZOS)
    left = photo.width - (W - BOARD)
    im.paste(photo.crop((left, 0, left + W - BOARD, H)), (BOARD, 0))

    d = ImageDraw.Draw(im)
    x = 48
    y = 150
    for line in ("60 free", "golf course", "wallpapers"):
        d.text((x, y), line, font=load_font(72, 700), fill=ink)
        y += 75
    d.text((x, y + 28), "Mac, Windows, Linux,", font=load_font(29, 500), fill=ink)
    d.text((x, y + 64), "iPhone and Android", font=load_font(29, 500), fill=ink)
    d.text((x, 52), "background.golf", font=load_font(34, 700), fill=ink)
    r = ROWS[SOCIAL]
    credit = f"{r['course']}. Photo: {r['photographer'].split(' from ')[0]}, {r['license']}"
    d.text((x, H - 60), credit, font=load_font(14, 500), fill=ink)

    im.save(os.path.join(OUT, "social.jpg"), "JPEG", quality=88, optimize=True)
    shutil.copy(os.path.join(OUT, "social.jpg"),
                os.path.join(ROOT, "preview", "social-preview.jpg"))


def figure(n, span):
    r = {k: html.escape(str(v)) for k, v in ROWS[n].items()}
    src = f'src="img/card-{n:02d}.jpg"'
    if span.startswith(("big", "half")):
        size = "66vw" if span == "big" else "50vw"
        src += (f' srcset="img/card-{n:02d}.jpg 640w, img/lead-{n:02d}.jpg 1200w"'
                f' sizes="(max-width: 899px) 78vw, {size}"')
    return (
        f'      <figure class="{span}"><img loading="lazy" width="640" height="360" {src}'
        f' data-portrait="img/phone-{n:02d}.jpg" alt="{r["course"]}. {r["note"]}">'
        f'<figcaption><b>{r["course"]}</b><span>{r["location"]}</span>'
        f'<a href="{r["source_page"]}">{r["photographer"]}, {r["license"]}</a>'
        f'</figcaption></figure>'
    )


def gallery_html():
    out = []
    for heading, rows in GALLERY:
        out.append(f'    <h3>{html.escape(heading)}</h3>\n    <div class="shots">')
        for kind, ns in rows:
            if kind == "row":
                span = {2: "half", 3: "third", 4: "quarter"}[len(ns)]
                out += [figure(n, span) for n in ns]
                continue
            small = "third" if kind == "lead2" else "quarter"
            out.append(figure(ns[0], "big" if kind == "lead2" else "half tall"))
            out += [figure(n, small) for n in ns[1:]]
        out.append("    </div>")
    return "\n".join(out)


def write_gallery():
    start, end = "<!-- gallery:start -->", "<!-- gallery:end -->"
    with open(PAGE, encoding="utf-8") as f:
        page = f.read()
    head, rest = page.split(start)
    tail = rest.split(end)[1]
    with open(PAGE, "w", encoding="utf-8") as f:
        f.write(f"{head}{start}\n{gallery_html()}\n    {end}{tail}")


def write_manifest():
    def rows(numbers, prefix):
        return [{"src": f"img/{prefix}-{n:02d}.jpg", "course": ROWS[n]["course"],
                 "location": ROWS[n]["location"]} for n in numbers]
    manifest = {"hero": rows(HERO, "hero"), "cards": rows(sorted(ROWS), "card"),
                "phone": rows(sorted(ROWS), "phone")}
    with open(os.path.join(ROOT, "docs", "gallery.json"), "w") as f:
        json.dump(manifest, f, indent=2)


def main():
    wanted = [int(a) for a in sys.argv[1:]] or sorted(ROWS)
    os.makedirs(OUT, exist_ok=True)
    make_images(wanted)
    if SOCIAL in wanted:
        social_card()
    write_gallery()
    write_manifest()
    total = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT))
    print(f"{len(wanted)} photos, docs/img/ is now {total / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
