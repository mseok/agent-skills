# Results

The reader finishes each subsection understanding a finding and its role in the paper's question. Use the readership, article type and contribution established in `venue-adaptation.md` to choose the order, depth and scientific vocabulary. Give the strongest relevant evidence clear emphasis, and keep consequential contrary results with the finding they change.

## Tiers and placement

| Tier | Where | How |
|---|---|---|
| headline | the finding that carries a subsection or core paragraph, and the corresponding abstract, Introduction preview or main figure where appropriate | direct scientific statement, with the comparison, quantities and figure or table needed to understand it |
| supporting | body of the paragraph, ablations, analyses | number, and what it shows |
| weak | after the strong result it qualifies, in the same paragraph; on secondary settings outside the scope of every headline claim, the Supplementary with a pointer | compact, exact, with its condition and direction |
| unverified | no result claim in the manuscript | retain in source notes; raise with the author only when a decision is needed |

A trade-off, null or adverse result that answers the paper's question is a finding and is placed as one, even when it is negative.

## Opening a Results section

Before drafting, map each core paragraph to the reader's question, the observation that answers it, the implication supported by that observation and its role in the paper's central claim. Keep this map in the writing plan, or make it privately when planning is skipped; for a local revision, map the target passage in its surrounding argument. A supporting-only paragraph can name the claim it supports. These are reasoning prompts, not four compulsory sentences: use the order the reader needs, and do not invent an implication to fill a slot. A benchmark name or metric alone is not a scientific question.

When the question changes, motivate it with the scientific distinction or unresolved point that makes the next result matter. Use a declarative rather than a literal question. Supply the setup only to the extent this reader needs it, then give the finding; the argument determines the number and order of sentences. Do not reintroduce the study's general motivation or open with a description of a table. Once the experimental setting is clear, let it carry into subsequent findings without repeated scope labels. A separate experimental-setup subsection may establish shared conditions for several results.

## Making strong results land

- **Claim first, figure second.** "The decoder lowers the logical error rate by a factor of 3.1 (Fig. 2a)", not "Fig. 2a shows the logical error rates of both decoders." When the reader needs the motivation or the experiment first, give it in one sentence, then the claim.
- **Size in its most telling honest form.** Absolute and relative when both mean something ("from 12.1% to 7.5%, a 38% reduction"); against the strongest baseline, not the weakest; as a fraction of the gap to an oracle or upper bound, or in units of prior progress, when the inputs allow.
- **Breadth amplifies.** "on all 12 benchmarks", "at every lead time from 1 to 10 days", "across three orders of magnitude in compute", always within the tested range. An aggregate does not show that every case improves.
- **Then say what it means.** Explain what the finding contributes to the paper's question when the implication adds understanding. State it directly in the domain's terms: "The improvement concentrates in the noisy conditions that the consistency objective targets." Let the preceding evidence establish the context, and include a qualification when it changes this implication. A cause is not an implication and follows the next bullet. A paragraph that adds supporting measurements needs no extra meaning sentence for symmetry. A results section that only reports numbers leaves its most interesting material unsaid.
- **Mechanisms at the strength the evidence allows.** An ablation shows what removing a component does under its controls; say what was held fixed and whether variants were retrained when the inputs say so. Attribute a gain to the core idea only when an ablation removes that idea alone under otherwise matched settings; without one, attribute it to the full method. Call something a mechanism only when an analysis isolates it; otherwise use "suggests" once, or leave the cause out while keeping the implication.
- **Numbers carry the intensity.** At most one evaluative adverb per paragraph ("substantially"), and only next to a number. No "remarkable", "unprecedented" or "dramatic".
- **Proportion.** Give each paragraph a clear role in the argument. Let the finding's complexity, the target reader and the article's space determine its length. Per-item numbers already in a table appear in prose only when the sentence uses them. Cut repetitive setup, redundant comparisons and routine disclaimers before cutting explanation that makes a result scientifically meaningful.

## What a case adds

A case should explain something the aggregate comparison leaves unresolved: which scientific object or process was recovered, where a prediction failed, or which relevant distinction a summary metric conceals. State that difference in the domain’s terms, with measurements close by. Identify any case-specific source of uncertainty where it changes the interpretation. Explain what a change in coordinates, error or score means for the question rather than stopping at the measurement. If the case adds only another win, shorten it to supporting evidence instead of forcing a separate interpretation.

Distinguish an observed failure mode from why a model produced it. Explain the former directly when the source supports it; connect it to the paper's proposed approach at the strength allowed by the evidence. Attributing success to a component, or failure to a comparator's design, needs evidence that separates that cause. When this evidence is absent, keep the observed distinction and its scientific implication; do not invent a cause or erase the explanation.

## Semantic review

Read the draft for meaning separately from running the prose checker:

- Temporarily hide numerical values and method names. Can a reader still identify the scientific question, the observed difference and its role in the paper's argument? Keep quantities and named methods wherever they are needed in the final text; this is a diagnostic for result lists, not a reason to remove evidence or repeat the central claim in every paragraph.
- For a case, what explanatory information would disappear if it were removed? If nothing beyond another favorable score disappears, revise its role using the available evidence or shorten it to support the existing claim.
- For each "therefore", "thus" or equivalent inference, identify the premises in the preceding text. Supply a supported missing premise or narrow the conclusion. Check whether the conclusion describes an observation, an implication or a causal explanation, and preserve useful interpretation at the level the evidence supports.

