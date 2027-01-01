---
name: paper-qa
description: Run an exhaustive pre-submission QA audit on a manuscript project (multi-file LaTeX, BibTeX, figures and compiled PDF) for either journal papers (Nature-family and general scientific journals) or ML conference submissions (NeurIPS, ICML, ICLR, CVPR). Combines deterministic project-wide static checks, focused semantic rule review (optionally sharded in parallel for large multi-file manuscripts), page-by-page PDF visual inspection, original figure checks and handoff to reference-verification, producing a read-only Ctrl+F searchable FAIL/WARN report. Not for drafting or revising prose (paper-writing), grant or R&D proposals (proposal-writing, proposal-qa), creating figures (nature-figure, concept-figure) or simulating editorial desk screening.
---

# Pre-submission paper QA

Inspect a complete manuscript project right before submission and surface concrete defects before reviewers or editorial desks see them.

## Core rules

- **Read-only by default.** Never modify `.tex`, `.bib`, figure files or live Overleaf projects during QA. Deliver the report and apply fixes only after the author approves them (following `paper-writing/references/revision.md` for live manuscripts).
- **Exhaustive, no sampling.** Check every included `.tex` file, every `.bib` entry, every figure and every compiled PDF page (including Appendix, Extended Data and Supplementary Information). Never report "top 3 issues" and skip the rest.
- **Ctrl+F searchable locators.** Every `FAIL` and `WARN` must include an exact verbatim quote from the manuscript (`Search: "..."`) alongside file/page location. Line numbers alone are not sufficient because edits shift them.
- **Focused semantic review (shard optionally on large manuscripts).** Cover all checklist dimensions in `references/journal-qa.md` or `references/ml-conference-qa.md`. A single focused pass is fine for standard papers; split into parallel thematic batches (e.g., captions/numbers, citations, claims, Appendix/SI) when auditing large multi-file manuscripts (> ~15 pages or > 10 `.tex` files).
- **Never fabricate visual checks or inflate unsupplied scope.** If no compiled PDF or figure folder was supplied, or the input is a partial excerpt rather than a complete manuscript, do **not** report unsupplied sections (e.g., Abstract, Related Work, Conclusion) or unsupplied binary assets as `FAIL` or `WARN`. Record unsupplied inputs once under `NOT IN SCOPE / NOT RUN`.
- **High-signal, deduplicated report.** List each defect once under Action Items (never repeat the same findings across separate Phase 2/Phase 3 sections). Omit generic checklist reminders unrelated to the supplied manuscript (for example, VLM failure cases on a non-VLM paper), arbitrary `PASS` totals, and process scaffolding.

## Venue profiles

Choose the profile explicitly before starting; official target-venue instructions always override defaults.

| Venue profile | Checklist | Typical targets |
|---|---|---|
| `journal` | `references/journal-qa.md` | Nature-family journals, Science/Cell-family and general scientific journals |
| `ml-conference` | `references/ml-conference-qa.md` | NeurIPS, ICML, ICLR, CVPR, ACL/EMNLP and arXiv preprints |

Before editing this skill itself, read `references/user-decisions.md`.

## Workflow

### Phase 1: Scope, venue profile and compiled PDF

1. Locate the project root, the root `.tex` file containing `\begin{document}` (or main manuscript files), referenced `.bib` files and the compiled PDF.
2. Confirm the venue profile (`journal` or `ml-conference`) and submission stage (`double-blind`, `camera-ready`, `journal-initial`, `journal-revision` or `arxiv`), plus any venue-specific word, page, display-item or reference limits supplied by the author.
3. Verify the compiled PDF exists and is newer than the `.tex` sources. If it is missing or stale and `pdflatex`/`latexmk` is installed locally, compile it (including `bibtex`/`biber`); if compilation fails, stop and report the build error. If no local TeX toolchain is installed (for example, an Overleaf project), ask for or use the exported compiled PDF, or record Phase 4 as `NOT RUN`.

### Phase 2: Deterministic project-wide static audit

Run the stdlib project checker on the root `.tex` file (recursively expanding `\input`/`\include` and reusing `paper-writing/scripts/check_prose.py`):

```bash
python3 -I <skill folder>/scripts/check_project.py ROOT_TEX \
  --venue journal|ml-conference \
  [--pdf PAPER.pdf] [--spelling us|uk] [--blind] [--json]
```

