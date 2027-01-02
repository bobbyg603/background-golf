#!/usr/bin/env python3
"""
Generate web-sized images for the GitHub Pages site in docs/img/, and the wall
of photos in docs/index.html.

    python3 scripts/make_site_assets.py        # everything
    python3 scripts/make_site_assets.py 23     # only photo 23's images

Either way the markup between the "wall:start" and "wall:end" comments in
docs/index.html is rewritten from credits.json, so a replaced photo gets the
right course, place, photographer and license.

Produces:
    first-NN.webp         the first photo on the page (1600px wide)
    first-NN-square.webp  the same photo for phones (780px)
    large-NN.webp         every photo, for the big places and the enlarged view (1400px)
    card-NN.webp          every photo, for the small places (720px)
    phone-NN.webp         every photo as the phone pack crops it (360px)
    social.jpg            1280x640 card for og:image and GitHub's social preview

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
FONT = os.path.join(ROOT, "docs", "fonts", "hanken-grotesk.woff2")
ROWS = {r["number"]: r for r in json.load(open(os.path.join(ROOT, "credits.json")))}

# The first photo on the page, and the one on the social card.
FIRST = 46
FIRST_SQUARE_CENTER = 0.40   # 0 = left edge of the photo, 1 = right edge

# The wall after the first photo: a place, then rows. Each row names its shape
# and its photos. To feature a photo, put it first in a lead row or in a pair.
#   left2, right2  one large photo on that side, with two stacked beside it
#   left4, right4  one large photo on that side, with a block of four beside it
#   row            two to four photos of equal width
WALL = [
    (None, [("row", [15, 30])]),
    ("Ireland", [("left2", [12, 20, 8]), ("row", [18, 16, 9]), ("row", [10, 19])]),
    ("Scotland", [("right4", [13, 14, 21, 24, 22])]),
    ("Norway, Sweden and Iceland", [("left2", [28, 25, 6]), ("row", [7, 29, 26])]),
    ("Austria and Spain", [("row", [34, 31])]),
    ("Canada", [("right2", [1, 32, 33]), ("row", [4, 2, 5, 3])]),
    ("Mainland United States", [("left4", [51, 43, 42, 52, 44]), ("row", [11, 53, 50]),
                                ("row", [48, 49, 41, 47])]),
    ("Hawaii", [("right2", [39, 37, 38]), ("row", [36, 40, 35])]),
    ("Japan, Australia, New Zealand, Egypt, South Africa and Thailand",
     [("left2", [17, 27, 45]), ("row", [55, 54, 23, 59]), ("row", [60, 57, 56, 58])]),
]
FIRST_W, SQUARE_W, LARGE_W, CARD_W, PHONE_W = 1600, 780, 1400, 720, 360


def load_font(size, weight):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_axes([weight])
    return f


def source(src_dir, n):
    hits = sorted(glob.glob(os.path.join(src_dir, f"{n:02d} *.jpg")))
    if not hits:
        raise SystemExit(f"Missing photo {n:02d} in {src_dir}. Run scripts/render.py first.")
    return Image.open(hits[0]).convert("RGB")


def save(im, width, name, quality=72):
    h = round(im.height * width / im.width)
    im = im.resize((width, h), Image.LANCZOS)
    im.save(os.path.join(OUT, f"{name}.webp"), "WEBP", quality=quality, method=6)


def above_credit(im):
    """The photo without its bottom strip, where the credit line is printed. Only
    for places that crop further and would cut that line in half. Those places
    print the full credit next to the photo instead."""
    return im.crop((0, 0, im.width, round(im.height * 0.91)))


def make_images(numbers):
    for n in numbers:
        im = source(SRC, n)
        save(im, CARD_W, f"card-{n:02d}")
        save(im, LARGE_W, f"large-{n:02d}")
        save(source(SRC_IOS, n), PHONE_W, f"phone-{n:02d}")
        if n == FIRST:
            im = above_credit(im)
            save(im, FIRST_W, f"first-{n:02d}", quality=66)
            left = round(im.width * FIRST_SQUARE_CENTER - im.height / 2)
            left = min(max(left, 0), im.width - im.height)
            square = im.crop((left, 0, left + im.height, im.height))
            save(square, SQUARE_W, f"first-{n:02d}-square", quality=62)


def social_card():
    """1280x640: the page's first screen in miniature, on white."""
    W, H, EDGE, TOP = 1280, 640, 52, 206
    ink, soft = (21, 32, 26), (91, 102, 96)
    im = Image.new("RGB", (W, H), (255, 255, 255))
    photo = above_credit(source(SRC, FIRST))
    w, h = W - 2 * EDGE, H - TOP
    photo = photo.resize((w, round(photo.height * w / photo.width)), Image.LANCZOS)
    top = (photo.height - h) // 2
    im.paste(photo.crop((0, top, w, top + h)), (EDGE, TOP))

    d = ImageDraw.Draw(im)
    d.text((EDGE, 36), "background.golf", font=load_font(27, 600), fill=ink)
    r = ROWS[FIRST]
    credit = f"{r['course']}. Photo: {r['photographer']}, {r['license']}"
    d.text((W - EDGE, 44), credit, font=load_font(17, 400), fill=soft, anchor="ra")
    d.text((EDGE - 4, 94), "60 free golf course wallpapers", font=load_font(76, 500), fill=ink)

    im.save(os.path.join(OUT, "social.jpg"), "JPEG", quality=86, optimize=True)
    shutil.copy(os.path.join(OUT, "social.jpg"),
                os.path.join(ROOT, "preview", "social-preview.jpg"))


