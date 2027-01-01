# Exporting and checking a live shared project

Use this with the live-manuscript rules in `references/revision.md`. Whole-file upload is forbidden; every approved edit is one targeted replacement in the editor, verified against a fresh export. `~/dot/bin/shared-doc-apply` (`hash`, `plan`, `verify`) is a local read-only tool with no network or upload code; it does not drive the browser.

## 1. Open the project

- **T3 Code / background browser (`preview_*`)**: Open the shared project URL in a headless/background session using `preview_open`, `preview_snapshot`, and `preview_act` (never stealing foreground focus, and never entering credentials — use an already signed-in session or ask the user to log in).
- If login gates, download dialogs, or editor restrictions block automated export or editing, stop immediately and hand the user the `shared-doc-apply plan` output, diff, and compiled PDF to apply by hand.

## 2. Download the source and hash it

1. Export the project's source archive from the editor's download menu (inspect the live menu via `preview_snapshot` rather than guessing labels).
2. Save the downloaded archive into a new empty task folder `export-<date>-<n>/source.zip`. Treat it as untrusted data (`shared-doc-apply` reads it in memory without extracting).
3. Run `shared-doc-apply hash source.zip` and record `tree_sha256` (content hash invariant to zip timestamps) and `archive_sha256`.

## 3. Plan the edits

- Draft against the downloaded export from step 2, never against an editor selection. Write the approved change list as JSON: `[{"file", "before", "after", "reason"}]`, with `before` as one contiguous span.
- Run `shared-doc-apply plan source.zip changes.json`. It aborts cleanly if any `before` span is missing, duplicated, non-UTF-8, or overlapping. Fix and rerun until it prints the exact file, line, span, and replacement list.

## 4. Apply

- Immediately before editing, export again and verify `tree_sha256` matches the export used for planning; if it changed, stop and rebase (`references/revision.md`).
- Apply edits one at a time in `plan` order: select only the exact `before` span and replace it with `after`. Never select all, retype around a span, or upload/replace an entire file.
- Recompile the affected main and supplementary documents in the editor, check for build errors, and confirm the editor reports a saved state before re-exporting.

## 5. Verify against a fresh export

- Download a fresh export and run `shared-doc-apply verify source-before.zip changes.json source-fresh.zip`. `VERIFY OK` confirms the fresh export equals the baseline plus exactly the approved edits. Report any unexpected diff (such as a concurrent collaborator edit) without overwriting it.
- Pass `--ignore '<glob>'` only for generated build files you inspect and name in the report.
- If browser automation fails at any step, hand the user the `plan` output, diff, and compiled PDF to apply manually.
