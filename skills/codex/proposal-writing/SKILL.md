---
name: proposal-writing
description: Plan, draft, polish or revise English and Korean research proposals, joint R&D plans, progress reports, assigned institutional sections and budget sheets across DOCX, HWP, HWPX and Google Docs (연구과제 기획, 산학 공동연구 제안서, 연구계획서·한글/HWPX 작성, 문단 윤문·진단, 교수님 수정본 반영). Anticipates and preserves PI decisions, handles passage-only prose drafting/polishing/diagnosis, protects non-assigned institutional sections via a scope ledger and delegates HWP/HWPX file mechanics to hwp-agent-edit. Use proposal-qa for read-only pre-submission, revision-fidelity, budget and rendered-page QA; not for journal or conference manuscripts (paper-writing).
---

# Proposal writing

Write, revise or polish English and Korean research proposals across DOCX, HWP, HWPX and Google Docs. Follow the author's stage: for discussion, comparison or passage-only prose work, stay within that scope; for full writing or revision, deliver **one self-contained proposal file** in the requested format or sponsor template (editable DOCX by default; HWP/HWPX via `hwp-agent-edit` when a Korean institutional template governs).

## Guides

Read `references/user-decisions.md` before editing this skill. Load only the guides the current task needs:

| Task | Guide |
|---|---|
| First-principles PI decision patterns | `references/cases.md` |
| PI decision questions & revision-fidelity methodology | `references/pi-review.md` |
| Korean & English paragraph drafting, polishing, diagnosis & anchor check | `references/prose.md` · `references/patterns.md` · `scripts/check_anchors.py` |
| Korean government/institutional forms (HWP/HWPX/DOCX/Google Docs), scope ledgers & budgets | `references/institutional-forms.md` (+ `hwp-agent-edit` for HWP/HWPX) |
| Read-only pre-submission, revision-fidelity, budget & rendered-page QA | the `proposal-qa` skill ([source](../proposal-qa/SKILL.md)) |
| Research papers (Nature-family journals, ML conferences) | the `paper-writing` skill ([source](../paper-writing/SKILL.md)) |

## Choose the operating mode

- **Passage-only prose (EN or KO):** if the author asks to draft a paragraph from notes, polish wording, diagnose without rewriting, or check wording fidelity against a source passage, go directly to `references/prose.md` and `references/patterns.md` (plus `scripts/check_anchors.py`). Do not expand into full-proposal planning or file assembly.
- **Fixed Korean institutional form (HWP, HWPX, DOCX, Google Docs):** read `references/institutional-forms.md` first. Establish the assigned-section scope ledger (non-assigned sections are read-only), edit on a copy, preserve template styles/native objects, delegate HWP/HWPX XML/file mechanics to `hwp-agent-edit`, and follow the budget and collaborator-message rules alongside the prose standards in `references/prose.md`.
- **Full proposal or joint R&D plan (EN or KO):** follow the end-to-end planning, argument, operational backward-planning and illustrated composition workflow below, using `references/prose.md` for narrative quality and `references/institutional-forms.md` whenever a fixed institutional template or budget sheet applies.

## Decide what the draft must preserve

- **New proposal.** Derive the choices a PI would need to make from the evidence and practical constraints before writing prose (`references/pi-review.md`, `references/cases.md`). For each pivotal choice, work out what fails if it is left open and which observation or deadline would change the course of the study. Supply a defensible proposed decision wherever the evidence allows. Keep proposals distinct from partner commitments.
- **Revision or integration.** When incorporating a PI's revision, start with that version. Use older documents for missing visuals or style only after comparing their contents. Extract decisions from the changes, tables, comments, figures and captions before editing. Preserve the specified methods, timing, owners, conditions and strength of commitment. A more cautious or cheaper alternative belongs in a separate recommendation unless adopted. Never silently substitute it.
- **Comparison or test.** Identify the reference, candidate and requested scope. A faithful revision and an independently developed first draft are different tests; follow the corresponding procedure in `references/pi-review.md`.

## Reconstruct the brief before asking

- Start with the actual call, sponsor email, meeting notes or transcript. Check the latest replies, project channel and attachments for changes. Identify who will decide what, the requested output format (DOCX, HWP/HWPX, Google Docs), dates, budget, staffing and any format limits. Keep the sponsor's request, the PI's proposed revision, the author's decisions and the signed terms distinct. Flag a consequential conflict at the point it affects the plan.
- Find the closest prior proposal the author actually wrote. Read its argument, tables and captions. Use its voice, level of detail and progression. Source every claim from the current project's files; for a deck, follow a promising slide back to the underlying comparison, sample, denominator and evaluation conditions. Identify what was measured, predicted, sent for testing or reproduced. Apply `benchmark-comparison` when reporting benchmark performance.
- Recover the newest approved scope from the conversation. Preserve corrections and deferred choices. Ask only about decisions that alter design, ownership or delivery and cannot be settled from available material. During discussion, lead with a specific recommendation, the evidence and what choosing it would change. Communication and submission are separate actions.

