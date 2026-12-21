#!/usr/bin/env python3
"""Unit tests for proposal-qa/scripts/check_proposal.py."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from check_proposal import check_proposal


def _write_minimal_docx(path, paragraphs, media_files=None, rels=None, blip_rids=None, styles_xml="<styles/>"):
    body_xml = "".join(f"<w:p><w:r><w:t>{p}</w:t></w:r></w:p>" for p in paragraphs)
    for rid in blip_rids or []:
        body_xml += (
            f'<w:p><w:r><w:drawing><a:blip xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
            f'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" r:embed="{rid}"/>'
            f"</w:drawing></w:r></w:p>"
        )
    doc_xml = f'<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>{body_xml}</w:body></w:document>'
    rels_items = "".join(
        f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="{target}"/>'
        for rid, target in (rels or {}).items()
    )
    rels_xml = f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{rels_items}</Relationships>'
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("word/document.xml", doc_xml)
        zf.writestr("word/_rels/document.xml.rels", rels_xml)
        zf.writestr("word/styles.xml", styles_xml)
        for name, data in (media_files or {}).items():
            zf.writestr(name, data)


def _write_minimal_hwpx(path, paragraphs, bin_refs=None, bin_files=None, header_xml="<hh:head/>"):
    p_xml = "".join(f"<hp:p><hp:run><hp:t>{p}</hp:t></hp:run></hp:p>" for p in paragraphs)
    pic_xml = "".join(f'<hp:pic><hc:img binaryItemIDRef="{ref}"/></hp:pic>' for ref in (bin_refs or []))
    sec_xml = (
        '<hs:sec xmlns:hs="http://www.hancom.co.kr/hwpml/2011/section" '
        'xmlns:hp="http://www.hancom.co.kr/hwpml/2011/paragraph" '
        f'xmlns:hc="http://www.hancom.co.kr/hwpml/2011/core">{p_xml}{pic_xml}</hs:sec>'
    )
    manifest_items = "".join(
        f'<opf:item id="{Path(name).stem}" href="{name}" media-type="image/png"/>'
        for name in (bin_files or {})
    )
    hpf_xml = f'<opf:package xmlns:opf="http://www.idpf.org/2007/opf"><opf:manifest>{manifest_items}</opf:manifest></opf:package>'
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("Contents/section0.xml", sec_xml)
        zf.writestr("Contents/content.hpf", hpf_xml)
        zf.writestr("Contents/header.xml", header_xml)
        for name, data in (bin_files or {}).items():
            zf.writestr(name, data)


class CheckProposalTests(unittest.TestCase):
    def test_docx_media_resolution_anchors_markers_and_layout_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "source.docx"
            cand = root / "proposal_제출본.docx"
            _write_minimal_docx(
                src,
                ["Aim 2 targets 12 assays within 6 months."],
                media_files={"word/media/fig1.png": b"PNG", "word/media/logo.png": b"LOGO"},
                rels={"rId1": "media/fig1.png"},
                blip_rids=["rId1", "rId1"],
                styles_xml="<styles v='1'/>",
            )
            _write_minimal_docx(
                cand,
                ["Aim 2 targets 8 assays within 6 months (확인 필요)."],
                media_files={"word/media/fig1.png": b"PNG", "word/media/logo.png": b"LOGO"},
                rels={"rId1": "media/fig1.png", "rId2": "media/missing.png"},
                blip_rids=["rId1", "rId1", "rId2"],
                styles_xml="<styles v='2'/>",
            )
            rep = check_proposal(cand, source_path=src, protect_phrases=["Aim 2"])
            cats = {(f["severity"], f["category"]) for f in rep["findings"]}
            self.assertIn(("FAIL", "draft_marker"), cats)
            self.assertIn(("FAIL", "broken_media_ref"), cats)
            self.assertIn(("WARN", "premature_final_name"), cats)
            self.assertIn(("WARN", "anchor_number_diff"), cats)
            self.assertIn(("WARN", "template_layout_drift"), cats)
            self.assertEqual(rep["media"]["image_placements"], 3)
            self.assertEqual(rep["media"]["distinct_referenced_media"], 1)
            self.assertEqual(rep["media"]["raw_media_files"], 2)

    def test_hwpx_valid_and_broken_binary_items(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "base.hwpx"
            cand = root / "작업본.hwpx"
            _write_minimal_hwpx(
                src,
                ["1차년도 목표는 후보 10종 검증이다."],
                bin_refs=["fig1"],
                bin_files={"BinData/fig1.png": b"PNG"},
            )
            _write_minimal_hwpx(
                cand,
                ["1차년도 목표는 후보 10종 검증이다."],
                bin_refs=["fig1", "missing_img"],
                bin_files={"BinData/fig1.png": b"PNG"},
            )
            rep = check_proposal(cand, source_path=src, protect_phrases=["1차년도"])
            self.assertEqual(rep["counts"]["FAIL"], 1)
            self.assertEqual(rep["findings"][0]["category"], "broken_media_ref")
            self.assertEqual(rep["counts"]["WARN"], 0)
            self.assertEqual(rep["media"]["distinct_referenced_media"], 1)

    def test_cli_isolated_ascii_clean_pass(self):
        script = Path(__file__).resolve().with_name("check_proposal.py")
        env = {**os.environ, "LC_ALL": "C", "PYTHONUTF8": "0"}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "src.txt"
            rev = root / "rev.txt"
            src.write_text("Aim 1 evaluates 30 compounds over 3 repeats.\n", encoding="utf-8")
            rev.write_text("Aim 1 tests 30 compounds across 3 independent repeats.\n", encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, "-I", "-B", str(script), str(rev), "--source", str(src), "--protect", "Aim 1", "--json"],
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["counts"]["FAIL"], 0)
            self.assertEqual(payload["counts"]["WARN"], 0)


if __name__ == "__main__":
    unittest.main()
