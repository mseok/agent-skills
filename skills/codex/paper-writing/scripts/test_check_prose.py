#!/usr/bin/env python3
"""Unit tests for paper-writing/scripts/check_prose.py."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from check_prose import check


class CheckProseTests(unittest.TestCase):
    def test_latex_comments_display_math_and_layout_args_do_not_false_positive(self):
        draft = (
            "\\section{Results}\n"
            "% author note: 저자 확인 필요 (99.9%) and TBD marker\n"
            "DNA and RNA duplexes bind ATP in 3D space with 94.7\\% specificity \\citep{smith2024}.\n"
            "\\includegraphics[width=0.95\\textwidth]{fig1.pdf}\n"
            "\\vspace{-2.5mm}\n"
            "\\begin{tabular}{p{4.2cm}rr}\n"
            "\\[\n"
            "  \\mathcal{L}_{\\mathrm{KL}} = \\sum_{i=1}^{100} x_i\n"
            "\\]\n"
        )
        notes = "specificity = 94.7%"
        rep = check(draft, notes=notes, section="results")
        self.assertEqual(rep["report_register"], [])
        self.assertEqual(rep["non_english"], [])
        self.assertEqual(rep["untraced_numbers"], [])
        self.assertEqual(rep["undefined_acronyms"], [])

    def test_markdown_percentages_stay_intact(self):
        draft = (
            "Informed search improved attainment from 60.0% to 94.7% across 30 benchmarks, "
            "with SNR 0--20~dB, reductions of 33\\%--36\\%, step size 1e-5, and gain at $-5$~dB.\n"
        )
        notes = "attainment: 60.0% -> 94.7% across 30 benchmarks; SNR 0-20 dB; 33% to 36%; lr=1e-5; -5 dB"
        rep = check(draft, notes=notes, section="results")
        self.assertEqual(rep["untraced_numbers"], [])
        self.assertEqual(rep["sentences"]["count"], 1)

    def test_cjk_kana_and_hangul_detected_as_non_english(self):
        rep_kanji = check("The model generalizes across 漢字 cohorts.\n")
        self.assertEqual(len(rep_kanji["non_english"]), 1)
        rep_kana = check("The model generalizes across テスト cohorts.\n")
        self.assertEqual(len(rep_kana["non_english"]), 1)
        rep_hangul = check("The model generalizes across 실험 cohorts.\n")
        self.assertEqual(len(rep_hangul["non_english"]), 1)

    def test_acronym_allowlist_and_undefined_detection(self):
        rep = check("Complex VIII and Complex XII bind DNA, RNA and ATP in 2D and 3D views of QWERTY.\n")
        self.assertEqual(rep["undefined_acronyms"], ["QWERTY"])

    def test_results_trailing_figure_pointer_and_equivalence_and_slop_flags(self):
        draft = (
            "Informed search halved the evaluations required to hit the target (Fig. 2a).\n\n"
            "Informed search (Fig. 2b) is comparable to the baseline and not merely faster, but cleaner.\n"
        )
        rep = check(draft, section="results")
        self.assertEqual(len(rep["review_layout"]), 1)
        self.assertEqual(rep["review_layout"][0]["line"], 1)
        self.assertIn("(Fig. 2a).", rep["review_layout"][0]["match"])
        self.assertTrue(any("comparable to" in h["match"].lower() for h in rep["review_in_context"]))
        self.assertTrue(any("not merely" in h["match"].lower() for h in rep["generic"]))

        rep_methods = check(draft, section="methods")
        self.assertEqual(rep_methods["review_layout"], [])

    def test_cli_runs_under_ascii_locale(self):
        script = Path(__file__).resolve().with_name("check_prose.py")
        env = {**os.environ, "LC_ALL": "C", "PYTHONUTF8": "0"}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            draft_path = root / "draft.tex"
            notes_path = root / "notes.md"
            draft_path.write_text(
                "% 한글 주석 88.8%\nDNA binding reached 91.2\\% accuracy across 30 targets.\n",
                encoding="utf-8",
            )
            notes_path.write_text("91.2% accuracy on 30 targets\n", encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, "-B", str(script), str(draft_path), "--notes", str(notes_path), "--json"],
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["untraced_numbers"], [])

    def test_contractions_detected_without_possessive_or_math_false_positives(self):
        draft = (
            "Smith's model and the baseline model's loss satisfy $f'(x) = x'$ and cannot diverge.\n"
            "In LaTeX quotes, `exact' and ``clean'' stay valid, as does He's initialization.\n"
            "Quoted titles like ``Don't Stop\nPretraining'' \\citep{g2020}, “We're Done” and \"It's Fine\" pass.\n"
            "However, it's clear that we're seeing a drop because Schr\\\"odinger's loss doesn't converge and M\\\"uller's won't recover.\n"
        )
        rep = check(draft)
        matches = [h["match"].lower() for h in rep["contractions"]]
        self.assertEqual(matches, ["it's", "we're", "doesn't", "won't"])
        self.assertTrue(all(h["line"] == 5 for h in rep["contractions"]))

    def test_em_dash_detected_without_range_table_or_notes_false_positives(self):
        draft = (
            "Across 10--20 trials (50–500 steps) on pre-training and train--test splits at -5 dB:\n"
            "| Method | Score | Missing |\n"
            "|---|---|---|\n"
            "| Ours | 91.2 | --- |\n"
            "\\begin{tabular}{lcc}\n"
            "Baseline & 81.2 & --- \\\\\n"
            "Ours & -- & 90.1 \\\\\n"
            "Note & Prose --- inside table --- still caught \\\\\n"
            "\\end{tabular}\n"
            "---\n"
            "\\hline\n"
            "\\midrule\n"
            "% comment with --- and — ignored\n"
            "The encoder — unlike baselines — scales well.\n"
            "This choice---though simple---reduces variance.\n"
            "The ablation -- shown in Table 1 -- confirms the effect.\n"
            "\n"
            "---\n"
            "Notes to author\n"
            "- Internal note — with em-dash ignored.\n"
        )
        rep = check(draft)
        lines = [h["line"] for h in rep["em_dash"]]
        self.assertEqual(lines, [8, 8, 14, 14, 15, 15, 16, 16])

    def test_latin_abbrev_valid_vs_malformed(self):
        clean = (
            "Several cues, e.g., color and shape, matter, i.e., local geometry helps.\n"
            "Styled forms (\\emph{e.g.}, cropping and \\textit{i.e.}, scaling) and IE, as a task, pass.\n"
            "The direct bandgap Eg. stays constant while Ie, measured at 300 K, declines.\n"
        )
        self.assertEqual(check(clean)["latin_abbrev"], [])

        malformed = (
            "Several cues, e.g. color and i.e. shape, fail.\n"
            "Also eg, missing periods, ie, missing periods, and \\emph{e.g.} missing comma fail.\n"
            "And e.g.\\ explicit space without comma fails.\n"
        )
        rep = check(malformed)
        self.assertEqual([h["line"] for h in rep["latin_abbrev"]], [1, 1, 2, 2, 2, 3])

        uk_valid = "British style uses e.g. this and i.e. that without a trailing comma.\n"
        self.assertEqual(check(uk_valid, spelling="uk")["latin_abbrev"], [])
        uk_bad = "British style still rejects eg, ie. and e.g, when periods are missing.\n"
        self.assertEqual(len(check(uk_bad, spelling="uk")["latin_abbrev"]), 3)

    def test_uncited_common_belief_vs_cited(self):
        draft = (
            "It is widely believed that larger batches always improve transfer.\n"
            "It is commonly assumed that noise is isotropic \\citep{smith2024}.\n"
            "It is generally accepted that normalization stabilizes training [1, 2].\n"
            "Prior work noted this \\citep{old2020}. It is broadly held that depth alone suffices.\n"
        )
        rep = check(draft)
        belief_hits = [h for h in rep["review_in_context"] if "(uncited?)" in h["match"]]
        self.assertEqual([(h["line"], h["match"]) for h in belief_hits], [
            (1, "widely believed (uncited?)"),
            (4, "broadly held (uncited?)"),
        ])

    def test_citation_spacing_in_review_layout(self):
        draft = (
            "Valid forms include space \\citep{a2024}, tie~\\citep{b2024}, parens (\\citep{c2024}),\n"
            "\\citet{d2024} at line start, and brackets [\\citep{e2024}].\n"
            "Invalid forms include missing\\citep{f2024} and attached\\citet{g2024}.\n"
            "Nature superscripts attach\\cite{h2024} without space.\n"
        )
        rep_nature = check(draft, venue="nature-family")
        self.assertEqual([h["line"] for h in rep_nature["review_layout"]], [3, 3])
        self.assertTrue(any("missing\\citep{f2024}" in h["match"] for h in rep_nature["review_layout"]))
        self.assertTrue(any("attached\\citet{g2024}" in h["match"] for h in rep_nature["review_layout"]))

        rep_ml = check(draft, venue="ml-conference")
        self.assertEqual([h["line"] for h in rep_ml["review_layout"]], [3, 3, 4])
        self.assertTrue(any("attach\\cite{h2024}" in h["match"] for h in rep_ml["review_layout"]))

    def test_venue_profiles_run_in_label_and_section_hierarchy(self):
        draft = (
            "\\section{Method}\n"
            "\\paragraph{Encoder.} We encode inputs with a single block.\n"
            "**Decoder.** We decode outputs directly.\n"
            "\\subsection{Only Sub}\n"
            "\\subsubsection{Too Deep}\n"
            "\\section{Experiments}\n"
            "\\subsection{Setup}\n"
            "First subsection prose.\n"
            "\\subsection{Results}\n"
            "Second subsection prose.\n"
        )
        rep_nature = check(draft, venue="nature-family")
        self.assertEqual([h["line"] for h in rep_nature["review_layout"]], [2, 3])

        rep_default = check(draft)
        self.assertEqual([h["line"] for h in rep_default["review_layout"]], [2, 3])

        rep_ml = check(draft, venue="ml-conference")
        self.assertEqual([h["line"] for h in rep_ml["review_layout"]], [4, 5])
        self.assertTrue(any("lone \\subsection" in h["match"] for h in rep_ml["review_layout"]))
        self.assertTrue(any("\\subsubsection" in h["match"] for h in rep_ml["review_layout"]))

        md_draft = (
            "# Paper Title\n"
            "## Method\n"
            "### Only Subsection\n"
            "#### Deep Heading\n"
            "## Experiments\n"
            "### Setup\n"
            "### Main Results\n"
        )
        rep_md_ml = check(md_draft, venue="ml-conference")
        self.assertEqual([h["line"] for h in rep_md_ml["review_layout"]], [3, 4])
        self.assertTrue(any("lone subsection" in h["match"] for h in rep_md_ml["review_layout"]))
        self.assertTrue(any("subsubsection heading" in h["match"] for h in rep_md_ml["review_layout"]))
        self.assertEqual(check(md_draft, venue="nature-family")["review_layout"], [])

    def test_cli_exit_codes_for_new_hard_fails_and_venue_flag(self):
        script = Path(__file__).resolve().with_name("check_prose.py")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bad_draft = root / "bad.tex"
            bad_draft.write_text("It doesn't scale — e.g. on long sequences.\n", encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, "-B", str(script), str(bad_draft), "--venue", "ml-conference", "--json"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            self.assertEqual(proc.returncode, 1)
            payload = json.loads(proc.stdout)
            self.assertEqual(len(payload["contractions"]), 1)
            self.assertEqual(len(payload["em_dash"]), 1)
            self.assertEqual(len(payload["latin_abbrev"]), 1)

            good_ml = root / "good_ml.tex"
            good_ml.write_text(
                "\\section{Method}\n\\paragraph{Setup.} Inputs pass cleanly \\citep{a2024}.\n",
                encoding="utf-8",
            )
            proc_ok = subprocess.run(
                [sys.executable, "-B", str(script), str(good_ml), "--venue", "ml-conference", "--json"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            self.assertEqual(proc_ok.returncode, 0, proc_ok.stderr or proc_ok.stdout)
            self.assertEqual(json.loads(proc_ok.stdout)["review_layout"], [])


if __name__ == "__main__":
    unittest.main()
