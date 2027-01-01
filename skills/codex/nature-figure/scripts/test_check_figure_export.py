#!/usr/bin/env python3
"""Unit and smoke tests for check_figure_export.py (stdlib only, LC_ALL=C safe)."""
from __future__ import annotations

import json
import pathlib
import struct
import sys
import tempfile
import unittest
import zlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import check_figure_export as cfe


def _make_png(width: int, height: int) -> bytes:
    def chunk(tag: bytes, payload: bytes) -> bytes:
        crc = zlib.crc32(tag + payload) & 0xFFFFFFFF
        return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(b"\x00\x00\x00\x00")
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")


class CheckFigureExportTests(unittest.TestCase):
    def test_reference_font_and_css_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            svg = pathlib.Path(tmp) / "reference.svg"
            svg.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="100pt" height="50pt" '
                           'viewBox="0 0 100 50" font-family="Inter, Arial, sans-serif">'
                           '<text x="8" y="17" font-size="8">Label</text></svg>')
            self.assertFalse(cfe.check_svg(svg, 6, False, "Inter")["findings"])
            self.assertIn("svg-font-family", {v["code"] for v in cfe.check_svg(svg, 6, False)["findings"]})
        self.assertTrue(cfe.pdf_family_matches("BAAAAA+Inter-SemiBold", "Inter"))
        self.assertTrue(cfe.pdf_family_matches("AAAAAA+Arial-BoldMT", "Arial"))
        self.assertFalse(cfe.pdf_family_matches("InterDisplay-Regular", "Inter"))
        self.assertFalse(cfe.pdf_family_matches("ArialMT", "Inter"))

    def test_valid_svg_png_and_spec_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = pathlib.Path(tmp)
            svg = d / "figure.svg"
            png = d / "figure.png"
            spec = d / "figure-spec.json"
            svg.write_text(
                '<?xml version="1.0" encoding="utf-8"?>\n'
                '<svg xmlns="http://www.w3.org/2000/svg" width="89mm" height="60mm" viewBox="0 0 252.283 170.079">'
                '<g id="panel_a"><text x="10" y="20" style="font-family: Arial; font-size: 7pt">a \u22121.5 \u03bcM</text></g>'
                "</svg>\n",
                encoding="utf-8",
            )
            png.write_bytes(_make_png(2102, 1417))
            spec.write_text(json.dumps({"png_pixels": [2102, 1417]}), encoding="utf-8")
            rc = cfe.main(["--svg", str(svg), "--png", str(png), "--spec", str(spec), "--require-groups"])
            self.assertEqual(rc, 0)

    def test_detects_small_tspan_non_arial_missing_groups_and_spec_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = pathlib.Path(tmp)
            svg = d / "bad.svg"
            png = d / "bad.png"
            spec = d / "figure-spec.json"
            out = d / "report.json"
            svg.write_text(
                '<?xml version="1.0" encoding="utf-8"?>\n'
                '<svg xmlns="http://www.w3.org/2000/svg" width="89mm" height="60mm" viewBox="0 0 252.283 170.079">'
                '<text x="10" y="20" style="font-family: DejaVu Sans; font-size: 7.5px">log'
                '<tspan style="font-size: 4.5px">\u221210</tspan></text>'
                "</svg>\n",
                encoding="utf-8",
            )
            png.write_bytes(_make_png(700, 470))
            spec.write_text(json.dumps({"png_pixels": [2102, 1417]}), encoding="utf-8")
            rc = cfe.main(["--svg", str(svg), "--png", str(png), "--spec", str(spec), "--require-groups", "--json", str(out)])
            self.assertEqual(rc, 1)
            codes = {f["code"] for f in json.loads(out.read_text(encoding="utf-8"))["summary"]["findings"]}
            self.assertEqual(codes, {"min-text-pt", "svg-font-family", "svg-named-groups", "png-low-dpi", "spec-png-mismatch"})

    def test_five_to_six_pt_warns_without_hard_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = pathlib.Path(tmp)
            svg = d / "nature_55pt.svg"
            out = d / "report.json"
            svg.write_text(
                '<?xml version="1.0" encoding="utf-8"?>\n'
                '<svg xmlns="http://www.w3.org/2000/svg" width="89mm" height="60mm" viewBox="0 0 252.283 170.079">'
                '<g id="panel_a"><text x="10" y="20" style="font-family: Arial; font-size: 5.5pt">5.5 pt tick</text></g>'
                "</svg>\n",
                encoding="utf-8",
            )
            rc = cfe.main(["--svg", str(svg), "--require-groups", "--json", str(out)])
            self.assertEqual(rc, 0)
            findings = json.loads(out.read_text(encoding="utf-8"))["summary"]["findings"]
            self.assertEqual([(f["level"], f["code"]) for f in findings], [("warn", "min-text-pt-warn")])

    def test_detects_marker_shaft_protrusion_backing_overlap_and_low_embedded_dpi(self) -> None:
        import base64
        with tempfile.TemporaryDirectory() as tmp:
            d = pathlib.Path(tmp)
            bad_svg = d / "bad_arrows.svg"
            good_svg = d / "good_arrows.svg"
            lo_b64 = base64.b64encode(_make_png(80, 80)).decode("ascii")
            hi_b64 = base64.b64encode(_make_png(900, 900)).decode("ascii")
            bad_svg.write_text(
                '<?xml version="1.0" encoding="utf-8"?>\n'
                '<svg xmlns="http://www.w3.org/2000/svg" width="89mm" height="60mm" viewBox="0 0 252.283 170.079">'
                '<defs><marker id="arr_bad" viewBox="0 0 8 6" refX="7.3" refY="3" markerWidth="4.4" markerHeight="3.4" orient="auto">'
                '<path d="M 0.5 0.6 L 7.5 3 L 0.5 5.4 L 2.0 3 Z" fill="#18222d"/></marker></defs>'
                '<g id="panel_a">'
                '<text x="10" y="20" font-family="Arial" font-size="7">a</text>'
                '<line x1="20" y1="40" x2="60" y2="40" stroke="#ffffff" stroke-width="2.2"/>'
                '<line x1="20" y1="40" x2="60" y2="40" stroke="#18222d" stroke-width="1.0" marker-end="url(#arr_bad)"/>'
                f'<image x="80" y="20" width="72" height="72" href="data:image/png;base64,{lo_b64}"/>'
                "</g></svg>\n",
                encoding="utf-8",
            )
            bad_codes = {f["code"] for f in cfe.check_svg(bad_svg, 6.0, True)["findings"]}
            self.assertEqual(
                bad_codes,
                {"svg-marker-shaft-protrusion", "svg-arrow-backing-protrusion", "svg-embedded-image-low-dpi"},
            )

            good_svg.write_text(
                '<?xml version="1.0" encoding="utf-8"?>\n'
                '<svg xmlns="http://www.w3.org/2000/svg" width="89mm" height="60mm" viewBox="0 0 252.283 170.079">'
                '<defs><marker id="arr_ok" viewBox="0 0 8 6" refX="2.3" refY="3" markerWidth="4.6" markerHeight="3.6" orient="auto">'
                '<path d="M 0.5 0.5 L 7.5 3 L 0.5 5.5 L 2.1 3 Z" fill="#18222d"/></marker></defs>'
                '<g id="panel_a">'
                '<text x="10" y="20" font-family="Arial" font-size="7">a</text>'
                '<line x1="20" y1="40" x2="55.5" y2="40" stroke="#ffffff" stroke-width="2.0"/>'
                '<line x1="20" y1="40" x2="57.0" y2="40" stroke="#18222d" stroke-width="1.0" marker-end="url(#arr_ok)"/>'
                f'<image x="80" y="20" width="72" height="72" href="data:image/png;base64,{hi_b64}"/>'
                "</g></svg>\n",
                encoding="utf-8",
            )
            self.assertEqual(cfe.check_svg(good_svg, 6.0, True)["findings"], [])


if __name__ == "__main__":
    unittest.main()
