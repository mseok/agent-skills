---
name: proposal-qa
description: Run an exhaustive read-only pre-submission or revision QA audit on English or Korean research proposals, joint R&D plans, HWP/HWPX/DOCX institutional forms, progress reports and budget sheets (제안서 검수, 교수님 수정본 대조, HWPX 렌더링·양식·예산 QA). Audits PI decision fidelity, source-vs-revision wording and numeric anchors, assigned-section scope and template integrity, budget arithmetic and cross-surface sync, page-by-page native Hancom/PDF visual rendering and portal checklists, producing a Ctrl+F searchable FAIL/WARN report. Not for drafting or editing proposals (proposal-writing) or journal/conference papers (paper-writing, paper-qa).
---

# Pre-submission proposal QA

Inspect a completed or revised proposal package before submission or collaborator handoff and surface substantive, structural, budget and visual defects.

## Core rules

- **Read-only by default.** Never overwrite source files, `작성중` drafts, institutional templates or live shared docs during QA. Report findings with exact locators and apply fixes only after author approval (via `proposal-writing`).
- **Ctrl+F searchable locators.** Every `FAIL` and `WARN` must carry a verbatim search string (`Search: "..."`) alongside file, section, page or cell location.
- **Findings-only rigor.** `"All passed"` without an explicit verification breakdown is not a review. Pass user-recorded corrections and any scope ledger to reviewer passes. Never infer scientific completeness from page count, a clean render or topic presence.
- **Honest render status.** Never claim a file is visually verified without inspecting rendered pages in full (not thumbnails). If native rendering (Hancom / PDF export) is unavailable or blocked, state `"not visually verified"` in the first line, name the layer that was checked, and mark Phase 5 as `NOT RUN`.
- **Focused semantic review (shard optionally on large proposals).** Cover PI decision fidelity, prose/modality, and cross-section reconciliation thoroughly; a single focused pass is fine for standard proposals, while parallel thematic batches are optional for large multi-section packages.
- **High-signal, deduplicated report.** List each observed defect once under Action Items (do not repeat the same findings again across Phase 2/3/4 recaps), never inflate unsupplied files or out-of-scope sections into `FAIL`/`WARN` (list them once under `NOT RUN / NOT IN SCOPE`), and omit invented process scaffolding or speculative suggestions outside the supplied materials.
- **Naming guard.** Never call a draft with open review markers submission-ready (`제출본`/`최종본`).

## QA modes

Select one or both profiles (a Korean government proposal that also undergoes PI review uses both):

| Mode | Checklist / reference | Applies to |
|---|---|---|
| `proposal-substance` | `../proposal-writing/references/pi-review.md` · `../proposal-writing/references/patterns.md` | English or Korean grant & joint R&D proposals, PI revision audits, independent-drafting tests |
| `institutional-korean` | `references/institutional-qa.md` | Korean government/multi-institution templates (HWP/HWPX/DOCX/Google Docs), assigned-section ledgers, budgets, Hancom render & portal submission |

Before editing this skill itself, read `references/user-decisions.md`.

## Workflow

### Phase 1: Scope, governing source and submission checklist

1. Identify the candidate file (DOCX, HWP, HWPX, PDF, Google Docs export or text), governing source or PI revision, scope ledger (if multi-institution), budget workbook and sponsor/call checklist.
2. Confirm which QA mode(s) apply (`proposal-substance`, `institutional-korean` or both) and whether the check is a **revision-fidelity audit** or an **independent first-draft audit** (`../proposal-writing/references/pi-review.md`).

### Phase 2: Deterministic static, package and anchor audit

Run the stdlib proposal checker (handles `.docx`, `.hwpx`, `.txt`, `.md`, importing numeric/phrase anchor diffing from `proposal-writing/scripts/check_anchors.py`):

```bash
python3 -I <skill folder>/scripts/check_proposal.py CANDIDATE \
  [--source GOVERNING_SOURCE] [--protect 'Aim 2'] [--json]
```

