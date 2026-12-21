# ML conference pre-submission QA checklist

Pre-submission checklist for ML/CV conference submissions (NeurIPS, ICML, ICLR, CVPR and similar venues) and arXiv releases. Official venue rules always take precedence.

## 1. Submission-stage gates

- **Double-blind review (`--blind`).** Verify complete anonymization across `.tex`, figures and PDF metadata: no author names or affiliations, no identifying acknowledgments or grant numbers, no personal GitHub/institutional URLs (use anonymous repositories if needed), no self-identifying "our prior work [X]" phrasing, and clean PDF `Author`/`Creator` metadata.
- **Page limit (conference submission).** Main text fits the venue page limit cleanly (neither overflowing by one line nor leaving an awkward half-empty final main-text page). arXiv versions need not fill an exact limit.
- **Required conference extras.** Confirm venue-required **Limitations**, **Broader Impact / Ethics**, **Reproducibility** or **Paper Checklist** sections are complete, and confirm compliance with the venue's **LLM-use disclosure policy**.
- **Portal sync and source cleanup.** Keep OpenReview and arXiv plain-text abstracts synchronized with the final PDF, stripping raw LaTeX commands (`\citet{}`, `\emph{}`, custom macros) and checking math symbols and links. Before submission or public arXiv upload, disable author comment macros (`\commentsfalse`), strip internal `%` comments and remove outdated or unused `.tex`, `.bib` and figure files. Note the accepted venue in the arXiv comments field after acceptance.

## 2. Structure and prose compliance

- **Related Work and Conclusion.** Confirm Related Work sits before Conclusion by default (2–4 paragraphs using `\paragraph{}`), Conclusion (or "Conclusion and Discussion") adds implications rather than paraphrasing the abstract, and no `\subsubsection` or lone `\subsection` appears.
- **Failure cases and captions.** Confirm qualitative failure cases appear (main text or Appendix) for VLM, VQA, generative or qualitative work; proofread every figure/table caption and confirm numbers, units and method names match across main text, tables and Appendix.

## 3. Citations and BibTeX (ML conference style)

- **`\citet` vs. `\citep`.** Audit every citation in context: removing `\citep` leaves the sentence grammatically intact; removing `\citet` breaks it. Flag sentence-start `\citep` and missing whitespace before `\cite`/`\citep`/`\citet`.
- **Ordering and links.** Check chronological ordering in multi-citations (`A et al., 2023; B et al., 2025`) and readable, non-garish link colors where template styling permits.
- **BibTeX hygiene.** Flag duplicate keys, duplicate titles, missing cited keys and arXiv entries that now have a published venue version (verified in Phase 5 via `reference-verification`). Check consistent 4-letter conference abbreviations (`CVPR`, `ICML`, `NeurIPS`, `ICLR`), `@inproceedings` for conferences / `@article` for arXiv, and clean omission of noisy page/volume/publisher fields when matching ML conference bibliography conventions.

## 4. Appendix and compiled PDF visual QA

- **Appendix parity and navigation.** Title the section "Appendix", apply main-text prose standards, ensure every section/subsection has explanatory prose (no standalone figure/table dumps, merge 1–3 line fragments), and add an Appendix table of contents (`\minitoc` or `\hyperref` list) if the Appendix exceeds 5 pages.
- **Every page visual inspection.** Render and inspect every page of the compiled PDF (main body and Appendix):
  - **Widow lines and widow paragraphs:** flag 1–3 word final paragraph lines and single-line spills onto the next column or page (`\usepackage{microtype}` helps).
  - **Float placement and whitespace:** check that figures/tables sit near the text describing them and have no large awkward vertical gaps or cramped captions.
  - **Sparse Appendix pages:** flag pages containing a single small figure or table beside large empty whitespace (combine, resize or add prose); recommend `\newpage` at Appendix section boundaries only when the preceding page is at least half full.
- **Original figure files.** Inspect original files from `\includegraphics` directly for legible font sizes at 1-column / 2-column print width, sharp vector plots and exact caption-figure consistency.
