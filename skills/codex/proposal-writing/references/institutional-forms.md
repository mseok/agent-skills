# Institutional forms, HWP/HWPX mechanics and budgets

Use this guide inside `proposal-writing` whenever the deliverable is a Korean government or multi-institution proposal, progress report, admin form or budget sheet in HWP, HWPX, DOCX or Google Docs. These documents follow fixed templates and are judged by non-expert reviewers; the recurring failures are unrequested edits outside assigned sections, template drift, wrong budget arithmetic and false "done" claims on rendering.

## 1. Scope ledger first

Before editing, write a scope ledger in the task state and show it:
- governing source file and version (fetch the exact attachment named by the user, not an email body);
- sections or fields assigned to the user (**all other institutions' sections and fields are strictly read-only**);
- forbidden changes (template layout, fonts, numbering, official tables, non-assigned text);
- call format rules (page budget, font, spacing), recipients and deadline;
- owner decisions still open (title, personnel, budget lines, KPIs, schedule).

Keep visible review markers for open decisions; never fill them from memory. Classify every changed region by the source request that assigns it (memo, role table, call field). Polishing text previously added in a read-only section does not make that section assigned.

## 2. Edit on a copy

- Work on a distinctly named copy; keep the user's original and any `작성중` file untouched. Organize `source/`, `draft/` and `qa/` folders with a source index (file, status, SHA-256).
- Change only the assigned sections. Keep existing nonempty text, comments and memos; put variants or alternatives in a separate file or a color-marked review copy, never in the main draft.
- Follow the prior phase or template numbering; propose a new section rather than inserting it unasked.
- Fill or flag every table cell: leave no blank cell silently; a cell without a source stays blank or gets a visible marker and an entry in the open-decision list. Every filled cell or sentence records its source file and page/cell in the ledger.
- Write for a non-expert reviewer: define terms on first use, one claim per sentence, no internal project jargon, no English where the template uses Korean, and respect the page budget before polishing. Use `references/prose.md` and `references/patterns.md` for paragraph drafting and Korean polishing.
- Speak as the applicant institution prospectively for planned work; reserve completed-verification claims for documented work. Request/plan cells (budget requests, personnel months, targets) take labeled estimates capped by the call's limits rather than staying blank, with the label and cap source recorded in the ledger and reply.
- A performance-indicator row states one plain metric, its target and a one-line rationale; pass criteria and measurement details go in the measurement-method cell. Change-request memos follow the recipient's format (`page / figure / current text -> new text`) in full sentences.
- Place references under the subsection that uses them, in the template's style.

## 3. File mechanics (HWP, HWPX, DOCX, Google Docs)

- **HWP / HWPX:** use the `hwp-agent-edit` skill for file mechanics and the native Hancom render rule (**never automate Hancom while the user's documents are open**; export PDF from a copy; structural ZIP/XML checks are never layout checks).
- **DOCX and Google Docs:** edit on a copy with tracked changes or a color-marked diff.
- **Native object preservation:** copy source tables, pictures and heading paragraphs as native objects with their styles, never re-typed as pipe text. Filled text uses the form's body style (black, upright), never guide/example style. Keep untouched package members byte-identical. Revert or get explicit approval for any repair/conversion that changes layout properties (font, row height, columns, page break, orientation).
- **Python runtime for document scripts:** use the project's `.venv`, the Codex runtime Python listed in `~/.codex/host-context.md` (`openpyxl`, `python-docx`, `pypdf`, `lxml`), or `uv run --with openpyxl,python-docx` when no project interpreter is designated (system and Homebrew `python3` lack `openpyxl`).

## 4. Budget sheets and collaborator messages

- **Budget sheets:** use the calculator's own formulas and the call's rules (indirect cost base, allowance caps, unpaid-labor fields). Never silently replace an entered value with a formula without listing it. Show the arithmetic in the reply and mark any unconfirmed rule explicitly. Never state a portal procedure as fact without the FAQ or screen that says so. After any budget change, update or flag every surface carrying the number (sheet, exported workbook, document, portal values, draft emails) in the same turn.
- **Collaborator messages:** notes to co-institutions, administrators or professors go through `message-as-user` (plain text, user's register, sent only with per-message approval, attaching the exact verified file version). Submission packages and cover emails contain only items on the recipient's checklist, naming the call page/FAQ/message requiring each; explanations stay in the chat reply.
- **Before delivery:** run `proposal-qa` (`institutional-korean` mode) for full-page native rendering QA and checklist verification. Name working drafts `작업본`, never `제출본` or `최종본` while markers remain.
