"""Run with python3 scripts/test_illustration.py (Pillow for pixel tests)."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from illustration_score import ART, SCIENCE, FIELDS, WEIGHTS, score


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.form = dict(dict.fromkeys(FIELDS, "test"), status="draft", blockers=[],
                         ratings={key: [4, "equal in the compared views"] for key in WEIGHTS})

    def test_parity_and_drop(self):
        self.assertEqual(score(self.form)["index"], 100)
        self.form["ratings"]["mechanism"] = [2, "requires a label"]
        self.assertEqual(score(self.form)["index"], 90)

    def test_no_credit_for_missing_review(self):
        for bad in ([True, "x"], [4, ""], [-1, "x"], [5, "x"]):
            self.form["ratings"]["finish"] = bad
            with self.assertRaises(ValueError):
                score(self.form)
        del self.form["ratings"]["finish"]
        with self.assertRaises(ValueError):
            score(self.form)

    def test_scientific_fidelity(self):
        self.form["ratings"] = {k: [4, "equal"] for k in SCIENCE}
        self.form["ratings"]["coverage"] = [3, "minor comparison omitted"]
        result = score(self.form, science=True)
        self.assertEqual((result["index"], result["version"]), (95, "science-v1"))
        with self.assertRaises(ValueError):
            score(self.form, science=True, art=True)

    def test_independent_art_scale(self):
        with self.assertRaises(ValueError):
            score(self.form, art=True)
        self.form["ratings"] = {k: [4, "equal"] for k in ART}
        self.assertEqual(score(self.form, art=True)["index"], 100)
        self.form["ratings"]["rhythm"] = [2, "repetitive"]
        self.assertEqual(score(self.form, art=True)["index"], 90)
        with self.assertRaises(ValueError):
            score(self.form)

    def test_blocked(self):
        self.form["blockers"] = ["clipping"]
        with self.assertRaises(ValueError):
            score(self.form)

    def test_legacy_score_refuses_unchecked_interiors(self):
        with tempfile.TemporaryDirectory() as folder:
            report = Path(folder, "figure.report.json")
            for data, message in [({}, "Coverage unknown"), ({"embedded_art": 2}, "withheld")]:
                report.write_text(json.dumps(dict(data, metrics={})))
                result = subprocess.run([sys.executable, str(Path(__file__).with_name("score.py")),
                                         str(report)], capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stderr)

    def test_cellular(self):
        from cellular_svg import CellArt
        import xml.etree.ElementTree as ET
        art = CellArt("test")
        tissue = art.tissue(0, 0, 130, 50, seed=1)
        self.assertEqual(tissue, CellArt("test").tissue(0, 0, 130, 50, seed=1))
        body = tissue + art.domain(30, 20, 12, 9, "#aabbcc")
        body += art.bilayer(0, 50, 140, 10, 2, 15)
        body += art.cable(1, 10, 95, 40, 6, ["#112233", "#ddeeff"])
        root = ET.fromstring("<svg>" + art.defs() + body + "</svg>")
        ids = [e.get("id") for e in root.iter() if e.get("id")]
        self.assertEqual(len(ids), len(set(ids)))
        for use in root.iter('use'):
            self.assertIn(use.attrib["{http://www.w3.org/1999/xlink}href"][1:], ids)

    def test_matte_paint(self):
        from cellular_svg import CellArt
        smooth = CellArt()
        matte = CellArt(matte=True)
        for a in (smooth, matte):
            a.domain(12, 8, 5, 4, "#417780")
        self.assertNotEqual(smooth.defs(), matte.defs())
        self.assertIn('offset="36%"', matte.defs())

    def test_ink(self):
        from PIL import Image
        from ink_profile import profile
        transparent = Image.new("RGBA", (144, 144))
        self.assertEqual(profile(transparent, 25.4)[2:], [0, 0, 0])
        transparent.paste("red", (0, 0, 72, 144))
        dark, color, edges = profile(transparent, 25.4)[2:]
        self.assertEqual((dark, color), (50, 50))
        self.assertGreater(edges, 0)


if __name__ == "__main__":
    unittest.main()
