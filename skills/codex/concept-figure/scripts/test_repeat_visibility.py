"""uv run --with pillow --with numpy --with scipy python -B test_repeat_visibility.py"""

import tempfile
import unittest
from pathlib import Path

from PIL import Image

from repeat_visibility import compare, inspect


class RepeatViews(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)

    def make(self, name, boxes, color="#253d87"):
        image = Image.new("RGBA", (240, 240), (0, 0, 0, 0))
        for box in boxes:
            image.paste(color, box)
        path = self.base / name
        image.save(path)
        return path

    def test_fallback_when_repeats_overlap(self):
        front = self.make("front.png", [(30, 70, 210, 170)])
        side = self.make("side.png", [(30, y, 210, y + 25) for y in (20, 80, 140, 200)])
        result = compare([front, side], expected=4, width=100, dark_below=140, axis="y")
        self.assertEqual(result["candidate"], str(side))
        self.assertEqual([v["patches"] for v in result["views"]], [1, 4])
        self.assertEqual(result["views"][1]["scans"], [4, 4, 4])

    def test_count_alone_can_be_misleading(self):
        crop = self.make("fragment.png", [(15, 30, 210, 60), (15, 150, 55, 185)])
        result = compare([crop], expected=2, width=120, color="#253d87", axis="y")
        self.assertEqual(result["views"][0]["patches"], 2)
        self.assertIsNone(result["candidate"])

    def test_columns_colour_and_noise(self):
        boxes = [(x, 20, x + 20, 210) for x in (15, 90, 180)]
        crop = self.make("col.png", boxes + [(8, 8, 9, 9)], color="#863152")
        result = inspect(crop, width=240, expected=3, color="#883455", tolerance=6, axis="x")
        self.assertTrue(result["matches"])
        self.assertEqual(result["scans"], [3, 3, 3])
        self.assertEqual(result["largest_areas"][-1], 1)

    def test_reduction_erases_a_gap(self):
        crop = self.make("merged.png", [(20, 40, 220, 120), (20, 121, 220, 200)])
        self.assertTrue(inspect(crop, width=240, expected=2, dark_below=170)["matches"])
        self.assertFalse(inspect(crop, width=40, expected=2, dark_below=170)["matches"])

    def test_transparent_black_colours_are_composited(self):
        crop = self.make("empty.png", [])
        self.assertEqual(inspect(crop, width=80, expected=2, dark_below=170)["patches"], 0)

    def test_do_not_invent_pixels(self):
        crop = self.make("small.png", [])
        with self.assertRaises(ValueError):
            inspect(crop, width=480, expected=3, color="red")
        with self.assertRaises(ValueError):
            inspect(crop, width=100, expected=3, color="red", dark_below=130)


if __name__ == "__main__":
    unittest.main()
