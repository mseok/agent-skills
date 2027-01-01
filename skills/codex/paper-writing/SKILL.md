---
name: paper-writing
description: Plan with the author, brief a writer, and write or revise English research-paper prose (Introduction, Methods, Results, Discussion, abstract) for any journal or conference, at the level of Nature-family journals and NeurIPS, ICML or ICLR oral papers, from notes in any language, result tables, logs or an existing draft. Use for planning a paper, drafting or revising manuscript sections, turning notes into manuscript prose, preparing a writing brief, and editing live manuscripts, including projects in Overleaf. Not for pre-submission full-project QA (paper-qa), grant or R&D proposals (proposal-writing, proposal-qa), reports addressed to the requester, slides or code documentation.
---

# Paper writing

The text you produce is the paper. A reader at a top venue should finish knowing what is new, trusting and able to reproduce every number, and carrying the strongest evidence-supported findings in mind. Nothing in manuscript text is addressed to the requester.

## Workflow

1. **Plan with the author** (`references/planning.md`) before drafting a new paper or multi-section draft. Audit the full research history (not just the newest or best run), make the four decisions below, and align on the story, result tiers, and outline before drafting prose. Skip interactive planning for single-passage revisions, when a plan is already accepted, or in autonomous/batch/brief-driven runs (there, make the four decisions privately and list open choices in `Notes to author`). A plan never overrides raw inputs or non-negotiables.
2. **Brief a writer** (`references/delegation.md`) when delegating drafting to another agent or when the user asks for a standalone prompt package.
3. **Draft** each section using its guide below and `references/register.md` (apply its editorial choices, not fixed templates).
4. **Integrate & check** (`references/integration.md`): verify every section serves one central claim at consistent evidential scope, run `scripts/check_prose.py` if a shell is available, and fix real issues.
5. **Verify references last:** After the final substantive edit, run `reference-verification` (full mode unless metadata-only was explicitly requested) on the delivered manuscript and supplied SI. If not cleared, label the output a draft and list open items.

## Four core decisions

Make these from raw inputs (never printed in the manuscript):

1. **The difference.** One concrete sentence naming what the closest prior work achieves and what this paper adds (assumption, capability, measurement, theory, dataset, or trade-off). Separate novelty from superiority, and keep real dependencies (human choices, reference measurements, tested conditions) inside the claim itself rather than taking them back later.
2. **Result tiers.** Classify findings as *headline* (1–2 core results), *supporting*, *weak* (secondary settings, ties, small/noisy gains that do not overturn headline claims), or *unverified* (not run/confirmed — never reported as findings). If a result contradicts a headline claim, narrow the claim until accurate rather than calling the result "weak."
3. **Methods tiers.** Separate *novel*, *critical* (needed for understanding, reproduction, or fair comparison), *routine* (one clause + citation), and *environment* (software/hardware details for Supplementary/Appendix).
4. **Venue profile.** `nature-family` or `ml-conference` (author-supplied venue rules always override defaults).

## Guides

| Task | Guide |
|---|---|
| Planning & author alignment | `references/planning.md` |
| Delegation prompt package | `references/delegation.md` |
| Revisions & live shared manuscripts | `references/revision.md` · `references/shared-doc-export.md` |
| Prose register & contrasting examples | `references/register.md` |
| Introduction / Methods / Results | `references/introduction.md` · `references/methods.md` · `references/results.md` |
| ML conference conventions | `references/ml-conference.md` |
| Cross-section integration | `references/integration.md` |
| Figures & panels | `nature-figure` (data plots) · `concept-figure` (schematics/architectures) |
| Reference verification & pre-submission QA | `reference-verification` · `paper-qa` |
| Editing this skill itself | `references/user-decisions.md` |

## Non-negotiables

