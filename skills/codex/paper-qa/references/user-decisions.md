# Pre-submission paper QA

## Scope and workflow

- `paper-qa` is a dedicated read-only pre-submission QA skill separate from `paper-writing`, covering both `journal` (`nature-family` and general scientific journals) and `ml-conference` venues through distinct venue checklists (`references/journal-qa.md` and `references/ml-conference-qa.md`).
- Deterministic project-wide checks live in `scripts/check_project.py`, which recursively expands multi-file LaTeX projects, parses `.bib` files and imports `paper-writing/scripts/check_prose.py` directly without duplicating prose regexes.
- Semantic rule review runs in batches of at most 5 rules per pass (parallel when subagents are available) so rules are not skipped in one overloaded pass, and every `FAIL` or `WARN` item carries a verbatim Ctrl+F searchable quote from the manuscript.
- Visual/layout verification inspects rendered pages of the compiled PDF (main body and Appendix/Extended Data/SI) and original `\includegraphics` figure files directly; when no compiled PDF is available, Phase 4 is reported as `NOT RUN` rather than inferred from `.tex`.
- Keep QA reports high-signal and deduplicated: never inflate unsupplied sections or omitted files into `FAIL`/`WARN` (list them once under `NOT IN SCOPE / NOT RUN`), list each observed defect once rather than repeating it across phase sections, and omit generic checklist advice unrelated to the supplied manuscript.
- Reference authenticity, publication status and citation-support verification delegate to the separate `reference-verification` skill.
