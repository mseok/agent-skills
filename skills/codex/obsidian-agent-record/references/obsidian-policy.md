# Obsidian vault policy

This file is the single source of the rules for the user's Obsidian vault. Skills (`research-workflow`, `experiment-ledger`, `obsidian-agent-record`, `obsidian-user-note`, `html-research-deck`) carry only their procedures and point here. The vault's own `AGENTS.md` is a short map that points here. The gateway enforces the permissions in section 2. Change a rule here, not in a copy; read this file once per task and reuse it.

## 1. The vault and the only way in

- The canonical vault is `/Volumes/ExternalSSD/Obsidian/kepano-obsidian-main` on **`macmini-4-16`** (the Obsidian gateway host). Other devices (such as `macmini-6-32`) receive local Obsidian Sync mirrors; never read, edit, move or delete vault files directly on any host, and never run Git in the vault (Git is a `macmini-4-16` backup job that only commits and pushes). The old iCloud copy is not a vault.
- Every agent read and write goes through the `obsidian_main` MCP server connected to the `macmini-4-16` gateway (the single writer). When an execution context blocks MCP tools (e.g., Antigravity `swarm` workers), use a coordinator-staged read-only snapshot in `scratch/` or `~/.local/bin/obsidian-main-mcp` over stdio if installed on the host. When citing Obsidian notes in chat replies, cite the vault-relative path returned by `obsidian_main` (do not read the local Sync folder directly just to construct filesystem links). `un note`, `un push`, `codex_note_commit`, `obsidian_branch_publish.py` and remote vault checkouts are retired.
- The authenticated token fixes the host (`local` is `macmini-4-16`; `macmini-6-32`, `messi` and `runpod-hub` connect as remote registered hosts). Never pass or infer a host.

## 2. Permissions (enforced by the gateway)

| Host | Read | Write |
|---|---|---|
| All registered hosts | the whole vault except hidden folders | Within assigned scopes, `knowledge_revise` can create, revise, move, delete and undelete any visible `.md`, `.base` or `.canvas` note. Drafts, uploads, research capture and same-host record creation and append remain available. |
| ChatGPT OAuth connector | People, Slides, Concepts, Writing, Notes, Inbox/Agents and the approved root documents | Drafts, own records and shared question reports |

- Every revision checks the expected SHA and keeps the exact prior content for 30 days (`history`, `read_revision`, `restore`). On `revision_conflict`, reread and redo only that note; never force.
- `delete` retains content, record rows and an outside-vault copy (`undelete` with `deletion_id` restores it); pass `replacement` when another note takes over content so question-report links follow. Question reports are never deleted. `move` preserves identity and history but does not rewrite inbound links — repair them in the same change.
- `created` is never changed once set; `record_id`, `operation_id`, `host`, `agent` and `writer` are gateway-managed and never edited by hand.
- Bulk edits (> ~20 notes) require showing count, exceptions and examples for user approval first, applied via one script writing a restore list. Live edits to notes the user is actively writing still require explicit user request.
- Attachments travel as raw HTTPS bytes through `attachment_upload` from a small approved file, never as base64 or MCP JSON; embed a figure once.

## 3. Folders

| Place | Holds | Written by |
|---|---|---|
| root | `HOME.md`, `AGENTS.md`, `People.md` and one project overview note per project (`<project>.md`, `kind/project-hub`, holding Bases views by `project` / `project/*`) | the user; registered agents on request and per the overview-note rule below |
| `CAREER.md` (root) and `Career/` | The career dashboard tracks `Career/Company/` and `Career/PostDoc/` separately from the `Writing/` research view in `HOME.md`. All `Career/` notes carry `project: PostDoc`. | the user |
| `Writing/` | the user's essays, reflections, meeting records and personal synthesis; revise living documents in place rather than versioned duplicates unless asked | `note_draft_create` on explicit request; `knowledge_revise(revise)` on explicit update |
| `Concepts/` | reusable definitions, mechanisms and background explanations | `knowledge_revise(create)` on explicit request |
| `People/` | one note per person (`kind/person`), indexed by `People.md` | on explicit request |
| `Study/` | study notes per book/course: hub note + chapter/section notes (`kind/study`) from Study template; no `writer` or `reviewed` | on explicit request |
| `Slides/` | `YYYY-MM-DD Title.pdf` and spoken script `YYYY-MM-DD Title.md` | `html-research-deck` on request |
| `Inbox/Agents/<host>/` | agent records and question reports for later agent retrieval | the gateway chooses the path |
| `Notes/` | older research notes | the user; agents revise only on request |
| `Sources/` | papers, clippings and external material | the user |
| `Archive/` | frozen history, imported old records, and user-selected archived notes under `Archive/Writing/` | nobody unless the user asks (only the user decides which `Writing/` notes move to `Archive/Writing/`) |
| `Attachments/` | figures and files registered by the gateway | `attachment_upload` |
| `Templates/` | one template per note type and `Bases/Research.base` | agents on request |
| `Excalidraw/` | drawings | the user |

