# Institutional Korean proposal & budget QA checklist

Read-only QA checklist for Korean government or multi-institution proposals, progress reports, admin forms and budget sheets (HWP, HWPX, DOCX, Google Docs). Used in Phase 4 and Phase 5 of `proposal-qa`.

## 1. Scope ledger and read-only protection

- **Assigning source check.** Classify every changed region by the source request that assigns it (memo, role table, call field). Flag any edit inside a non-assigned/read-only section as `FAIL`. Polishing text previously added in a read-only section does not make that section assigned; list such regions separately and ask once whether to keep them.
- **Connective sentences.** Flag unrequested background, connective or bridging sentences inside an assigned field that lack an assigning source.
- **Original preservation.** Verify edits ran on a distinctly named copy (`작업본`), leaving the user's original and any `작성중` file untouched, and verify every filled cell or sentence maps to its source file and page/cell in the ledger.

## 2. Template and package integrity

- **Zero layout drift.** Verify filled text uses the form's body style (black, upright), never guide/example style. Flag any unapproved change to font, row height, column width, page break, margins or page orientation as `FAIL`.
- **Native objects and untouched members.** Verify source tables, pictures and heading paragraphs stayed native objects (never re-typed as pipe text) and untouched HWPX/DOCX ZIP members remained byte-identical.
- **Table completeness and indicators.** Verify no table cell was left silently blank (missing-source cells must stay visibly marked and listed in open decisions). For performance-indicator rows, verify each states one plain metric, target and one-line rationale, with pass criteria and measurement details in the measurement-method cell.
- **Applicant voice and estimates.** Verify planned work is stated prospectively in the applicant institution's voice, completed-verification claims are backed by evidence, and request/plan cells (budget, personnel months, targets) carry labeled estimates capped by the call's limits with cap sources recorded.

## 3. Budget arithmetic and cross-surface sync

- **Formula and cap audit.** Verify calculator formulas were preserved (flag any silent replacement of an entered value with a formula, or vice versa). Recalculate totals, indirect cost bases, allowance caps and unpaid-labor fields against the call's rules; explicitly mark any unconfirmed rule rather than assuming it.
- **Cross-surface numerical sync.** Confirm every budget number matches identically across the calculation sheet, exported workbook, proposal HWP/DOCX, portal input draft and collaborator cover emails.

## 4. Native page-by-page render QA

- **Full-page reading, never thumbnails.** Export PDF from a copy using native Hancom or HWP Local Editor (or DOCX-to-PDF), render every page and read every changed paragraph back in full. Structural ZIP/XML validation never substitutes for layout QA.
- **Visual defect scan.** Flag sentences split awkwardly across bullets, clipped table edges, overlapping or missing glyphs, misplaced captions, broken figure embeds and page-budget overruns.
- **Blocked native export fallback.** Never automate Hancom while the user's documents are open and never launch a helper that triggers a macOS permission prompt. If native render is blocked, open line 1 of the report with `"not visually verified"`, name the layer checked, deliver a viewable render (HWP Local Editor tab or Quick Look page 1 + text extract) and ask once whether the user will close Hancom or export manually.

## 5. Portal and handoff checklist

- Verify submission packages and cover emails contain **only** items on the recipient's checklist, each tied to its call page, FAQ or message (explanations stay in the chat reply).
- For portal entry, verify values come from the final approved sheet only, every field is read back before submit, and no field is zeroed by guess. Never mark a draft containing any open marker as `제출본` or `최종본`.