This checks deterministically:
- leftover draft/review markers (`TODO`, `TBD`, `XXX`, `(?)`, `[AUTHOR`, `[CITE`, `확인 필요`, `작성 예정`, `기입 예정`, `추후 기입`) and premature `제출본`/`최종본` naming;
- DOCX/HWPX package integrity: broken embedded image relationships (`<a:blip r:embed>` vs `word/media/*` in DOCX, distinct referenced images vs raw media count; `BinData/*` references in HWPX);
- when `--source` is provided: literal numeric and `--protect` phrase count diffs, plus (for ZIP packages) which template members changed versus stayed byte-identical.

Save output to `<scratch>/phase2_static.json`.

### Phase 3: PI decision & prose fidelity audit (`proposal-substance`)

Audit the three semantic areas below (in one focused pass for standard proposals, or split into parallel passes for large multi-section packages):
1. **Consequential PI decision table (`../proposal-writing/references/pi-review.md`)**: compare source vs. candidate in both directions across text, methods, figures, captions, role tables and schedules. Ask whether two teams reading each text would do different work, pick different candidates, accept different evidence or disclose at different times. Classify each row (`Preserved`, `Authorized change`, `Missing`, `Weakened`, `Strengthened`, `Contradicted`, `Unsupported`).
2. **Claim-by-claim prose & modality audit (`../proposal-writing/references/patterns.md`)**: check actor, action, recipient, timing, unit, comparator, negation, qualifier drift, prospective vs. evidenced tense, Korean particle roles (`을/를` vs. `(으)로`) and incidental software jargon.
3. **Cross-section reconciliation**: reconcile figure labels, units, denominators, references, partner roles, dates and the abstract against the main body.

### Phase 4: Institutional scope, template & budget audit (`institutional-korean`)

When a Korean government/institutional template or budget applies, execute `references/institutional-qa.md`:
- verify every changed region against the assigned-section scope ledger (zero unapproved edits in read-only sections; untouched package members byte-identical);
- verify zero unapproved layout/font/style/table drift and no silent blank cells;
- audit budget arithmetic, formula preservation, call caps and cross-surface numerical consistency (sheet, workbook, document, portal values, cover emails);
- verify portal checklist completeness (only required items in packages/cover emails, each mapped to its call page/FAQ/message).

### Phase 5: Page-by-page native visual render QA

- **HWP / HWPX:** inspect rendered pages exported from a copy via HWP Local Editor (`hwp-agent-edit`, using T3 Code `preview_*` + `review.mjs`) or native Hancom (**never script native Hancom while the user's documents are open**, and never launch a helper that raises a permission prompt). If visual rendering is unavailable or blocked, state `"not visually verified"` in line 1, deliver a viewable fallback render (HWP Local Editor tab or Quick Look page 1 + text extract) and ask once whether the user will close Hancom or export manually.
- **DOCX / PDF:** render every page to PNG (`pdftoppm -png -r 150 FILE.pdf <scratch>/page`) and inspect every page in full via `read_file`.
- Check every page against the figure inventory, legibility, caption placement, clipped table edges, overlapping glyphs, bullet splits, margins, citations and missing glyphs; read every changed paragraph back in full from the rendered output, not thumbnails.

### Phase 6: Merge into `PROPOSAL_QA_REPORT.md`

Merge Phases 2–5 into one concise, deduplicated report:
1. **Render status & disclaimer**: if Phase 5 did not run natively, open line 1 with `"not visually verified"` and name the checked layer; note read-only status in one sentence.
2. **Summary**: `FAIL` / `WARN` counts, checked files (and SHA-256 when real binary files were supplied), open markers, and one `NOT RUN / NOT IN SCOPE` list.
3. **Must Fix (`FAIL`) / Should Fix (`WARN`) / Open Decisions**: list each defect **once** with `Location`, verbatim `Search: "..."` and operational consequence.
4. **PI Decision Matrix (when `proposal-substance` ran)**: one compact 4-column table summarizing source-vs-candidate decisions without re-narrating Phase 2–4 defects.