Folders separate purpose and lifecycle, never topic (topics live in tags and links). Create a new top-level folder only on user request. Large data, checkpoints, logs, environments and caches never go into the vault. Do not create empty notes just to resolve links.

When a note is written with a `project` value that has no root overview note, create `<project>.md` from `Templates/Project Template.md` in the same task (replacing `{{title}}` and `{{date}}`) and add its link to the project overview line in `HOME.md` if the host's gateway scope permits root notes; if the host's token lacks root-note scope, state in the reply that the overview note is missing.

## 4. Which note, if any

| Situation | What to do |
|---|---|
| meaningful hypothesis, implementation, result interpretation, adopted decision or change of direction in research | `research-workflow`: update the question report |
| separately comparable terminal result | `experiment-ledger`: one evidence record per run, batch, sweep or screening round |
| other reusable agent outcome or an explicitly requested revision of an agent record | `obsidian-agent-record`: `record_create` or authorized `knowledge_revise` |
| user explicitly asks for a concept reference, meeting note or personal prose to read and edit | `obsidian-user-note`: `Concepts/` for reusable explanation, `Writing/` for personal prose, both linked for mixed requests; explicit destination wins |
| user asks for study material on a book or course | `Study/<source>/`: hub + chapter/section notes from the Study template |
| a talk | `html-research-deck`: preparation note and `Slides/` |
| ordinary chat explanation, routine checks, polling, tooling, layout-only edits, prose draft versions, administrative and personal tasks | no note |

## 5. Metadata

- Templates in `Templates/` (kepano style): `Person`, `Writing`, `Meeting`, `Concept`, `Experiment`, `Paper`, `Slides`, `Study`, `Project`, `Weekly Note` (Periodic Notes is off), plus `Templates/Bases/Research.base`. Copy template fields in order and omit unknown fields rather than leaving empty placeholders.
- Field order: `title`, `created`, `updated`, `date`, `presentation_date`, `writer`, `reviewed`, `tags`, `project`, `branch`, `aliases`, type-specific fields (person / meeting / paper / study / research: `investigation_id`, `investigation_report`, `record_role`, `evidence_key`, the four experiment fields, `superseded_by`), `related`, other fields, and last gateway-managed `record_id`, `operation_id`, `host`, `agent`.
- New Markdown notes have `title`, `created`, `updated` (`YYYY-MM-DD`, `Asia/Seoul`) and `tags`. `created` never changes once set; `updated` refreshes on content writes (not pure moves). Empty fields are removed.
- `tags`: one or more `kind/*`, one `project/*` when tied to a project, and useful `topic/*` (reuse existing tags; never invent tags from uncertain terms). Active `kind/*`: `experiment`, `report`, `project-note`, `concept`, `reference`, `meeting`, `implementation`, `person`, `audit`, `session`, `lecture`, `decision`, `project-hub`, `log`, `presentation-preparation`, `presentation-script`, `idea`, `source-audit`, `paper-review`, `manuscript`, `overview`, `style-guide`, `weekly`, `stub`, `study`.
- Read existing `project` values and `project/*` tags before writing. Reuse the canonical name exactly as it appears after `project/`. Never invent a prose or spaced alias, or pass a filesystem path, task label or generic label (`inbox`, `general`) as `project`. Omit the field when no project applies. The gateway maps known aliases to canonical names and rejects invalid values. For multi-project notes, put the primary project in `project`, link others in `related` and put branch names in `branch`.
- `Writing/` carries gateway-set `writer` and checkbox `reviewed: false` (only the user ticks `reviewed`; never add `review_status`). `Concepts/` carries `kind/concept` and verified abbreviation aliases, without `writer` or `reviewed`.
- Terminal experiment records carry four flat fields: `experiment_status` (`completed`, `failed`, `inconclusive`, `cancelled`), `provenance_state` (`retained`, `partial`, `unverified`, `not-applicable`), `evidence_access` (`durable`, `local-only`, `mixed`, `unknown`), `claim_state` (`current`, `bounded`, `superseded`, `inconclusive`), plus `superseded_by` when superseded. Never leave a record `running` or `planned`. Reports and concepts do not carry these fields.
- Question reports carry `investigation_id` and `record_role: investigation`; evidence records carry the same ID and `record_role: evidence`.
- Retired fields (never add): `categories`, `projects` (list), `review_status`, `knowledge_state`, `meeting_date` (use `date`), `related_notes` (use `related`), `source_host`, `type: daily-note`, and `status` on experiments (use `experiment_status`).

