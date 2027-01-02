#!/usr/bin/env python3
"""
Check where phone wallpapers are cropped, that the website shows the same crop, and how files are named.
Needs Pillow, like render.py.

    python3 scripts/test_render.py
"""
import json, os, sys, tempfile, unittest
from unittest import mock
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_credits
import make_live_manifest
import make_site_assets as site
import render


class CropLeft(unittest.TestCase):
    def test_default_is_the_middle(self):
        for image_width, width in ((4000, 1290), (4001, 1290), (4194, 1291), (1290, 1290)):
            self.assertEqual(render.crop_left(image_width, width), (image_width - width) // 2)

    def test_shifted(self):
        self.assertEqual(render.crop_left(4000, 1000, 0.3), 700)
        self.assertEqual(render.crop_left(4000, 1000, 0.7), 2300)

    def test_stays_on_the_photo(self):
        self.assertEqual(render.crop_left(4000, 1000, 0), 0)
        self.assertEqual(render.crop_left(4000, 1000, 0.1), 0)
        self.assertEqual(render.crop_left(4000, 1000, 0.9), 3000)
        self.assertEqual(render.crop_left(4000, 1000, 1), 3000)


class Credits(unittest.TestCase):
    def test_every_phone_focus_is_a_share_of_the_width(self):
        for r in render.CREDITS:
            self.assertTrue(0 <= r.get("phone_focus", 0.5) <= 1, r["number"])


class Render(unittest.TestCase):
    """Render one photo whose left third is red and the rest blue."""

    def rendered(self, target, **fields):
        row = {"number": 1, "course": "Test", "photographer": "Nobody", "license": "CC BY 4.0", **fields}
        with tempfile.TemporaryDirectory() as tmp:
            originals = os.path.join(tmp, "originals")
            os.mkdir(originals)
            photo = Image.new("RGB", (900, 600), (0, 0, 255))
            photo.paste((255, 0, 0), (0, 0, 300, 600))
            photo.save(os.path.join(originals, "01 -- test.jpg"), quality=95)
            with mock.patch.multiple(render, ORIG=originals, OUT=tmp, CREDITS=[row]), \
                    mock.patch.object(sys, "argv", ["render.py", target]), mock.patch("builtins.print"):
                render.main()
            with Image.open(os.path.join(tmp, target, "01 Test.jpg")) as im:
                return im.convert("RGB")

    def test_phone_sizes_use_phone_focus(self):
        for target in ("ios", "android"):
            centered, shifted = self.rendered(target), self.rendered(target, phone_focus=0.1)
            self.assertEqual(shifted.size, render.TARGETS[target]["size"])
            middle = (shifted.width // 2, 200)
            self.assertGreater(centered.getpixel(middle)[2], 200, target)
            self.assertGreater(shifted.getpixel(middle)[0], 200, target)

    def test_desktop_sizes_ignore_phone_focus(self):
        for target in ("16x9", "16x10"):
            self.assertEqual(self.rendered(target).tobytes(),
                             self.rendered(target, phone_focus=0.1).tobytes(), target)


class FileNames(unittest.TestCase):
    ACCENTED = {4: "Skeggjabrekkuvöllur", 15: "Golf d'Étretat", 29: "Skaftö Golfklubb", 52: "Rancho Mañana Golf Club"}

    def test_accents_are_dropped_and_the_rest_is_kept(self):
        for number, course, expected in (
            (15, "Golf d'Étretat", "15 Golf d'Etretat.jpg"),
            (15, "Golf d'E\u0301tretat", "15 Golf d'Etretat.jpg"),
            (4, "Skeggjabrekkuvöllur", "04 Skeggjabrekkuvollur.jpg"),
            (29, "Skaftö Golfklubb", "29 Skafto Golfklubb.jpg"),
            (52, "Rancho Mañana Golf Club", "52 Rancho Manana Golf Club.jpg"),
            (1, "Sønderjylland Golfklub", "01 Sonderjylland Golfklub.jpg"),
            (2, "St. Andrew's (Old) & New: 9/18", "02 St. Andrew's (Old) & New- 9-18.jpg"),
        ):
            self.assertEqual(render.wallpaper_name({"number": number, "course": course}), expected)

    def test_a_name_with_no_ascii_spelling_is_an_error(self):
        with self.assertRaisesRegex(ValueError, "ASCII_SPELLINGS"):
            render.wallpaper_name({"number": 1, "course": "川奈ホテル"})

    def test_rendered_files_and_live_list(self):
        """Render every course at a tiny size, over an older accented file, and list the results."""
        with tempfile.TemporaryDirectory() as tmp:
            originals, outdir = os.path.join(tmp, "originals"), os.path.join(tmp, "tiny")
            os.mkdir(originals)
            os.mkdir(outdir)
            for r in render.CREDITS:
                Image.new("RGB", (64, 36)).save(os.path.join(originals, f"{r['number']:02d} -- x.jpg"))
            with open(os.path.join(outdir, "15 Golf d'Étretat.jpg"), "wb"):
                pass
            target = {"tiny": {"size": (64, 36), "style": "landscape"}}
            listing = os.path.join(tmp, "wallpapers.js")
            with mock.patch.multiple(render, ORIG=originals, OUT=tmp, TARGETS=target), \
                    mock.patch("builtins.print"):
                with mock.patch.object(sys, "argv", ["render.py"]):
                    render.main()
                with mock.patch.object(sys, "argv", ["make_live_manifest.py", outdir, listing]):
                    make_live_manifest.main()
            files = os.listdir(outdir)
            with open(listing, encoding="utf-8") as f:
                items = json.loads(f.read().split("window.WALLPAPERS = ")[1].rstrip(";\n"))

        self.assertEqual(len(files), len(render.CREDITS))
        self.assertEqual(len({f.lower() for f in files}), len(files))
        for f in files:
            self.assertTrue(f.isascii(), f)
        self.assertEqual(sorted(i["file"] for i in items), sorted(files))
        courses = {int(i["file"][:2]): i["course"] for i in items}
        self.assertEqual(courses, {r["number"]: r["course"] for r in render.CREDITS})

    def test_displayed_names_keep_their_accents(self):
        courses = {r["number"]: r["course"] for r in render.CREDITS}
        credits, page = (self.read(*p) for p in (["CREDITS.md"], ["docs", "index.html"]))
        for number, course in self.ACCENTED.items():
            self.assertEqual(courses[number], course)
            self.assertIn(f"## {number:02d}. {course}\n", credits)
            self.assertIn(f'alt="{site.escaped(number)["course"]}"', page)
            name = render.wallpaper_name({"number": number, "course": course})
            self.assertEqual(make_credits.preview_label(name), f"{number:02d} {course}")

    def test_the_credit_on_the_photo_keeps_its_accents(self):
        row = {"number": 15, "course": "Golf d'Étretat", "photographer": "Nobody", "license": "CC BY 4.0"}
        with tempfile.TemporaryDirectory() as tmp:
            Image.new("RGB", (64, 36)).save(os.path.join(tmp, "15 -- x.jpg"))
            with mock.patch.multiple(render, ORIG=tmp, OUT=tmp, CREDITS=[row]), \
                    mock.patch.object(render, "draw_credit", wraps=render.draw_credit) as draw, \
                    mock.patch.object(sys, "argv", ["render.py", "ios"]), mock.patch("builtins.print"):
                render.main()
        self.assertEqual(draw.call_args.args[1], "Golf d'Étretat")

    def read(self, *path):
        with open(os.path.join(render.ROOT, *path), encoding="utf-8") as f:
            return f.read()


class Website(unittest.TestCase):
    def test_a_missing_phone_render_is_an_error(self):
        # A phone preview made from the 16:9 version would be cropped tighter than the phone pack.
        with tempfile.TemporaryDirectory() as tmp:
            desktop, phone = os.path.join(tmp, "16x9"), os.path.join(tmp, "ios")
            os.mkdir(desktop)
            os.mkdir(phone)
            Image.new("RGB", (64, 36)).save(os.path.join(desktop, "01 Test.jpg"))
            with mock.patch.multiple(site, SRC=desktop, SRC_IOS=phone, OUT=tmp), \
                    self.assertRaisesRegex(SystemExit, "Missing photo 01"):
                site.make_images([1])

    def test_marked_rectangle_matches_the_crop(self):
        row = {"original_resolution": "1600x900"}
        width = 100 * (900 * 1290 / 2796) / 1600
        for focus, left in ((0.5, 50 - width / 2), (0.3, 30 - width / 2), (0, 0), (1, 100 - width)):
            with mock.patch.object(site, "ROWS", {1: {**row, "phone_focus": focus}}):
                edges = site.crop_edges(1)
            self.assertAlmostEqual(edges[0], left, delta=0.1)
            self.assertAlmostEqual(sum(edges), 100 - width, places=6)

    def test_thumbnail_follows_the_crop(self):
        self.assertEqual(site.thumb_position(0.5), 50)
        self.assertEqual(site.thumb_position(0.05), 0)
        self.assertEqual(site.thumb_position(0.95), 100)
        self.assertLess(site.thumb_position(0.3), 30)


if __name__ == "__main__":
    unittest.main()
