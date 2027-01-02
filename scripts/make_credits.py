#!/usr/bin/env python3
"""Regenerate CREDITS.md and preview contact sheets from credits.json."""
import glob, json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROWS = sorted(json.load(open(os.path.join(ROOT, "credits.json"))), key=lambda r: r["number"])


def write_credits():
    L = [
        "# background.golf — Credits & Provenance", "",
        f"All {len(ROWS)} photographs come from [Wikimedia Commons](https://commons.wikimedia.org/) ",
        "under free Creative Commons licenses. Each is credited to its photographer below, and the ",
        "same credit is burned into the bottom-right corner of every rendered wallpaper.", "",
        "**None of these images are public domain.** Every one requires attribution. Images marked ",
        "**CC BY-SA** additionally require that adaptations be shared under the same license. The ",
        "cropped, credited wallpapers in this repository are adaptations, and each remains under the ",
        "license of its source photograph — listed per image below.", "",
        "Modifications made to every image: scaled and cropped to the target aspect ratio, and a ",
        "credit line composited into the bottom-right corner. Desktop sizes are cropped from the ",
        "middle, and phone sizes from the part of the photo that best shows the course. No colour ",
        "grading, retouching, or content changes.", "", "---", "",
    ]
    for r in ROWS:
        L += [
            f"## {r['number']:02d}. {r['course']}",
            f"**Location:** {r['location']}  ",
            f"**About this shot:** {r['note']}  ", "",
            f"- **Photographer:** {r['photographer'] or '(see source page)'}",
            f"- **License:** {r['license']}",
            f"- **Original resolution:** {r['original_resolution'].replace('x', '×')}",
            f"- **Original filename:** `{r['original_filename']}`",
            f"- **Source page:** {r['source_page']}",
            f"- **Direct file URL:** {r['direct_file_url']}", "",
        ]
    L += ["---", "", "## Summary", "",
          "| # | Course | Location | Photographer | License |",
          "|---|--------|----------|--------------|---------|"]
    for r in ROWS:
        L.append(f"| {r['number']:02d} | {r['course']} | {r['location']} | "
                 f"{r['photographer'] or '—'} | {r['license']} |")
    L += ["", "## License texts", "",
          "- [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)",
          "- [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)",
          "- [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)",
          "- [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/)",
          "- [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)",
          "- [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)", ""]
    open(os.path.join(ROOT, "CREDITS.md"), "w").write("\n".join(L))
    print("wrote CREDITS.md")


def preview_label(path):
    """Number and course from credits.json, since file names have no accents."""
    number = int(os.path.basename(path)[:2])
    course = next(r["course"] for r in ROWS if r["number"] == number)
    return f"{number:02d} {course}"[:46]


def write_previews():
    src = os.path.join(ROOT, "wallpapers", "16x9")
    files = sorted(glob.glob(os.path.join(src, "*.jpg")))
    if not files:
        print("no rendered wallpapers; skipping previews")
        return
    out = os.path.join(ROOT, "preview")
    os.makedirs(out, exist_ok=True)
    CW, CH, COLS, ROWS_N = 400, 225, 4, 5
    PER = COLS * ROWS_N
    try:
        font = ImageFont.truetype("/System/Library/Fonts/SFNS.ttf", 13)
    except Exception:
        font = ImageFont.load_default()
    for i in range(0, len(files), PER):
        chunk = files[i:i + PER]
        sh = Image.new("RGB", (CW * COLS, (CH + 20) * ROWS_N), (17, 17, 17))
        d = ImageDraw.Draw(sh)
        for p, f in enumerate(chunk):
            col, row = p % COLS, p // COLS
            x, y = col * CW, row * (CH + 20)
            im = Image.open(f).convert("RGB")
            im.thumbnail((CW - 6, CH - 6))
            sh.paste(im, (x + 3, y + 3))
            d.text((x + 5, y + CH + 4), preview_label(f), fill=(228, 228, 228), font=font)
        n = i // PER + 1
        sh.save(os.path.join(out, f"contact-sheet-{n}.jpg"), quality=82, optimize=True)
        print(f"wrote preview/contact-sheet-{n}.jpg")


if __name__ == "__main__":
    write_credits()
    write_previews()
