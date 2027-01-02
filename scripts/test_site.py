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
    def test_gallery_shows_every_photo_once_with_its_credit(self):
        gallery = PAGE.split("<!-- gallery:start -->")[1].split("<!-- gallery:end -->")[0]
        figures = re.findall(r"<figure.*?</figure>", gallery)
        numbers = [int(re.search(r'src="img/card-(\d+)', f).group(1)) for f in figures]
        self.assertEqual(sorted(numbers), sorted(ROWS))
        for n, figure in zip(numbers, figures):
            r = ROWS[n]
            for field in ("course", "location", "photographer", "license", "source_page"):
                self.assertIn(html.escape(r[field]), figure, f"photo {n} {field}")

    def test_first_screen_photos_are_credited(self):
        links = re.findall(r'<a href="img/hero-(\d+).jpg"[^>]*data-where="([^"]*)"'
                           r' data-credit="([^"]*)"><img[^>]*alt="([^"]*)"', PAGE)
        self.assertEqual(len(links), 7)
        for n, where, credit, course in links:
            r = ROWS[int(n)]
            self.assertEqual(html.unescape(where), r["location"])
            self.assertEqual(html.unescape(credit), f"{r['photographer']}, {r['license']}")
            self.assertEqual(html.unescape(course), r["course"])
            for prefix in ("square", "lead"):  # built from the hero name in site.js
                self.assertTrue(os.path.exists(os.path.join(DOCS, "img", f"{prefix}-{n}.jpg")))

    def test_local_files_exist(self):
        files = re.findall(r'(?:src|href|data-portrait)="((?:img|fonts)/[^"]+|[\w-]+\.\w+)"', PAGE)
        files += re.findall(r"(img/[\w-]+\.jpg) \d+w", PAGE)
        self.assertGreater(len(files), 120)
        for f in files:
            self.assertTrue(os.path.exists(os.path.join(DOCS, f)), f)

    def test_counts_in_the_text(self):
        share_alike = sum(r["license"].startswith("CC BY-SA") for r in ROWS.values())
        text = " ".join(PAGE.split())
        self.assertIn(f"{len(ROWS) - share_alike} are CC BY. The other {share_alike} are CC BY-SA", text)
        countries = {r["location"].split(", ")[-1] for r in ROWS.values()}
        self.assertEqual(text.count(f"from {len(countries)} countries"), 2)


if __name__ == "__main__":
    unittest.main()
