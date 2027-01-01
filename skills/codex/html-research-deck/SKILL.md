---
name: html-research-deck
description: Develop a research presentation storyline with the user, ask whether it should be one picture with a moving camera or slide by slide, and after they approve the flow build it as a static HTML deck in that way, the second in the research theme (figures on a white ground, textbook-style SVG mechanism scenes, one closing line per slide); with PNG/PDF export, preview publishing and a claim-by-claim fact-check gate before delivery. Use for research talks and slides based on existing results or records, informal presentations, talks about the speaker's own work and views (retrospective, year-end, career), HTML or web slides, requests to reuse an approved approach, and edits or re-renders of existing decks on any host or harness. Editable PPTX and PDF in the dissertation style are built only when the user asks for PPTX, PowerPoint or Keynote. Not for manuscript rewriting, automatic experiment reporting or standalone publication figures (nature-figure).
---

# Research deck: storyline first, then an HTML deck

Work with the researcher on the argument before making slides. Read the relevant experiment context yourself; the user should not have to reformat notes into slide-ready material. Use the approved storyline as the basis for production and verification. The product is a static HTML deck; an editable PPTX is a second route, taken only on request. The HTML deck has two layouts; the user chooses one at the start of a new talk; each has its own guide and its own tools, and a deck uses only one of them.

## Routes

| the user asks for | do |
|---|---|
| a new talk or slide deck | Storyline with its carrying picture → approval → Build the HTML deck |
| a talk about the speaker's own experience or views (retrospective, year-end, career, opinion) | the same way, with `references/personal-talk.md` read before the first question |
| a deck from an already approved flow or brief | build from it without re-asking (Brief-driven runs) |
| a request to reuse the previous approach | the earlier approved flow from the presentation note; read it and proceed unless the user changes it |
| a change to an existing deck | Revisions |
| PPTX, PowerPoint or Keynote output, or an edit of an existing PPTX | the storyline and gates here, production by `references/pptx-production.md` |

The storyline, the approval step and the gates apply in every harness and on every host (T3 Code, Codex, Antigravity, the lab server); only the production step differs. If a tool the route needs is unreachable in the current harness, say so once and build with what is reachable; never skip the approval step because a tool is missing.

## Storyline (develop or resume)

1. Read `references/workflow.md`. Use only `obsidian_main` for Vault access. Search for an existing presentation preparation note before creating one. Read its current SHA, approved flow, unresolved issues, evidence links and latest edited deck location.
2. Take the user's topic and overall context as the starting point. Recover question reports with `investigation_context`, then read relevant experiments and linked evidence. Narrow retrieval to the presentation question. Do not infer that the newest experiment replaces all earlier evidence.
3. Establish audience, purpose, time and slide language. The product is an HTML deck unless the user asks for PPTX, PowerPoint or Keynote; do not ask about the format. For each new talk, explicitly ask whether slides should be Korean or English unless the user has already specified the language for that talk; never infer it from the chat language or a previous talk. On resume, honor the user's recorded choice without asking again. **In the same message ask which way the deck should work**, unless the user has said so for this talk: one picture with a moving camera, or slide by slide without movement. Say in one sentence each what they are, recommend one from the kind of talk (table below) and give the reason. Record both choices and their user references in the brief/preparation note before approval. Ask concise questions for other consequential gaps. Discuss motivation, main claim, comparisons, explanatory background and transitions. Keep observation, hypothesis, interpretation and proposal distinct.

   | recommend | when |
   |---|---|
   | one picture, moving camera | one argument told from start to end to people who hear it once: a conference or invited talk, a seminar, a job talk, one paper in a journal club |
   | slide by slide, no movement | several separate results, many tables or plots, people who stop, jump back and discuss, slides that are updated or edited by others: a lab meeting, a progress report, a collaborator meeting, a survey, or little time to prepare |