## Build the argument from the hardest decision

1. **Purpose and scope.** Name the broader problem, the decision the proposed capability should enable, and a tractable first demonstration. Where several use cases remain eligible, define how and when the partners will select one. Avoid promising to validate every example.
2. **Why existing work falls short.** Find the closest existing approach and a concrete case where it leaves the decision unresolved. Check relevant primary sources before making a novelty claim. For a substantive prior-art or feasibility audit, read the closest work's Methods, supplement and evaluation, not only abstracts.
3. **What the preliminary result teaches.** For each pivotal result, ask what two explanations could still fit it and which observation would separate them. Use that gap to motivate a specific method, comparator or experiment. Explain which next action would change.
4. **Test the contribution.** Compare with current practice on the same eligible cases and resource budget. Separate proxy performance from the actual endpoint. Specify the comparison unit, denominator, controls and independence of repeats where relevant.
5. **Handle failure.** Pick the most plausible misleading success or negative result. Describe how to tell measurement failure from a wrong hypothesis and how each outcome changes the next round. State what is collected from the partner and how it will change the ranking, hypothesis or design.

## Work backward from the promised result

- For each consequential handoff, name the producer, recipient, contents, acceptance criterion and decision enabled. Check the recipient's actual capacity and lead time. Distinguish who advises, executes and jointly approves. Include an early subset when it can unblock a long downstream test.
- Work back through repeat testing, failed first attempts, procurement, access, approvals and staff time. Separate pilot start, first delivery and final acceptance. Where disclosure matters, reconcile data readiness, ownership, filing prerequisites and public presentation. Flag dates that depend on external approval.
- Give each pivotal aim a measurable outcome derived from preliminary variation, a comparator, capacity or the use case. If the threshold is open, propose how and when to fix it. Distinguish an achieved value, a proposed target and an agreed obligation; never promote an example threshold or optional assay to a commitment.
- Check that the proposed evidence can actually meet the decision rule (independent units, subgroups, shared capacity, repeats and time). Apply these planning defaults only to genuinely open decisions; preserve existing fixed criteria unless evidence or a controlling instruction changes them.

## Compose the complete proposal

- **Visual inventory first.** Inventory figures across the source proposal, revised versions, slides and research files before drafting so text-only revisions never drop artwork. Match each visual to a claim, source and placement. Create missing visuals with `nature-figure`, `concept-figure` or appropriate drawing tools; design for printed column width, keep labels legible, identify design/proposed schematics clearly, and never simulate results or leave placeholder text instead of artwork.
- **Draft and refine prose.** Write the connected argument in one pass following the sponsor/institutional template (or, for a free-form joint plan: purpose and unmet need, aims and success criteria, preliminary evidence, research methods grouped by aim, responsibilities and schedule, use of results and references). Apply `references/prose.md` and `references/patterns.md` for English and Korean wording, and run `scripts/check_anchors.py` when checking revisions.
- **Build in the target format.** Embed all artwork offline so the file opens standalone.
  - **DOCX:** use native tables and embedded images, verifying image relationships inside the package.
  - **HWP / HWPX:** follow `references/institutional-forms.md` and invoke `hwp-agent-edit` on a copy (copy native tables, pictures and styles; never re-type tables as pipe text; never automate Hancom while the user's documents are open).
  - **Google Docs:** edit on a copy with tracked changes or a color-marked diff.
- **Call out and reconcile.** Call out every figure in prose with a numbered caption explaining comparison, observation and relevance (identifying measured, predicted and proposed elements). Reconcile figure labels, units, denominators, references, partner roles, dates, budgets and the abstract with the final text. Keep working notes and unresolved administrative items out of the proposal body.

## Self-check and QA handoff

- Before handing over any substantial draft, revision or institutional submission, run the read-only **`proposal-qa`** skill (`../proposal-qa/SKILL.md`) to audit PI decision fidelity, numeric/phrase anchors, assigned-section scope and template integrity, budget cross-surface sync, and full-page native rendered output (PDF / Hancom / HWP Local Editor).
- Name institutional working files `작업본` (draft) until the author approves; never label a file with open markers as `제출본` or `최종본`. Return one link to the delivered proposal and state any check that could not be completed.
