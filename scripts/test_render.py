#!/usr/bin/env python3
"""
Check where phone wallpapers are cropped, and that the website shows the same crop. Needs Pillow, like render.py.

    python3 scripts/test_render.py
"""
import os, sys, tempfile, unittest
from unittest import mock
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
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


class Website(unittest.TestCase):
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