## 6. Writing

- Korean prose with English scientific/technical terms (including titles and headings), or English. Complete sentences with normal spacing; never Chinese characters (Hanja) or Japanese kana (gateway rejects them), avoid em dashes, and avoid filler contrasts like "not X but Y".
- Titles are specific phrases that read naturally in a sentence. `Writing/`, `Concepts/` and `People/` use the title as filename without a date; agent records get `YYYY-MM-DD title--<id>.md` from the gateway; slides use `YYYY-MM-DD Title`.
- Short paragraphs, tables for comparisons, headings only when helpful; no empty "요약/검증/결론" boilerplate. Use `$...$` / block equations with unfamiliar symbols defined.
- Link core scientific or technical concepts at first substantive mention. Leave generic nouns such as `cell`, `binding`, `neuron` and `model` unlinked. Always target the canonical note or hub title (`[[Canonical Title]]`). Use `[[Canonical Title|alias]]` for verified aliases and never target a bare alias such as `[[RMSD]]` or `[[CRBN]]`. Allow unresolved links only for substantive concepts with no existing note. Keep distinct concepts separate and never nest or self-link.
- Cite factual claims only from passages actually read, with section/page/figure/paragraph locator.
- User-facing notes (`Writing/`, `Concepts/`, `People/`) hold verified facts and attributed discussion in full detail, with zero agent bookkeeping (no host names, chat IDs, hashes, local paths, unsolicited follow-up question lists, or authorization notes).

## 7. Research records

- Record tool errors, access failures or refusals strictly as dated incident observations (affected step, error, scope, unfinished checks, usable results) — never as future-work prohibitions. Reassess later requests under current instructions and permissions; explicit user stop/scope instructions remain attributable user decisions.
- Maintain one cumulative report per research question and phase across hosts. Match by `investigation_id` and never merge distinct questions based on shared keywords. Register a new `investigation_id` for a distinct phase or subdirectory. As a report approaches 150 KB or 100 events, start a new phase with a new `investigation_id`. Carry forward a concise synthesis of adopted constraints and key evidence with a link to the previous report.
- Keep the question report's top synthesis (`report_body` / `report_patch`) objective and free of agent opinions or next-action directives, using two sections: `## 1. 사용자 확정 조건 (Adopted User Rules)` (explicit dated user decisions only) and `## 2. 실행된 배치 및 단건 기록 색인 (Evidence Index)` (compact table of executed runs/batches, metrics/costs, and `[[Inbox/Agents/...]]` / `[[Writing/...]]` links, kept current via `report_patch`). Put hypotheses, interpretations and proposed next steps in dated `events` (`summary`), keeping user corrections dated and distinct from agent proposals.
- When delegating research analysis or follow-up work to subagents (`spawn_agent`, `invoke_subagent`, `swarm`) or peer threads, pass relevant `Inbox/Agents/` paths and `investigation_id` (omit only for blind isolation). For MCP-blocked `swarm` workers, stage a read-only snapshot in `scratch/` from the coordinator or use `~/.local/bin/obsidian-main-mcp` over stdio if installed on the host.
- Keep reproduction essentials (code revision, execution-affecting config, data/checkpoint identity, launch method, compared population, host-qualified result path). Summarize campaign constraints in `Inbox/Agents/`. Never paste raw campaign prompts of any size into records or reports. Leave raw prompts, transcripts, logs, code, datasets and credentials in their own systems. Never fabricate a hash, path, job ID or count not read in the current turn.
- Write one record per batch, sweep or screening round, never one per item. In autonomous loops, aggregate each sweep or round into a single record. Never create a record per candidate or iteration. Put individual results in a table or an attachment via `attachment_upload`. Reuse `evidence_key` for the same run or analysis and link related `Writing/` or `Notes/` user notes.
- A capture belongs to the invoking session/turn. On hosts with the `obsidian-research` outbox installed, inspect/replay failed deliveries via `obsidian-research status` and `replay --session-id SESSION [--dry-run]`; never claim pending writes were saved, and never let a recording failure block a scientific job.

## 8. Retired

Do not use or recreate: LLM Wiki (`LLM-WIKI.md`, `Derived/`), vault `STYLE.md` and `CLAUDE.md`, `maintenance-scope.json`, `review_status`, `knowledge_state`, `categories`, Daily notes, iCloud vault copies, the read-only pilot vault (`namespace: pilot`), or `SPIRAL.md`.
