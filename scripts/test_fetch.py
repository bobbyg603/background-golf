#!/usr/bin/env python3
"""
Check which originals are downloaded, kept and set aside. Downloads nothing.

    python3 scripts/test_fetch.py
"""
import os, sys, tempfile, unicodedata, unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_originals


def row(number, filename):
    return {"number": number, "course": "Test", "original_filename": filename,
            "original_resolution": "1x1", "direct_file_url": f"https://example.org/{number}",
            "source_page": "https://example.org"}


class Fetch(unittest.TestCase):
    def run_with(self, rows, files):
        """Run the script with `files` already there. Returns (fetched, originals, unused)."""
        fetched = []

        def fake_fetch(url, dest):
            fetched.append(os.path.basename(dest))
            with open(dest, "wb") as f:
                f.write(b"new")
            return True

        with tempfile.TemporaryDirectory() as tmp:
            orig, unused = os.path.join(tmp, "originals"), os.path.join(tmp, "originals-unused")
            os.mkdir(orig)
            for name in files:
                with open(os.path.join(orig, name), "wb") as f:
                    f.write(b"x" * 60_000)
            with mock.patch.multiple(fetch_originals, ORIG=orig, UNUSED=unused, CREDITS=rows,
                                     fetch=fake_fetch), \
                    mock.patch("time.sleep"), mock.patch("builtins.print"):
                fetch_originals.main()
            aside = sorted(os.listdir(unused)) if os.path.isdir(unused) else []
            return fetched, sorted(os.listdir(orig)), aside

    def test_only_missing_photos_are_downloaded(self):
        fetched, originals, unused = self.run_with([row(1, "a.jpg"), row(2, "b.jpg")], ["01 -- a.jpg"])
        self.assertEqual(fetched, ["02 -- b.jpg"])
        self.assertEqual(originals, ["01 -- a.jpg", "02 -- b.jpg"])
        self.assertEqual(unused, [])

    def test_a_replaced_photo_is_not_left_under_its_number(self):
        fetched, originals, unused = self.run_with([row(46, "new.jpg")], ["46 -- a old course.jpg"])
        self.assertEqual(fetched, ["46 -- new.jpg"])
        self.assertEqual(originals, ["46 -- new.jpg"])
        self.assertEqual(unused, ["46 -- a old course.jpg"])

    def test_a_photo_that_moved_to_another_number_is_not_reused(self):
        _, originals, unused = self.run_with([row(1, "b.jpg")], ["01 -- a.jpg", "02 -- b.jpg"])
        self.assertEqual(originals, ["01 -- b.jpg"])
        self.assertEqual(unused, ["01 -- a.jpg", "02 -- b.jpg"])

    def test_accented_names_and_other_files_stay(self):
        decomposed = unicodedata.normalize("NFD", "15 -- Étretat.jpg")
        _, originals, unused = self.run_with([row(15, "Étretat.jpg")], [decomposed, ".DS_Store"])
        self.assertIn(".DS_Store", originals)
        self.assertIn(decomposed, originals)
        self.assertEqual(unused, [])


if __name__ == "__main__":
    unittest.main()
