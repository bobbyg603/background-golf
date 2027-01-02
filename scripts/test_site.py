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
    def test_wall_shows_every_photo_once_with_its_credit(self):
        wall = PAGE.split("<!-- wall:start -->")[1].split("<!-- wall:end -->")[0]
        figures = re.findall(r"<figure.*?</figure>", wall)
        numbers = [int(re.search(r'href="img/large-(\d+)', f).group(1)) for f in figures]
        self.assertEqual(sorted(numbers), sorted(ROWS))
        for n, figure in zip(numbers, figures):
            self.assertEqual(set(re.findall(r"img/\w+-(\d+)", figure)), {f"{n:02d}"})
            r = ROWS[n]
            for field in ("course", "location", "photographer", "license", "source_page"):
                self.assertIn(html.escape(r[field]), figure, f"photo {n} {field}")

    def test_local_files_exist(self):
        files = re.findall(r'(?:src|href|srcset)="((?:img|fonts)/[^" ]+|[\w-]+\.\w+)"', PAGE)
        files += re.findall(r"(img/[\w-]+\.webp) \d+w", PAGE)
        self.assertGreater(len(files), 180)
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
