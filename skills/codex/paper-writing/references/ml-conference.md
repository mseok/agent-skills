# ML conference drafting conventions

Drafting-time structure, citation and Appendix prose rules for ML conference submissions (NeurIPS, ICML, ICLR, CVPR and similar venues). Apply these alongside `SKILL.md` and the core section guides; official venue instructions always take precedence. Full-project BibTeX cleanup, PDF visual layout (page limits, widow lines, Appendix pagination/ToC) and submission-portal sync live in the separate `paper-qa` skill.

## Structure

- **Related Work.** Place Related Work right before the Conclusion by default so motivation flows directly from Introduction into Method; place it after Introduction only when readers genuinely need that background first. Keep it concise (typically 2–3 paragraphs, at most 4) and open each topic with `\paragraph{}` rather than a `\subsection`.
- **Conclusion.** Title the section "Conclusion" or "Conclusion and Discussion". Go beyond paraphrasing the abstract: briefly restate what was established, then add implications, interpretation or grounded forward-looking discussion.
- **Section hierarchy.** Avoid `\subsubsection` (and equivalent depth-3 Markdown headings) and never leave a lone `\subsection` inside a `\section` (merge it or add a sibling). Use consistent sentence case for `\paragraph{}` titles (capitalize only the first word).
- **Failure cases.** Include qualitative failure cases in the main body (if space allows) or Appendix whenever relevant, especially for VLM, VQA, generative or qualitative-analysis papers, applying the case-analysis standards in `results.md`.

## Citations

- **`\citet` versus `\citep`.** Use `\citet{key}` when the citation is a grammatical sentence component (`\citet{smith2024} show that ...`) and `\citep{key}` when it is parenthetical (`... as shown previously \citep{smith2024}`). Quick test: if removing the citation leaves the sentence grammatically intact, use `\citep`; otherwise use `\citet`.
- **Spacing and ordering.** Always leave whitespace (` ` or `~`) before citations (`word~\citep{key}`, `word~\cite{key}`), and order multiple citations chronologically (`A et al., 2023; B et al., 2025`).

## Appendix prose

- Title the section "Appendix" rather than "Supplementary Materials". Apply main-text prose standards equally, give every section/subsection explanatory prose (no standalone figure/table dumps), and keep Appendix references, terms and numbers synced with the main text.

## Unchanged core rules

- Keep `methods.md` tense (present for definitions/properties, past for experiments), `No fixed template` (no rigid paragraph line-count or reference-count quotas), and all evidence-rigor rules unchanged.
