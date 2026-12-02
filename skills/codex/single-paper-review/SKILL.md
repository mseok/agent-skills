---
name: single-paper-review
description: >
  Create a detailed Korean Obsidian note about a single research paper. Explain the
  method, results and metric definitions, upload every numbered main-text figure
  with attachment_upload, and embed them in the same note with reusable figure
  and table anchors.
---

# Single Paper Review

Write a method- and results-focused summary in Markdown with YAML frontmatter and headings. Give the method more space than background. Explain metrics through their definitions and interpretation. Make figures and tables easy to cite from other notes. Peer-review recommendations about acceptance or rejection are outside this summary's scope.

## Template

Use `assets/review_template.md`. The vault's `Templates/Single Paper Review Template.md` may be used if its structure matches.

## Workflow

1. **Choose the target note.** Update a supplied `.md` file and preserve any path the user has already linked. Otherwise, name the new note after the paper. On the Mac mini, use `knowledge_revise` with `action="revise"` and `expected_sha256` for an existing note, or `action="create"` for a user note such as one in `Sources/`. On a remote host such as `messi`, use `record_create` under `Inbox/Agents/<host>/` with the required `project`.

2. **Inventory figures before writing.** Include every numbered figure (Figure 1 through N) in the main paper. Include supplementary or appendix figures only on request or when essential to understanding a method or result. Capture each whole figure as a PNG named `<paper-slug>-fig-N.png` in the local working folder. Panel crops can improve legibility but must accompany the full figure. Put all main figures together in paper order in the dedicated section.

3. **Fill in frontmatter.** Follow the Paper template in `obsidian-agent-record/references/obsidian-policy.md` for fields and order. Use the `kind/paper-review` tag and the canonical `project`. Normally include `author`, `venue`, `year` and `url`; add `doi`, `arxiv`, `code` and `aliases` when available. Omit unknown fields and the retired keys `categories` and `projects`. Keep frontmatter keys in English.

4. **Summarize the contribution.** In `TL;DR`, give the mechanism and headline result in 2–5 sentences. Under `한 줄 기여`, give 3–5 claims identifying what changed relative to prior work. Under `문제 설정`, state the task, inputs, outputs, assumptions and the point at which existing approaches fail. When space is short, favor the novel method and its design choices over background or related work.

5. **Explain the method in enough detail to guide reimplementation.** Start with the overall pipeline. For each core component, describe its inputs, outputs and purpose where possible. Give notation and shapes where they resolve ambiguity. Include the key loss, objective, sampling and inference procedures as applicable. Identify differences from prior methods in architecture, training signal and data flow. Condense an algorithm box into short steps in your own words.

6. **Define the metrics.** Include the section `지표 (수식 + 의미)`. For each key metric used in Methods or Results, give its mathematical definition, how the paper computes it, what the value means and pitfalls in its interpretation. Use `$$ ... $$` for display math and `$ ... $` for inline math. Use a single backslash in LaTeX commands. Escape literal angle brackets in prose as `\<` and `\>`.

7. **Anchor experimental claims to evidence.** State each important claim in plain language, immediately followed by its reported value and a precise figure or table reference, including the page. Use, for example, `Figure 3 (page 5)` or `Table 2 (page 6)`. For a claim that depends on a panel, cite `Figure 3b (page 5)`. Place a short same-note visual pointer beneath the claim when possible, such as `Visual: [[#Figure 3]] (focus: panels b,d)`. For complex visuals, direct readers to the anchor without repeating the full embed. Prioritize decision-relevant results in this narrative while including every main-text figure in the figure collection.

8. **Build reusable figure and table anchors.** Under `본문 그림 모음`, embed each main-text figure in paper order using the exact returned wikilink. If a figure is unavailable, list its number and reason in this section, using a Korean omission marker the checker recognizes (`누락`, `생략` or `없음`). Transcribe simple tables in Markdown and embed complex ones as images. Preserve the paper slug and source number in uploaded names, for example `<paper-slug>-fig-1.png` and `<paper-slug>-table-2.png`. Under `재사용 가능한 그림 / 표`, select only the anchors especially worth citing from another note. For each figure or table, give its source number and page, a one-line map of each panel where applicable, the conclusion it supports, and how to read the axes, legend and comparisons.

## Output

Write note prose in Korean. Preserve the paper's spelling of metric, model and dataset names. Prefer ASCII double quotation marks. Explicitly state when supplementary or appendix figures were omitted. Describe reported results without implying that code was run to verify them. The deliverable is the note with its source figures; omit PDF conversion and the creation of new schematics or diagrams.

## Vault writes and verification

- Use `obsidian_main` for attachments and notes. In Antigravity, use the MCP server `migrated-settings_obsidian_main` or `~/.local/bin/obsidian-main-mcp` when MCP tools are not directly bound. Upload each figure using `attachment_upload` with `source_path` and `operation_id`. The response supplies the exact `wikilink`, with a path such as `Attachments/<paper-slug>-fig-N--<sha12>.png`. The gateway does not create nested folders, so a guessed path such as `Attachments/<paper-slug>/fig-N.png` will break. Never write into the vault's `Attachments/` or `Notes/` folders directly. If the gateway is unavailable, as can happen in a local MacBook session, deliver the local `.md` and figure files and state their status.
- Make a second pass over every number in the note and compare it with the extracted paper text before delivery.
- Before uploading or delivering the note, run `python3 -I -B <skill folder>/scripts/check_review_note.py <note.md>`. It checks YAML field order (`title`, `created`, `updated`, `tags`), nonempty scalar fields, absence of Han characters and Japanese kana, contiguous `### Figure 1..N` entries or a missing-figure note, and attachment paths of the form `Attachments/<stem>--<sha12>.<ext>`. Open every returned `attachment_preview_paths` item with `attachment_preview` using `path`. Resolve any `attachment_not_found` before calling the note complete.

## User decisions

Before editing this skill, read [its standing decisions](references/user-decisions.md). Record new decisions in English, with their scope and exceptions. Update the existing entry when the user revises a rule.