## Placing weak results

Legitimate devices, in order of preference:

1. **Subordinate after strength.** The main clause carries the strong result; the weak one follows in a trailing clause or the next sentence, with its condition. "The gain holds at every tested noise level and is largest at −5 dB (41%); on clean speech the new model's error rate is 0.1 points lower (3.1% versus 3.2%)."
2. **Honest aggregation.** "improves on 10 of 12 benchmarks (Table 1)", with the full table available. Name the exceptions in one clause and give the number of the largest gap when it bounds a headline claim; the table holds the rest.
3. **Condition, not failure.** State the regime where the method does not help as the boundary of the claim. Give a reason only when the inputs support one (a ceiling effect, a regime outside the training distribution).
4. **Supplementary with a pointer**, for weak results on secondary settings outside the scope of every headline claim (not a component of a headline aggregate): "Results on the two coastal stations are in Supplementary Table S4."
5. **Exact, neutral wording.** "is 0.4 points lower", "narrows to 1.2 points", "trails the baseline by 0.1 points (s.d. 0.2 over three runs)"; always say which system is higher. Equivalence words ("comparable", "on par", "matches") need an equivalence analysis or interval in the inputs; overlapping error bars are not one.

When a less favorable result changes a headline's meaning, keep it beside the finding and make the headline accurate wherever it appears independently, including the abstract. Within a continuous argument, established context carries forward; do not repeat the same restriction or append a separate statement of what was not established to every sentence.

Never:

- alter or round a number to hide it;
- omit a result that bounds or contradicts a headline claim;
- call a loss "comparable" or "competitive";
- switch metrics or baselines partway through a section to avoid a weak number;
- give a weak result a heading, a figure title, a topic sentence or a paragraph of its own;
- announce weakness as a topic: "Two further results are weak", "The evidence is mixed", "The gains are not uniform";
- end a section or subsection with a paragraph that only lists caveats. A boundary that qualifies a specific inference stays beside that inference, even when it is the last claim; the scope of the whole study goes to the Discussion or Limitations, or to Notes to author when neither is being written;
- apologize ("unfortunately"), excuse, or speculate about causes the inputs do not support;
- describe a weakness in report register ("this issue has not yet been resolved").

## Layout

- **Headings and organization.** Follow the target article type and the matched examples in `venue-adaptation.md`. Choose finding-led headings, descriptive headings or short paragraph labels where they help this reader follow the argument. Organize around scientific questions and dependencies; a method comparison, a sequence of mechanistic experiments and a resource characterization need not share a structure.
- **Prose and references.** Use continuous prose unless the target format calls for another form. Cite figures at the finding they support, not as substitutes for saying what was found.
- **No redundant recap.** Do not append a summary label or paragraph that merely repeats the findings. Follow the target's Results/Discussion arrangement when deciding where interpretation and synthesis belong.
- **Paragraph and caption endings.** Let the paragraph’s role determine its ending. Where the reader needs the finding or its implication, state it with the relevant figure reference. A supporting measurement or a transition can also close a paragraph. Do not end with a separate pointer or layout remark. A figure or table caption says what is shown and how it was measured, with panel letters; it carries no layout remarks beyond what a reader needs to decode the data.

## Tables

Captions and headers make a table readable on its own: metric and its direction, units, evaluation set, aggregation and what ± means. Mark published versus reproduced baseline numbers, and separate rows run under different protocols or budgets. Bold the best comparable value (ties included) under a stated rule. Present favorable and unfavorable columns identically.

## One way to build a paragraph (an option, not a template)

Motivation of the question, or the claim → the claim with number and reference → how it was measured, if not obvious → breadth or consistency → qualification (the weak result, exact and scoped, in a trailing clause) → what it means for the question, accounting for the qualification → transition to the next claim.

## Example (synthetic; the system and numbers are invented)

Notes:

> Mean WER: new model 8.4%, strongest baseline 12.9% (Table 2) / largest gap at SNR −5 dB: 21.3% to 12.6% / clean speech: new model 3.1%, baseline 3.2% / the gain seems to hold as the speaker pool grows (Fig. 3b, 33–36% relative reduction across 50 to 500 speakers) / dialectal speech untested

Results:

> The consistency objective penalizes only predictions that change when noise is added, so its effect should appear in noisy speech. Across all noise conditions, the consistency-trained model lowers the average word error rate from 12.9% to 8.4% relative to the strongest baseline (Table 2). The relative reduction ranges from 33% to 36% across the tested training-pool sizes of 50 to 500 speakers (Fig. 3b). The margin is largest in the noisiest condition: at −5 dB, the error rate falls from 21.3% to 12.6%, a 41% reduction, whereas on clean speech the consistency-trained model is 0.1 points lower (3.1% versus 3.2%). The improvement therefore concentrates in the noisy conditions that the consistency objective targets.

What changed: the motivation of the question opens, derived from the definition of the consistency term rather than posed as a question, and the claim with the strongest comparison follows at once; the breadth across training-pool sizes comes next; the clean-speech result is exact, attributed and placed in a trailing clause that reads as the low-noise end of the contrast; the closing sentence says what the pattern means and already accounts for it; "the gain seems to hold" became the measured range with its tested conditions, not a claim of independence; the calculations for 41% and 0.1 stay with the source notes, as does the untested dialectal work. Neither needs a routine disclaimer in the manuscript.
