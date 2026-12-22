"""Run with uv run --with numpy --with pillow python -B scripts/test_plate_profile.py."""
import unittest
from PIL import Image
from plate_profile import profile


class PlateProfileTests(unittest.TestCase):
    def test_transparent_paper(self):
        d = profile(Image.new("RGBA", (128, 128)), 128)
        self.assertEqual((d["white"], d["colored_dark"], d["quiet"]), (100, 0, 100))

    def test_uniform_fields(self):
        im = Image.new("RGB", (128, 128), "#eeeae5")
        im.paste("#123456", (64, 0, 128, 128))
        d = profile(im, 128)
        self.assertEqual((d["white"], d["light"], d["color"], d["colored_dark"]), (0, 50, 50, 100))
        self.assertEqual(d["quiet"], 100)

    def test_partial_grid(self):
        self.assertEqual(profile(Image.new("RGB", (121, 1)), 121)["quiet"], 100)


if __name__=="__main__":
    unittest.main()
