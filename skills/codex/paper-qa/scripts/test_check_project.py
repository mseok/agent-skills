#!/usr/bin/env python3
"""Unit tests for paper-qa/scripts/check_project.py."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from check_project import check_project


class CheckProjectTests(unittest.TestCase):
    def test_ml_conference_multifile_bib_refs_blind_and_prose(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "figs").mkdir()
            (root / "figs" / "overview.pdf").write_bytes(b"%PDF-1.4\n")
            (root / "old_draft.tex").write_text("stale file\n", encoding="utf-8")

            (root / "refs.bib").write_text(
                "@inproceedings{dup2024,\n"
                "  title = {Fast Attention},\n"
                "  author = {Smith, Alice},\n"
                "  booktitle = {Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition},\n"
                "  pages = {1--10},\n"
                "  year = {2024}\n"
                "}\n"
                "@article{dup2024,\n"
                "  title = {Other Paper},\n"
                "  author = {Bob},\n"
                "  journal = {arXiv preprint arXiv:2401.00001},\n"
                "  year = {2024}\n"
                "}\n"
                "@article{sameTitle2024,\n"
                "  title = {{Fast} Attention!},\n"
                "  author = {Smith, Alice},\n"
                "  journal = {arXiv preprint arXiv:2401.00002},\n"
                "  year = {2024}\n"
                "}\n",
                encoding="utf-8",
            )
            (root / "method.tex").write_text(
                "\\section{Method}\n"
                "\\subsection{Only Sub}\n"
                "\\begin{tabular}{lc}\n"
                "Baseline & --- \\\\\n"
                "\\end{tabular}\n"
                "\\includegraphics{overview}\n"
                "\\includegraphics{missing_plot}\n"
                "\\label{fig:unused}\n"
                "\\label{sec:dup}\n"
                "\\label{sec:dup}\n"
                "See \\ref{fig:nope} and \\citep{dup2024,missingKey}.\n"
                "\\citep{dup2024} showed this.\n"
                "Code at https://github.com/myuser/myrepo and https://anonymous.4open.science/r/anon-1234.\n"
                "It doesn't work — e.g. here.\n"
                "TODO fix this.\n",
                encoding="utf-8",
            )
            main_tex = root / "main.tex"
            main_tex.write_text(
                "\\documentclass{article}\n"
                "\\graphicspath{{figs/}}\n"
                "\\begin{document}\n"
                "% leftover comment\n"
                "\\input{method}\n"
                "\\section*{Acknowledgments}\n"
                "Thanks.\n"
                "\\bibliography{refs}\n"
                "\\end{document}\n",
                encoding="utf-8",
            )

            rep = check_project(main_tex, venue="ml-conference", blind=True)
            cats = {(f["severity"], f["category"]) for f in rep["findings"]}
            self.assertIn(("FAIL", "missing_figure"), cats)
            self.assertIn(("FAIL", "duplicate_label"), cats)
            self.assertIn(("FAIL", "undefined_ref"), cats)
            self.assertIn(("FAIL", "bib_duplicate_key"), cats)
            self.assertIn(("FAIL", "bib_duplicate_title"), cats)
            self.assertIn(("FAIL", "missing_bib_key"), cats)
            self.assertIn(("FAIL", "prose_contractions"), cats)
            self.assertIn(("FAIL", "prose_em_dash"), cats)
            self.assertIn(("FAIL", "prose_latin_abbrev"), cats)
            self.assertIn(("FAIL", "source_hygiene"), cats)
            self.assertIn(("FAIL", "blind_leak"), cats)

            self.assertIn(("WARN", "unreferenced_label"), cats)
            self.assertIn(("WARN", "unused_tex"), cats)
            self.assertIn(("WARN", "ml_section_hierarchy"), cats)
            self.assertIn(("WARN", "citet_candidate"), cats)
            self.assertIn(("WARN", "bib_conference_abbr"), cats)
            self.assertIn(("WARN", "blind_leak"), cats)

            # Table missing-value --- must NOT fire em_dash; only prose em-dash line fires.
            em_hits = [f for f in rep["findings"] if f["category"] == "prose_em_dash"]
            self.assertEqual(len(em_hits), 1)
            self.assertIn("doesn't work", em_hits[0]["search"])
            # Anonymous URL must NOT fire blind_leak; only github.com does.
            blind_fails = [f for f in rep["findings"] if f["category"] == "blind_leak" and f["severity"] == "FAIL"]
            self.assertEqual(len(blind_fails), 1)
            self.assertIn("github.com", blind_fails[0]["search"])
            self.assertEqual(len(rep["figures"]), 1)
            self.assertTrue(rep["figures"][0].endswith("overview.pdf"))

    def test_journal_profile_checks_declarations_bib_and_citations(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "refs.bib").write_text(
                "@article{smith2024,\n"
                "  title = {Clean Journal Study},\n"
                "  author = {Smith, Jane},\n"
                "  journal = {Nature},\n"
                "  year = {2024}\n"
                "}\n",
                encoding="utf-8",
            )
            main_tex = root / "paper.tex"
            main_tex.write_text(
                "\\documentclass{sn-jnl}\n"
                "\\begin{document}\n"
                "\\section{Results}\n"
                "Performance improves across all conditions\\cite{smith2024} (Extended Data Fig. 1 and Supplementary Table 1).\n"
                "Unexpected author-year \\citep{smith2024}.\n"
                "\\section*{Data availability}\n"
                "Public repository.\n"
                "\\bibliography{refs}\n"
                "\\end{document}\n",
                encoding="utf-8",
            )
            rep = check_project(main_tex, venue="journal")
            self.assertEqual(rep["counts"]["FAIL"], 0)
            warn_cats = [f["category"] for f in rep["findings"] if f["severity"] == "WARN"]
            self.assertIn("bib_journal_fields", warn_cats)
            self.assertIn("journal_citation_style", warn_cats)
            missing_decls = [f["message"] for f in rep["findings"] if f["category"] == "journal_declaration"]
            self.assertEqual(len(missing_decls), 3)  # Code, Author, Competing missing; Data present
            self.assertEqual(rep["stats"]["extended_data_refs"], ["Extended Data Fig. 1"])
            self.assertEqual(rep["stats"]["supplementary_refs"], ["Supplementary Table 1"])
            self.assertGreater(rep["stats"]["estimated_main_words"], 5)

    def test_cli_isolated_mode_and_ascii_locale_clean_pass(self):
        script = Path(__file__).resolve().with_name("check_project.py")
        env = {**os.environ, "LC_ALL": "C", "PYTHONUTF8": "0"}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "refs.bib").write_text(
                "@inproceedings{lee2025,\n"
                "  title = {Clean Scaling},\n"
                "  author = {Lee, Min},\n"
                "  booktitle = {ICML},\n"
                "  year = {2025}\n"
                "}\n",
                encoding="utf-8",
            )
            (root / "sub_a.tex").write_text("\\subsection{First}\nFirst part \\citep{lee2025}.\n", encoding="utf-8")
            (root / "sub_b.tex").write_text("\\subsection{Second}\nSecond part.\n", encoding="utf-8")
            main_tex = root / "main.tex"
            main_tex.write_text(
                "\\documentclass{article}\n"
                "\\newcommand{\\eg}{\\emph{e.g.} }\n"
                "\\newcommand{\\figbox}[1]{\\includegraphics{#1}}\n"
                "\\begin{document}\n"
                "\\section{Introduction}\n"
                "Across 10--20 trials, pre-training lowers error cleanly \\citep{lee2025}.\n"
                "\\input{sub_a}\n"
                "\\input{sub_b}\n"
                "\\bibliography{refs}\n"
                "\\end{document}\n",
                encoding="utf-8",
            )
            proc = subprocess.run(
                [sys.executable, "-I", "-B", str(script), str(main_tex), "--venue", "ml-conference", "--json"],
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

            proc_txt = subprocess.run(
                [sys.executable, "-I", "-B", str(script), str(main_tex), "--venue", "ml-conference"],
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            self.assertEqual(proc_txt.returncode, 0, proc_txt.stderr or proc_txt.stdout)
            self.assertIn("FAIL: 0 | WARN: 0", proc_txt.stdout)


if __name__ == "__main__":
    unittest.main()
