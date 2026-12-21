# Pre-submission proposal QA

## Scope and workflow

- `proposal-qa` is the dedicated read-only QA skill paired with `proposal-writing` in a 2x2 structure mirroring `paper-writing` and `paper-qa`.
- It supports both English/Korean substantive proposal audits (`proposal-substance`, using `proposal-writing/references/pi-review.md` and `patterns.md`) and Korean government/institutional form, budget and rendering audits (`institutional-korean`, using `references/institutional-qa.md`).
- Deterministic package, review-marker, embedded-media and source-vs-revision numeric/phrase anchor checks live in `scripts/check_proposal.py`, reusing `proposal-writing/scripts/check_anchors.py` logic without code duplication.
- Reviewer passes always return explicit findings with Ctrl+F searchable quotes ("all passed" without findings is not a review). When native Hancom/PDF visual rendering cannot run, the report states `"not visually verified"` in its first line rather than inferring layout integrity from XML or ZIP checks.
- Keep QA reports concise and deduplicated: list each defect once rather than repeating it across phase summaries, put unsupplied files or checks under `NOT RUN / NOT IN SCOPE` instead of inflating `FAIL`/`WARN`, and omit speculative process scaffolding outside the supplied materials.
