# Planning the paper with the author

The materials show what was done; the author knows what the paper is for. Agree on the direction before drafting, so the prose argues the paper the author wants to publish and no draft has to be rewritten because its premise was wrong.

## When

- Before the first draft of a paper or of a new set of sections, and whenever the author asks to settle the direction first.
- Skip it for a revision of one passage, when the author has already accepted a plan for these sections (continue from it without asking again), or when the inputs include a writer package (`plan.md` with `brief.md`).
- Skip it in any run where no one can answer before the text is due (SKILL.md, Workflow step 1): make the decisions and the paragraph outline privately, write the sections, and list each open decision with the choice made in Notes to author. Such a draft is provisional; never record its decisions as accepted.
- Handing the work to another agent does not waive the discussion: if the author asked to settle the direction first, the plan goes back to the author before any prose.

## Audit the research history first

Build the evidence from the full record of the work, not from the latest result or from earlier favorable ones. Read the project's question report and experiment ledger (`research-workflow`, `experiment-ledger`) where they exist, as well as the supplied results, logs and drafts. For each experiment, record whether it was planned, actually run or independently re-verified (recomputed from raw outputs, repeated on held-out data or reproduced by someone else), its data source, its result, later corrections and failures. A result that a later experiment corrected or superseded enters only in its corrected form; a failed or inconclusive run that bears on a claim stays in the evidence map. Only a run result supports a claim, and only an independently re-verified result is described as reproduced or validated. Where the record and the supplied materials disagree, show the disagreement to the author instead of choosing silently.

## Read the materials first

Read everything supplied: notes, result tables, logs, drafts, earlier versions. Sort what you read into facts (a measured value with its unit, comparator, condition and source), the author's interpretations, hypotheses and plans, and items marked as not run or unconfirmed. The plan is built from the facts; an interpretation enters as the author's framing, labeled as such. Map every result that supports, tests, bounds or contradicts a proposed claim, including the components of an aggregate, and classify it by its role in the paper's question, not by an informal label in the notes: a result the notes call weak may answer the central question. List each experiment or analysis a planned claim lacks (a matched comparison, a simple baseline, an ablation of the core idea, a panel the data cannot fill), with the claim it would support and how the claim narrows without it; never run it or write as if it had been run.

## The plan

Write the plan in the author's language, but quote the difference, the headline claims, their scope words, the proposed sentences and the Results headings in English, as they will appear in the manuscript. Show it in two passes, so the author settles the direction before reading any table.

**First pass, one screen.**

1. **Story.** Three to five lines: what the paper shows, in the order the Introduction will argue it.
2. **Direction.** The closest prior work and what it achieves; the difference as one sentence naming both sides; its scope words; the insight, if the materials contain one; the alternative explanations a specialist would raise, each with the result that addresses it or a note that none does. Make this sentence the paper's central message: what the reader should newly understand from the work, not just what was built. Use the same sentence as the reference for the final integration pass (`integration.md`). Beside it, the proposed English first sentence of the Introduction and the Turn sentence. When the materials support more than one framing, show the two best supported side by side, each with its first sentence and the headline it would lead to, and recommend one.
3. **Headlines.** The one or two headline results with comparator and number, and the weak results that narrow them, with the scope words they add.
4. **Questions.** Only gaps that change the text: which result leads when two compete, a missing acronym expansion or value, two numbers that disagree, a figure number. At most three, each a single decision with your recommended answer.

Ask about the direction only.

**Second pass, after the direction is accepted.**

