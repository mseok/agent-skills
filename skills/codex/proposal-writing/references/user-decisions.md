# Proposal writing decisions

## Architecture and scope

- Pair `proposal-writing` with read-only `proposal-qa` in a 2x2 structure mirroring `paper-writing` and `paper-qa`. `proposal-writing` covers both English and Korean research proposals, joint R&D plans, progress reports, assigned institutional sections and budget sheets across DOCX, HWP, HWPX and Google Docs (delegating HWP/HWPX binary mechanics to `hwp-agent-edit`), and absorbs passage-only prose drafting, polishing, diagnosis and literal anchor verification (`references/prose.md`, `references/patterns.md`, `scripts/check_anchors.py`).

## Planning, delivery and PI decisions

- Deliver one complete proposal document with all illustrations embedded in the body alongside captions, tables and references (or inside the governing institutional template when one applies). Apply the same rule when testing the proposal skill. Keep layout restrained and give scientific images priority over text-heavy diagrams.
- For a new research proposal, reconstruct the project's primary context before drafting: recover the discussion, primary materials and closest prior proposal, develop the scientific plan with the author when discussion is requested, then draft the whole proposal together. Continue from decisions already made.
- Anticipate the PI's key decisions in the first draft. Develop the scientific rationale, technical depth, partner responsibilities, practical constraints, measurable acceptance criteria, feedback cycle and sequence of protection and disclosure where relevant. When integrating a PI's revision, preserve those decisions even while tightening prose or changing the layout.
- Evaluate the skill on the substance of the resulting proposal. Compare consequential decisions and methodological detail with the PI's revision where available. Passing document and figure checks alone is insufficient.
- Preserve the distinction between the long-term objective and the first demonstration. Keep collaborator-dependent choices open until agreed. Never encode real project specifics, collaborator quotes or private partner details into skill files; express recurring PI reasoning as domain-agnostic first principles (`references/cases.md`) and source all project specifics from the current project's records.

## Prose and terminology

- Use the same drafting, polishing and review workflow for Korean and English research proposals, keeping examples in the language whose phrasing they illustrate.
- For STEM and drug-discovery proposals, use the field's terms for the actual measurement, comparison or decision. Software terms are appropriate when implementation is material to the work.
- Support inspection without rewriting (`Diagnose only`), so an author can revise a paragraph personally and return for a source comparison.
