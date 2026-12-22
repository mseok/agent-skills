"""uv run --with pillow --with pymupdf python test_render_assets.py"""

import io
import tempfile
import unittest
from pathlib import Path

import pymupdf as fitz
from PIL import Image
from render_assets import effective_ppi, extract, local_image, placement, svg_image


class RenderAssets(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.png = self.root / "source.png"
        img = Image.new("RGBA", (200, 100), (90, 30, 80, 128))
        img.putpixel((0, 0), (255, 0, 0, 255))
        img.save(self.png)
        self.pdf = self.root / "source.pdf"
        with fitz.open() as doc:
            page = doc.new_page(width=300, height=450)
            ref = page.insert_image(fitz.Rect(10, 30, 110, 80), filename=str(self.png))
            page.insert_image(fitz.Rect(20, 130, 220, 230), xref=ref)
            page.set_rotation(90)
            doc.save(self.pdf)

    def test_local_file(self):
        item = local_image(self.png)
        self.assertEqual(effective_ppi(item, 25.4), [200, 200])
        self.assertEqual(placement(item, 5, 7, 60), ([60, 0, 0, 30, 5, 7], 30))
        tag, height = svg_image(self.root, item, 5, 7, 60)
        self.assertEqual(height, 30)
        self.assertIn("data:image/png;base64,", tag)
        self.png.write_bytes(b"changed")
        with self.assertRaises(ValueError):
            svg_image(self.root, item, 5, 7, 60)

    def test_reflection(self):
        item = dict(bbox_pt=(10, 20, 110, 100), matrix=(100, 0, 0, -80, 10, 100))
        self.assertEqual(placement(item, 12, 40, 50), ([50, 0, 0, -40, 12, 80], 40))

    def test_rotation_repeated_object_and_soft_mask(self):
        items = extract(self.pdf, 1)["images"]
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["xref"], items[1]["xref"])
        self.assertEqual(items[0]["bbox_pt"], [370, 10, 420, 110])
        self.assertEqual(placement(items[0], 0, 0, 30), ([0, 60, -30, 0, 30, 0], 60))
        self.assertEqual(effective_ppi(items[0], 25.4), [100, 100])
        out = self.root / "selected"
        info = extract(self.pdf, 1, [2], out)
        self.assertEqual(len(info["images"]), 1)
        file = out / info["images"][0]["file"]
        with Image.open(io.BytesIO(file.read_bytes())) as img:
            self.assertEqual(img.getpixel((1, 1))[3], 128)
            self.assertEqual(img.getpixel((0, 0))[3], 255)
        self.assertFalse((out / "render1.png").exists())
        file.write_bytes(b"preserve edits")
        with self.assertRaises(FileExistsError):
            extract(self.pdf, 1, [2], out)
        self.assertEqual(file.read_bytes(), b"preserve edits")

    def test_invalid_selection(self):
        for p, ids in ((0, [1]), (2, [1]), (1, [0]), (1, [3])):
            with self.assertRaises(ValueError):
                extract(self.pdf, p, ids, self.root / "invalid")


if __name__ == "__main__":
    unittest.main()