This checks across the entire project:
- cross-references (undefined `\ref`/`\eqref`/`\cref`, duplicate `\label`, unreferenced display/section labels) and missing `\includegraphics` files (resolving `\graphicspath`);
- universal prose hygiene per file (`contractions`, prose `em_dash` excluding table cells and ranges, `latin_abbrev`, `report_register`, `british_spelling`, uncited common-belief claims) plus cross-file section hierarchy;
- source hygiene (active `\commentstrue`, `TODO`/`TBD`/`\todo`/`\fixme`, leftover `%` comments, unused `.tex` files, and with `--blind`, non-anonymous URLs, acknowledgments and PDF metadata);
- BibTeX static hygiene (duplicate keys, duplicate normalized titles, missing cited keys, arXiv-only entries, and venue-specific BibTeX field conventions);
- venue diagnostics (`ml-conference`: sentence-start `\citep` heuristic, PDF page count; `journal`: estimated main-text word count, citation count, required declaration headings, Extended Data/SI counts).

Save the output to `<scratch>/phase2_static.json` (or `.md`) before starting Phase 3.

### Phase 3: Semantic rule review

Read `references/journal-qa.md` or `references/ml-conference-qa.md` and audit all four semantic areas below. On standard manuscripts, run a single unified semantic pass; for large multi-file manuscripts (> ~15 pages or > 10 `.tex` files), optionally split these four areas into parallel subagent passes (never nest subagents):

1. **Captions & numerical sync**: every figure/table caption is proofread to main-text standards; numbers, units and method names match between main text, tables, captions and Appendix/Extended Data/SI.
2. **Citation grammar & venue style**: for `ml-conference`, verify every `\citet` vs. `\citep` usage and chronological multi-citation order; for `journal`, verify venue citation style (numbered superscripts vs. author-year) and main-text vs. Methods citation separation.
3. **Claims, scope & narrative alignment**: Abstract, Introduction, Results and Conclusion/Discussion agree on claim strength and scope; Conclusion goes beyond paraphrasing the Abstract; no uncited consensus claims or overclaims; failure cases and grounded limitations match venue expectations.
4. **Appendix/SI & submission compliance**: Appendix/SI sections have substantive prose (no bare figure/table dumps); required venue statements (or `--blind` anonymization and LLM-disclosure policy) are complete and consistent.

Record findings (`FAIL`/`WARN` with verbatim `Search: "..."` strings).

### Phase 4: Compiled PDF page-by-page visual inspection & original figures

Run this phase whenever a compiled PDF (or original figure files) is available:

1. Render **every page** of the compiled PDF (main body, references, Extended Data and Appendix/SI) to PNG images with `pdftoppm -png -r 150 PAPER.pdf <scratch>/page` (check total pages with `pdfinfo`), and inspect every rendered page image via `read_file`.
2. Using the resolved figure list from Phase 2, open and inspect **original figure files** directly (not only shrunken PDF thumbnails) for print-size font legibility, clipping, overlapping labels, panel letter agreement (`a, b, c`) and caption match.
3. Apply the visual/layout items in `references/journal-qa.md` or `references/ml-conference-qa.md` (for example, widow lines/paragraphs, exact page-limit fit and sparse Appendix pages for `ml-conference`; print-size multi-panel legibility, Extended Data limits and clean table/caption pairing for `journal`).

Record findings with page numbers and verbatim nearby search strings in `<scratch>/phase4_visual.md`.

### Phase 5: Reference verification gate

Invoke the separate `reference-verification` skill (full mode by default; metadata-only only if explicitly requested) on the actual manuscript and `.bib` files (including supplied SI) to verify real existence, arXiv-to-published status, official metadata and claim support. **Avoid duplicate runs:** if `reference-verification` already cleared the exact current `.tex` and `.bib` hashes at the end of `paper-writing` with no intervening substantive or citation edits, cite that clearance (file hashes and unresolved items, if any) instead of re-running a duplicate full audit. Do not duplicate web bibliography lookups inside `paper-qa`.

### Phase 6: Merge into `PAPER_QA_REPORT.md`

Merge Phases 2–5 into one concise, deduplicated report (in the user's requested language, or English by default) without re-running checks:

1. **Disclaimer**: one sentence stating automated/LLM checks require author verification and no manuscript files were modified.
2. **Summary**: `FAIL` and `WARN` counts, venue profile, submission stage, checked file paths, and a single `NOT IN SCOPE / NOT RUN` list for unsupplied PDFs, assets or external reference checks.
3. **Action items (single source of truth)**: grouped into **Must Fix (`FAIL`)** and **Should Fix (`WARN`)**, listing each defect **once** with `Location`, verbatim `Search: "..."` and a one-line fix. Omit speculative "Nice to Have" boilerplate and do not duplicate the same defects again in per-phase sections.
4. **Visual / Reference gate status**: only when Phase 4 or Phase 5 actually ran, summarize unique findings not already in Action Items; otherwise leave them in the `NOT RUN` block.