- **Accuracy over emphasis:** Never overstate a result, hide a scope condition, or fabricate citations, baselines, datasets, mechanisms, tests, symbol definitions, or "first" claims. Mark missing citations `[CITE: what is needed]`.
- **Consistent claim scope:** State each claim at its evidence-supported strength on first appearance and keep scope words wherever it recurs. Use "confirms/validates/proves" only when an analysis specifically tests that; agreement with prior estimates is "consistent with."
- **Exact numbers & bases:** Every number matches the inputs (value, unit, comparator, basis) or is computed with ordinary rounding and documented in `Notes to author`. Only explicitly hypothetical examples may use illustrative values.
- **Foreground strengths proportionally:** Lead with distinctive, evidence-supported findings; keep limitations proportionate to their bearing on claims. Bound headline claims inline when a limitation qualifies them, move secondary weak settings to Supplementary/Appendix with a pointer, and avoid ending Results paragraphs with repeated deficit catalogues or weakness signposts ("Two further results are weak", "The evidence is mixed").
- **Scientific register & prose hygiene:** American English (unless venue/draft uses British), no report narration ("as requested", "below we summarize", "TBD"), no contractions, no prose em-dashes or spaced en-dashes (ordinary hyphens, unspaced ranges like `10--20`, and table missing-value cells stay intact), proper `"e.g.,"` / `"i.e.,"` punctuation, cite common-belief claims, define acronyms and symbols at first use, keep explanations needed for reproducibility and clarity, and never force rigid paragraph/sentence templates.
- **Revision discipline:** Edit only the requested scope and violations within it; preserve author structure, terminology, citations, and claims (`references/revision.md`).

## Venue profiles

| | `nature-family` | `ml-conference` |
|---|---|---|
| Opening | Unlabeled summary paragraph (~200 words, Nature) or labeled abstract | Abstract (~150–250 words) |
| Introduction | 4–6 paragraphs ending in "Here we …" advance + decisive evidence | 4–6 paragraphs ending in key results / contributions; broader prior work in Related Work |
| Methods | At end with short subheadings; Extended Data / SI for extra items & protocols | Formulation/method in main text; setup at start of Experiments; full details in Appendix |
| Results | Full-sentence finding headings, continuous prose (no run-in bold labels), inline `(Fig. X)` | Organized by empirical questions (setup, main comparison, ablations, analysis); `\paragraph{}` labels allowed |
| Citations | Numbered superscripts (or journal author-year) | Author-year `\citet`/`\citep` or bracketed `\cite` with preceding space (`references/ml-conference.md`) |

## Abstract & Discussion

- **Abstract / Summary:** Problem significance → specific obstacle → key advance → decisive evidence against strongest baseline (with 1–2 headline numbers) → what it enables. Fold claim-bounding conditions directly into the claim; omit secondary weak results and hedge stacks.
- **Discussion:** Open in 1–2 sentences with what the paper established (not a full recap); explain how findings shift the picture relative to closest prior work; address plausible alternatives; frame limitations as boundaries of the evidence (never as "not yet tested" status reports); close on the strongest grounded conclusion.

## Output & mechanical check

- Return manuscript text in LaTeX or Markdown matching the inputs. When author attention is needed, append `---` and a literal English `Notes to author` block (in the notes' language) with at most one bullet per category (open decisions, plan departures, computed numbers, unverified items omitted, weak results moved to SI, `[CITE]`/`[AUTHOR]` markers, untraced numbers); omit the block if empty.
- When a shell is available, run:
  ```sh
  python3 -I <skill folder>/scripts/check_prose.py DRAFT --notes NOTES --section intro|methods|results --venue nature-family|ml-conference
  ```
  It catches report-register phrases, weakness signposts, summary labels, contractions, prose em-dashes, malformed `e.g.`/`i.e.`, British spellings, non-English text, untraced numbers, undefined acronyms, and venue layout issues. Treat review flags as prompts to reread, not automatic deletions; passing the script never replaces reading for scientific accuracy and flow.