# Each kind of place on the wall, and its share of the window's width.
WIDTHS = {"lead2": 62, "lead4": 47, "half": 47, "third": 31, "quarter": 23}


def figure(n, place, extra=""):
    r = {k: html.escape(str(v)) for k, v in ROWS[n].items()}
    if place == "first":
        phone = f'srcset="img/first-{n:02d}-square.webp" width="780" height="780"'
        src = f'src="img/first-{n:02d}.webp" width="1600" height="819" fetchpriority="high"'
    else:
        phone = f'srcset="img/phone-{n:02d}.webp" width="360" height="780"'
        narrow = 94 if place.startswith("lead") else 47
        src = (f'loading="lazy" src="img/card-{n:02d}.webp"'
               f' srcset="img/card-{n:02d}.webp 720w, img/large-{n:02d}.webp 1400w"'
               f' sizes="(max-width: 999px) {narrow}vw, {WIDTHS[place]}vw"'
               f' width="720" height="405"')
    return (
        f'      <figure class="{(place + " " + extra).strip()}"><a href="img/large-{n:02d}.webp">'
        f'<picture><source media="(max-width: 699px)" {phone}>'
        f'<img {src} alt="{r["course"]}. {r["note"]}"></picture></a>'
        f'<figcaption><b>{r["course"]}</b> <span>{r["location"]}</span> '
        f'<a href="{r["source_page"]}">{r["photographer"]}, {r["license"]}</a>'
        f'</figcaption></figure>'
    )


def wall_html():
    out = [figure(FIRST, "first"),
           '      <p class="phone-note">The photos below are cropped the way the phone packs crop '
           'them. Tap one to see the whole photo.</p>']
    for place, rows in WALL:
        if place:
            out.append(f"      <h2>{html.escape(place)}</h2>")
        out.append('      <div class="group">')
        for kind, ns in rows:
            if kind == "row":
                out += [figure(n, {2: "half", 3: "third", 4: "quarter"}[len(ns)]) for n in ns]
                continue
            side, count = kind[:-1], kind[-1]
            out.append(figure(ns[0], "lead" + count, side))
            out += [figure(n, {"2": "third", "4": "quarter"}[count], "beside") for n in ns[1:]]
        out.append("      </div>")
    return "\n".join(out)


def write_wall():
    start, end = "<!-- wall:start -->", "<!-- wall:end -->"
    with open(PAGE, encoding="utf-8") as f:
        page = f.read()
    head, rest = page.split(start)
    tail = rest.split(end)[1]
    with open(PAGE, "w", encoding="utf-8") as f:
        f.write(f"{head}{start}\n{wall_html()}\n      {end}{tail}")


def write_manifest():
    def rows(numbers, prefix):
        return [{"src": f"img/{prefix}-{n:02d}.webp", "course": ROWS[n]["course"],
                 "location": ROWS[n]["location"]} for n in numbers]
    manifest = {"cards": rows(sorted(ROWS), "card"), "phone": rows(sorted(ROWS), "phone")}
    with open(os.path.join(ROOT, "docs", "gallery.json"), "w") as f:
        json.dump(manifest, f, indent=2)


def main():
    wanted = [int(a) for a in sys.argv[1:]] or sorted(ROWS)
    os.makedirs(OUT, exist_ok=True)
    make_images(wanted)
    if FIRST in wanted:
        social_card()
    write_wall()
    write_manifest()
    total = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT))
    print(f"{len(wanted)} photos, docs/img/ is now {total / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