5. **Evidence.** Full rows (claim supported, comparator and number, figure or table, tier, placement) for headline, weak and unverified results and for any placement the author may want to change; supporting results in one line per section.
6. **Figures.** Before the outline, sketch the main figures as the paper's visual argument: their order (for example problem and idea, comparison with prior methods, the source of the gain, use on real data, generality and limits, as this paper needs) and, for each figure, the one question it answers and the panels that answer it, with comparator, sample size, effect size, uncertainty and any failure case that answers the question. A panel the data cannot fill exposes a missing experiment; list it as above. Produce the figures themselves with the `nature-figure` skill.
7. **Outline.** The Introduction in full: one row per paragraph with its job, the content and numbers it carries, and its closing point (what its last sentence lands on, as a phrase). For Results, map each core paragraph's reader question, observation, supported implication and role in the paper's central claim, as described in `results.md`, then show subsection order, headings (a full-sentence finding for nature-family, a short question or experiment for ml-conference) and where each weak result sits. Supporting-only paragraphs can name the claim they support. For Methods, show only the rows where a choice is made: main text or Supplementary and the tier (novel, critical, routine, environment).
8. **Format**, only where it differs from the defaults or is unknown: venue profile, target length, spelling, output format, citation placeholders.

Before asking for acceptance, check the load of the outline: a paragraph that must carry two claims, an Introduction preview with more than two headline numbers, or a Methods subsection that mixes a novel component with routine settings gets a proposed split, and the author decides.

## Discussion

- After a revision, show only what changed.
- When the author fixes how a method, dataset or result must be described, add the wording to the project facts file in the same turn, as well as to the plan.
- Keep the author's wording for the difference and the headline when it is accurate. When it overstates the evidence, show the accurate version beside it and name the result that bounds it. The author chooses the framing and the emphasis; the scope words the evidence requires are not a choice, and the plan records the scoped version. An author's confirmation makes an interpretation the paper's framing, not evidence: it is still stated at the strength its support allows, and an item marked as not run stays unverified.
- "Left out" and "Supplementary" are placements only for unverified items and for weak results outside the scope of every headline claim. A result that bounds or contradicts a headline claim is placed beside that claim in Results, and the claim narrows, whatever placement is preferred.
- End each pass with one explicit question: whether to draft the named sections with this plan. Apart from the proposed first sentence and Turn sentence, draft prose only after the author accepts. A request to explore, silence, a timeout or the existence of a plan file is not acceptance while the author can answer.
- After acceptance, every section follows the plan without asking again. A substantive departure (a new headline, a dropped result, a changed scope) goes back to the author; wording and fit do not. A plan never overrides the materials: where it conflicts with them or with the non-negotiables, follow those and tell the author.
- Save the accepted plan as `plan.md` beside the draft, with its status ("accepted"), the sections it covers, the date and the author's words of acceptance, so that a later session or another writer works from the same plan. A plan the author has not reviewed is saved with the status "provisional".

## Example of a first pass (synthetic; the system and numbers are invented)

> **Story**
> 1. Even for the same utterance, recognition errors vary with noise conditions.
> 2. Noise augmentation reduces errors on noisy speech. Its training objective gives no explicit signal to align predictions for the clean and noisy versions.
> 3. We add a consistency term to the CTC loss to align the frame-level posteriors of the two versions.
> 4. Across noisy conditions, the average word error rate falls from 12.9% for the strongest baseline to 8.4% for the new model. The gap is largest in the noisiest condition.
>
> **Direction**
> - Closest prior work: noise augmentation improves recognition in noise without explicitly training the model to match predictions across versions.
> - Difference: "Rather than only adding noisy copies to the training data, we train the recognizer to give the same frame-level predictions for an utterance and its noisy copy."
> - Scope: "in noisy conditions". The difference on clean speech is 0.1 percentage points.
> - Candidate opening: "Even the strongest recognizer we compare makes about four times as many word errors on noisy speech as on clean speech."
>
> **Headlines**
> - Mean WER across all noisy conditions: 12.9% for the strongest baseline and 8.4% for the new model (Table 2).
> - Result that narrows the claim: on clean speech, WER is 3.2% for the baseline and 3.1% for the new model. Use "in noisy conditions" in the headline.
>
> **Question**
> 1. Should mean WER or the −5 dB result (21.3% to 12.6%) lead? Lead with mean WER because it covers all noisy conditions, then give −5 dB as the condition with the largest gap.

The first-sentence candidate rests on the strongest baseline's 3.2% on clean speech and 12.9% averaged over the noise conditions, both in the notes; the ratio of about four is a computed number and goes to Notes to author.
