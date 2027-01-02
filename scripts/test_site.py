#!/usr/bin/env python3
"""
Check docs/ against credits.json. Needs nothing beyond the standard library.

    python3 scripts/test_site.py
"""
import html, json, os, re, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")


def read(*path):
    with open(os.path.join(ROOT, *path), encoding="utf-8") as f:
        return f.read()


PAGE = read("docs", "index.html")
ROWS = {r["number"]: r for r in json.loads(read("credits.json"))}


class Site(unittest.TestCase):
    def test_slideshow_has_every_photo_once_with_its_credit(self):
        slides = PAGE.split("<!-- slides:start -->")[1].split("<!-- slides:end -->")[0]
        items = re.findall(r"<li>.*?</li>", slides)
        numbers = [int(re.search(r'href="img/large-(\d+)', i).group(1)) for i in items]
        self.assertEqual(sorted(numbers), sorted(ROWS))
        for n, item in zip(numbers, items):
            self.assertEqual(re.findall(r"img/\w+-(\d+)", item), [f"{n:02d}"] * 3)
            r = {k: html.escape(str(v)) for k, v in ROWS[n].items()}
            for text in (f'data-place="{r["location"]}"', f'data-source="{r["source_page"]}"',
                         f'data-credit="{r["photographer"]}, {r["license"]}"', f'alt="{r["course"]}"'):
                self.assertIn(text, item, f"photo {n}")
        for a, b in zip(numbers, numbers[1:]):
            self.assertNotEqual(ROWS[a]["course"], ROWS[b]["course"], f"{a} and {b} are neighbors")

        opening = slides.split("<ul")[0]
        for field in ("course", "location", "photographer", "license", "source_page"):
            self.assertIn(html.escape(ROWS[numbers[0]][field]), opening)

    def test_image_files_match_the_page(self):
        files = re.findall(r'(?:src|href|srcset|data-phone)="((?:img|fonts)/[^" ]+|[\w-]+\.\w+)"', PAGE)
        self.assertGreater(len(files), 180)
        for f in files:
            self.assertTrue(os.path.exists(os.path.join(DOCS, f)), f)
        used = {os.path.basename(f) for f in files} | {"social.jpg"}
        self.assertEqual(set(os.listdir(os.path.join(DOCS, "img"))) - used, set())

    def test_download_sizes_agree(self):
        # Each ZIP's size is in the download links and again in its setup steps.
        sizes = {}
        for line in PAGE.splitlines():
            zip_name = re.search(r"background-golf-\w+\.zip", line)
            size = re.search(r"\d+ MB", line)
            if zip_name and size:
                sizes.setdefault(zip_name.group(), []).append(size.group())
        self.assertEqual({z: len(s) for z, s in sizes.items()}, {
            "background-golf-16x10.zip": 2, "background-golf-16x9.zip": 4,
            "background-golf-ios.zip": 2, "background-golf-android.zip": 2})
        for zip_name, found in sizes.items():
            self.assertEqual(len(set(found)), 1, zip_name)

    def test_counts_in_the_text(self):
        share_alike = sum(r["license"].startswith("CC BY-SA") for r in ROWS.values())
        text = " ".join(PAGE.split())
        self.assertIn(f"{len(ROWS) - share_alike} are CC BY. The other {share_alike} are CC BY-SA", text)
        countries = {r["location"].split(", ")[-1] for r in ROWS.values()}
        # The page description, the social description and the line under the title.
        self.assertEqual(re.findall(r"(\d+) countries", text), [str(len(countries))] * 3)


if __name__ == "__main__":
    unittest.main()