4. **For the first way, look for the picture that can carry the whole talk**, before the slide table is fixed: read `references/carrying-picture.md`, section 1. Say the talk in one sentence about a thing and what happens to it, turn each core message into one visible change, test three different pictures, and let the result reorder, merge or drop slides. Show the user the sentence, the recommended picture and the runner-up together with the storyline of the next step. When none passes, say so and propose the slide-by-slide way; the user decides. For the slide-by-slide way skip this step.
5. Show a concrete slide-by-slide storyline: stable ID, role, title, message, evidence, visual plan (with a carrying picture: where the camera stands and the one thing that changes from the slide before), closing line (the one takeaway sentence that ends the slide and hands off to the next) and transition; the first slide names the target and objective. Title and closing-line register follow `references/message-style.md` (title = the slide's point as a noun phrase, closing line = one lesson or one number, jargon glossed at first use, no section-label prefixes such as "Result 1:"). Discuss and revise with the user. Run a content-budget check on that table before asking for approval: a slide that must carry more than one claim, more than three numbers beside its figure, or two unrelated topics is flagged with a proposed split or a supplementary slide, and the user decides. Do not author the deck until the user accepts that flow. A topic exploration request or timeout is not approval, and neither is a yes to the direction or to an outline of parts and minutes: the user must have seen what each slide says and shows. If this exact flow was already approved, continue without asking again. A request to reuse the previous approach carries the earlier approved flow from the presentation note; read it and proceed unless the user changes it.
6. Retain the approved flow with its picture, date and actual user task/turn reference in the presentation note. Read before `knowledge_revise`, use the current SHA and preserve prior context. Create a dedicated presentation note with `record_create` when none exists. Ordinary preparation-note writes are authorized; unrelated human research notes are not edit targets.

## Brief-driven runs

When no Obsidian access or interactive approval is available (an automated build, a failed `obsidian_main`), an approved content brief stands in for the approval: record that in `storyline.json` (`approval.user_reference` = the brief) and skip Vault steps; never invent an approval timestamp beyond the brief's own date. Use `approval.basis = "brief"` when the brief has no date, take the layout from the brief or, when it names none, choose it by the table of Storyline step 3 and say which and why in the delivery, write each slide's `visual` plan and `closing` line yourself (a brief supplies neither), and leave Obsidian paths out of the notes (use the brief's host-qualified source paths). PPTX-only details of such a run are in `references/pptx-production.md`.

## Build the HTML deck (after approval)

Materialize the approved flow as `storyline.json` (`references/storyline-format.md`; an HTML deck's storyline also carries `closing`, `glossary` and `owner`) and run `scripts/check_storyline.py` on that approved snapshot before the first build; separately verify that its approval reference is a real user decision. Then read the guide of the approved layout, and only that one:

| layout | when | guide | start | engine and checks |
|---|---|---|---|---|
| **One carrying picture** | the user chose the moving camera, and a picture passes its tests | `references/carrying-picture.md` | `scripts/new_stage.py` | `scripts/stage*` |
| **Research theme**, slide by slide | the user chose slide by slide, or no picture passes its tests | `references/research-theme.md` | `scripts/new_deck.py` | `assets/deck/`, `scripts/scene_kit.py`, `check_deck.py`, `check_layout.py` |

Both stand on a plain white ground. When the user asks for a form that neither engine makes, say so, show it on the two or three slides of step 1 before building more, and hold it to the same checks: `check_window.py`, `stage_smooth.py` when it moves, `pdf_compare.py` and the inspection pass. These steps are the same for both:

1. **Taste benchmark before the rest.** Build two or three representative slides first, including one mechanism scene, run the QA of the layout's guide and `references/qa.md`, preview in T3 Code (`html_preview` / `html_render`, or publish externally on request), and stop for the user's verdict. Only after the verdict build the remaining slides to that standard. When the user wants several versions, settle the slide table first, say in one sentence how each version differs in kind, and make these two or three slides for each; build in full the one they choose, or all of them when they ask for complete versions. When the verdict is about the content, go back to the slide table instead of making another version. A handed-over deck that already passed this checkpoint, a headless builder run and a revision skip it.
2. **Revisions** edit the slide in place and re-run the layout's checks and shots for touched slides; never regenerate over user edits. Publish a new slug (`-v2`, `-v3`, …) rather than overwriting one, and state which is current. A deck keeps the ground it was built on unless the user asks for the change.
3. **Obsidian archive** follows `references/workflow.md`: save the PDF and Markdown script in `Slides/` with date/title names (no version/hash suffix), preserve existing script length and `<aside class="notes">` order without expansion, and link them through the presentation note.

## Gates before delivery (every deck)

- **Fact-check gate:** Extract every number, named comparison, citation and claim from the slides into a checklist mapped to its source (paper section, figure, record, data file), marking unresolved items. Any unresolved item blocks readiness and must be stated on the first line of the delivery; format checks never count as content verification.
- **Completion list:** Report each requested slide or change as done or blocked (never as a "follow-up suggestion"). A request to rebuild with the updated skill, or to see what the skill makes of a talk now, requires a fresh build from the storyline, not a patch, a copy or a comparison of old decks; say which files are new; report any figure that could not be fetched.
- **Evidence & native objects:** Use existing evidence only (no new experiments unless asked; never manufacture results or reuse example-deck numbers). No pasted images of text/charts (a real screenshot shown as evidence is allowed: `references/personal-talk.md`), no AI-template headers or callout boxes; PPTX uses editable native objects only. For illustrative anatomy/biology or conceptual scenes without measured geometry, native `image-generator` / Nano Banana 3 transparent RGBA cutouts or `svg_layering` are allowed beneath crisp live vector labels and arrows; never generate images for quantitative charts, experimental data, or measured molecular poses (use real data and PyMOL/RDKit coordinates).
- **Charts:** never a horizontal ball-and-stick plot (lollipop, dumbbell); `check_layout.py` and `stage_check.py` report it as an error. Use bars, raw points in a strip, slope lines or small multiples.
- **Definitions & citations:** Define every metric, comparison set and ambiguous abbreviation on first appearance (`scripts/pptx/check_slide_conventions.py` on PPTX; `references/message-style.md` + storyline `glossary` on HTML). Map external claims, named compounds and reused panels to `[1]`-numbered citations at point of use (`references/citations.md`); this study's own analyses carry no citation label.
- **Feedback ledger & visual proof:** Record slide-level user corrections in the presentation note and `storyline.json`, carrying the full ledger into fresh-context briefs, and turn recurring prose rules into script checks. Prove visual claims on rendered PDF/PNG (not DOM/XML); follow application slide numbers rather than PDF page numbers; for existing PPTX edits, pull in the deck's source template and style reference first, keeping one meaning per non-gray colour.
- **Fan-out:** Give each subagent/worker one output path and a required artifact list. In Codex, poll with the agent wait tool (never `sleep`) and ask for the blocker after two empty waits; in Antigravity (`invoke_subagent`, `swarm`, `run_workflow`), workers wake reactively without polling.

## Verification mode

Use full visual review by default (`references/qa.md`; PPTX: `references/pptx-qa.md`). Only when the user requests a rushed draft or an agreed deadline requires it, skip full rendering/visual QA, preserve source fidelity, label the output a draft with visual verification skipped, and list the checks that actually ran.

## Revisions (never lose user edits)

Always start from the latest user-edited deck (verifying its hash), never regenerating the whole deck from an older storyline or builder. Preserve untouched slides, notes and user layout changes; discuss substantive agent-proposed message/order changes while applying fit repairs directly. Update the same presentation note with output paths, version, slide mapping and open needs (if Vault recording fails, keep local work and bridge outbox, report pending status, and never write Vault files directly). Archive under `Slides/` per Build step 3 and `references/workflow.md`, and publish HTML revisions under a new slug.

## Copy

- After storyline approval, the 2–3 slide taste benchmark is the single design checkpoint before the full build.
- Read `references/message-style.md` before writing visible copy: width-weighted limits count Latin letters/digits as `0.6` Hangul glyph (title ≤ 34, kicker section ≤ 14 / subtopic ≤ 24, closing line 12–48); visible copy must contain none of `저자`, `발표자`, `모식`, `번역` (put attribution/caveats in the cite line); enforce one `use` form and zero `avoid` forms per `glossary` entry.

## Hosts

- Rendering needs Chrome or Chromium (`CHROME` env, macOS `/Applications/Google Chrome.app/...`, or `google-chrome` / `chromium` on `PATH` on Linux). No npm or external Python packages are needed on the HTML route.
- Interactive preview uses T3 Code's built-in `html_preview` / `html_render` by default. External HTTPS share links (only when requested) use Mac mini `html-preview` (`publish.py`, `~/.codex/host-context.md`), printing the HTTPS link first and local link second (`references/qa.md`); on hosts without a publisher, deliver the deck folder and PDF and say so.
- `assets/deck/` is the canonical engine of the research theme; PPTX host details live in `references/pptx-production.md`.

## Fresh-context rebuild and skill evaluation

When explicitly asked to rebuild from a fresh context, start from the approved content brief, raw evidence and clean template rather than a prior deck or builder, preserving old outputs. For fresh-context skill evaluations, follow `references/fresh-context-evaluation.md` and assess the artifact before editing the skill.

## User decisions

Before editing this skill, read [its standing decisions](references/user-decisions.md). Write new decisions as direct English rules, preserving their scope and exceptions. Update the existing entry when the user revises a rule.

## Maintenance

Recurring shapes go into `assets/deck/sprite-research.svg`; accepted style corrections become a `check_deck.py` / `scripts/pptx/` rule or `references/qa.md` / `pptx-qa.md` line in the same turn; every user-reported visual defect becomes a case in `regression/manifest.json` (`regression/README.md`), or a test in `test_stage.py` / `test_check_window.py` when it belongs to the camera engine or the window; never drop or narrow a `user-decisions.md` entry without asking. Fresh-context briefs carry the approved storyline and full feedback ledger, never a summary. Validate with `quick_validate.py` (`uv run --with pyyaml`); after PPTX kit edits run `scripts/pptx/test_*.py` and `scripts/test_storyline_brief.py`; after checker/theme edits run `scripts/regression_run.py`; after edits of `scripts/stage*.py` or `new_stage.py` run `scripts/test_stage.py`; after edits of `check_window.py` run `scripts/test_check_window.py`.
