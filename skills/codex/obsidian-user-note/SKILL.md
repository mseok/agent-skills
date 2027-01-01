---
name: obsidian-user-note
description: Write or revise Obsidian notes the user explicitly requests to read and edit, including concept explanations in Concepts and their own prose or meeting notes in Writing. Preserve detailed context, research necessary gaps and add substantive academic wikilinks. Agent work records belong to obsidian-agent-record; research question reports and comparable experiments use their dedicated skills. Ordinary chat explanations do not trigger a save.
---

# Obsidian user notes: Concepts and Writing

Use this skill **only** when the user explicitly asks to create, draft, revise, organize, or add concept links to a user-facing note (`Concepts/` or `Writing/`), regardless of whether the request arrives via Chat, Codex, or Antigravity. Ordinary chat explanations do not authorize a vault write; agent records and research milestones belong to `obsidian-agent-record`, `research-workflow`, and `experiment-ledger`.

Read the [Obsidian vault policy](../obsidian-agent-record/references/obsidian-policy.md) once per task — it holds all folder, metadata, writing, and permission rules (SSOT). Do not quiz the user before writing unless the topic itself is genuinely ambiguous; gather context and deliver a complete, readable draft.

## Routing: `Concepts/` vs `Writing/`

- **`Concepts/<title>.md`**: reusable definitions, mechanisms, equations, and background explanations (`kind/concept`, verified abbreviation aliases, no `writer` or `reviewed`).
- **`Writing/<title>.md`**: the user's essays, reflections, meeting records, and personal synthesis (`note_draft_create` sets `writer` and `reviewed: false`; only the user ticks `reviewed`; revise living documents in place unless versioned copies are requested; never archive `Writing/` notes unprompted).
- An explicit user destination wins. For mixed requests, keep personal narrative in `Writing/` and substantial reusable background in `Concepts/`, linked bidirectionally. For requested relocations, use `knowledge_revise(action: "move")`, preserve creation date/authorship, repair inbound links, and revise in a separate step.

## Content & link standards

- **Preserve full substance:** Retain detailed user context, reasoning, alternatives, and attributed meeting ideas ("facts only" means accuracy, not summarizing away substance). Keep one coherent piece in a single note without arbitrary length caps.
- **Research gaps & verify citations:** Proactively fill undefined terms or missing mechanisms from primary sources (placing substantial background in linked `Concepts/` notes). Cite factual claims only from passages actually read, noting section/page/figure/paragraph (or `Abstract` if only the abstract was read), separating paper observations from author hypotheses and synthesis. Keep detailed audits and all agent bookkeeping (hosts, chat IDs, hashes, local paths, unsolicited follow-up lists) out of the note.
- **Substantive concept links:** Link core scientific and technical concepts at first substantive mention as `[[concept]]` (preferring existing vault titles/hubs and `[[target|abbreviation]]` for verified abbreviations; unresolved links are fine for substantive concepts without saturating ordinary nouns). Keep distinct concepts separate (`[[tau protein]]` vs `[[tau pathology]]`), never nest or self-link, and preserve existing text on link-only passes.

## Workflow (`obsidian_main`)

1. **Search vault context:** Run bounded `knowledge_search` (and `knowledge_read` as needed) via `obsidian_main` across `Concepts/`, `Writing/`, `Notes/`, and `Inbox/Agents/` so terminology, spellings, and `[[wikilinks]]` align with existing notes and project hubs.
2. **Draft:** Open with a 2–3 sentence core definition or takeaway in Korean with English technical terms (or English if requested), following policy §6 (no Hanja/kana, avoid em dashes, no filler contrasts, no empty template banners).
3. **Save via the right tool:**
   - **`Concepts/`**: `knowledge_revise(action: "create", path: "Concepts/<title>.md")` with full Markdown and frontmatter (`title`, `created`, `updated`, `tags: [kind/concept, ...]`, `aliases`), `reason`, journal `source_refs` (kept out of note body), and a fresh `operation_id`. For updates, read current `sha256` first and use `knowledge_revise(action: "revise")`.
   - **`Writing/` (new)**: `note_draft_create` with `title` (no date prefix or `--hash`), `body` (no frontmatter), `tags` (1–16 canonical tags), optional canonical `project`, optional `attachment_ids`, and fresh `operation_id` (`>= 8` chars). **Omit `source_refs`** on `note_draft_create` (it appends an internal provenance footer). If a long draft hits tool input limits, create the opening passage, read its `sha256`, and immediately `knowledge_revise(action: "revise")` the full text at the same path without reporting intermediate completion.
   - **`Writing/` (existing)**: read current `sha256` with `knowledge_read` and update in place via `knowledge_revise(action: "revise")` (`note_draft_create` never overwrites).
4. **Verify & report:** Read back the saved note and report the saved collection and title concisely.

## User decisions

Before editing this skill, read [its standing decisions](references/user-decisions.md). Record new decisions in English, with their scope and exceptions. Update the existing entry when the user revises a rule.
