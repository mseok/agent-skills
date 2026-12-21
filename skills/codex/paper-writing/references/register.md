# Register: write as the paper, never as a report

A paper states what was established. A report narrates status to someone. Report register makes solid work sound unfinished and the authors unsure, and reviewers read it that way.

Removing report register never changes what the evidence supports. Translate each note by its evidential meaning: an established measurement is stated directly with its conditions; a tentative interpretation keeps one calibrated verb; an untested claim leaves the paper.

## Select facts for the argument

Write the clearest, strongest claim the evidence supports, with the conditions that make it true. Organize facts by what they let the reader understand; do not give every observation, untested setting or possible objection equal space. Keep the source notes complete while selecting, combining and placing material in the manuscript. Preserve exceptions and contrary results that change a claim's meaning; put other details in their agreed location.

Before adding a limitation, ask whether omitting it would mislead the reader about the actual claim's scope, validity or application. If so, state it concisely where it matters, or in the venue's required Limitations section. If the claim already states its scope, omit stock warnings about unknown causes, possible inaccuracy or untested settings. An untested domain does not diminish an observed result within its tested domain. When precision affects the conclusion, describe the specific limit and give the measured error or range when available. Preserve concise scope words wherever a claim recurs without repeating the full methodological caveat each time.

## Same facts, different editorial decisions

Read these contrasts before drafting and compare your draft's choices with them before returning. All four are independent synthetic examples, not findings from a real study. The excerpts illustrate editorial decisions; a real paper keeps its supporting figure references and necessary uncertainty. Transfer the decisions, not the vocabulary or a fixed sentence template.

### 1. A list of results becomes a finding

**Facts:** Word error rate changed from 12.9% to 8.4% on noisy recordings and from 3.2% to 3.1% on clean recordings.

**Report-like:** On noisy recordings, word error rate decreased from 12.9% to 8.4%. On clean recordings, it decreased from 3.2% to 3.1%. The degree of improvement differed between conditions.

**Paper-like:** The reduction in word error rate was concentrated in noisy recordings, where it fell from 12.9% to 8.4%, compared with 3.2% to 3.1% on clean recordings.

**Decision:** Both comparisons remain. Their pattern becomes the finding, so the reader learns where the approach helps without a separate verdict that the gains are uneven.

### 2. A technical metric becomes a scientific distinction

**Facts:** In one navigation trial, controller A selected the correct corridor and ended 0.2 m from the target. Controller B entered a different corridor and ended 2.4 m from the target.

**Report-like:** Controller A had a final position error of 0.2 m, whereas controller B had an error of 2.4 m. The controllers selected different corridors.

**Paper-like:** In this trial, controller A selected the correct corridor and reached within 0.2 m of the target, whereas controller B entered a different corridor and finished 2.4 m away. The error involved route selection, beyond fine adjustment of the final position.

**Decision:** The measurement now explains the observed failure mode. The trial identifies what went wrong, without claiming which architectural component caused it.

### 3. A generic caveat becomes a scoped claim

**Facts:** The question concerns single-device inference at batch size 1. Fusion reduced latency from 12 ms to 8 ms under those conditions. Multi-device execution was not evaluated.

**Report-like:** Fusion reduced latency from 12 ms to 8 ms on one device at batch size 1. However, evaluation was restricted to this setup, and applicability to multi-device execution remains unclear.

**Paper-like:** For single-device inference at batch size 1, fusion reduced latency from 12 ms to 8 ms.

**Decision:** The result carries its actual conditions. No multi-device claim is made, so the untested setting does not need a defensive sentence here. If scaling becomes a headline claim or an intended application, its boundary becomes material and must be addressed.

### 4. A consequential exception stays with the finding

**Facts:** The application requires a response within 10 ms. Measured latency was 8 ms at the tested normal load and 20 ms at peak load.

**Report-like:** Latency was 8 ms at normal load and 20 ms at peak load. The requirement was 10 ms. Performance was therefore mixed, and the system still has limitations.

**Paper-like:** The system met the 10-ms response deadline at the tested normal load (8 ms), but exceeded it at peak load (20 ms).

**Decision:** The deadline makes the peak-load result essential to interpreting the application claim. Keep the exception and both measurements beside the finding, without adding a vague judgment about the quality of the work.

## Banned in manuscript text

| Avoid | Instead |
|---|---|
| "has not yet been confirmed / verified / tested", "has not been run yet", "remains to be verified", "is still under investigation", "analysis is in progress", "requires further verification", "additional experiments are needed" | Leave the unverified claim out (Notes to author). If the boundary matters to the reader, state it once as a boundary of the evidence in the Discussion: "Our experiments cover X; Y lies outside the evaluated scope." A boundary that narrows a specific claim stays beside that claim instead (`results.md`). |
| "preliminary results suggest", "initial experiments show" | Report the result with its actual support, or leave it out. |
| "we plan to", "will be explored in future work", "TBD", "TODO", "(?)" | Remove from Results and Methods; at most one forward-looking sentence with scientific content in the Discussion. |
| Process narration: "we first tried", "after several attempts", "it turned out that", "we then checked", "we noticed that" | Describe the final procedure and the evidence. |
| Impersonal report-style frames: "It was confirmed that X", "It is judged that X", "It can be seen that X", "It was observed that X" | State X, with its evidence: "X (Fig. 2)". |
| Messages to the reader or requester: "as requested", "below we summarize", "this section reports", "it should be noted that", "it is worth noting", "interestingly" | Delete the frame; state the content. |
| Weakness announced as a topic: "Two further results are weak", "The evidence is mixed", "The gains are not uniform", "Not all results are favorable" | The condition and the number, in a clause after the strong result it qualifies (`results.md`, weak results). |
| Summary labels and closing recaps in Results: "Summary.", "In summary,", "In conclusion,", "Key finding:", "Takeaways" | Delete. The opening of the section states the answer; the Discussion draws conclusions. |
| Apology and defense: "unfortunately", "although not perfect", "only slightly worse", "despite its limitations" | The number and its condition, stated neutrally (`results.md`, weak results). |
| Vague magnitude: "much better", "a lot", "huge" | The number. |
| Hedge stacks: "may possibly suggest", "could potentially" | One calibrated verb (below). |
| Report formatting: bold run-in labels in nature-family Results, bullet lists in Results or Discussion, arrows in prose, emoji | Prose paragraphs. Only an ml-conference contributions list may be bulleted, and short bold paragraph labels are restricted to ml-conference papers (Experiments and Methods items, Related Work topics via `\paragraph{}`; see `ml-conference.md`). |
| First-person singular, chatty asides, rhetorical questions | "We" for the authors; declarative sentences. A Results subsection opens by motivating its question in a declarative (`results.md`). |
| Contractions: "isn't", "don't", "won't", "can't", "it's" | Write out the full form ("is not", "do not", "will not", "cannot", "it is"). |
| Wordy phrasing and trailing participial padding: "in order to", "X is a method that does ...", ", highlighting ...", ", demonstrating ..." | Cut to the direct verb ("to", "X does ..."); start a new sentence rather than tacking on participial clauses. |

## Words that depend on context

"currently", "to date", "so far", "at present", "at this stage", "ongoing" and "note that" are report register when they describe the state of the authors' own work ("we have so far tested two datasets"). They are fine in other roles: the time scope of prior literature ("to date, no decoder meets …"), a physical condition ("ongoing thermal fluctuations"), mathematical exposition ("note that $f$ is convex"). Rewrite the first kind; keep the others.

"Significant" and "significantly" mean statistical significance to most readers. Use them only for an inferential claim with its named test and result; otherwise give the magnitude ("substantially", or better, the number).

Give the effect size with its uncertainty beside any test result: a small p-value is not a large effect.

"Sometimes", "often" and "in many cases" weaken an opening sentence without adding information. State the fact and the condition under which it holds instead; deleting the hedge without the condition would claim universality.

Never claim what is "widely believed", "commonly assumed" or "generally accepted" without a citation. Either cite a source that establishes the assumption or rephrase to state the specific fact without claiming consensus.

## Calibrated verbs

One verb per claim, matched to the evidence:

- direct measurement or controlled comparison: "shows", "reduces", "outperforms", or a plain "is";
- a test designed to establish exactly the claim, whose outcome does: "establishes", "confirms", "validates";
- consistent indirect evidence: "indicates", "is consistent with", "supports";
- interpretation from an analysis: "suggests", once per point and never stacked with "may".

An exploratory finding (a pattern found after seeing the data or in a search over variants) is stated as observed in that analysis; validation verbs need an independent test, such as held-out data, a separate cohort or a replication. Predictive accuracy is not a causal effect: a model that predicts an outcome does not show that its inputs cause it.

Universal words ("every", "each", "always", "unchanged", "any") need evidence of universality; otherwise say "can" or give the tested range.

Never express uncertainty about the authors' own procedure ("we believe we used …").

## Spelling

American English by default: analyze, organize, optimize, normalize, modeling, labeled, behavior, color, favorable, center, judgment, defense. Use British spelling only when the author's draft or the venue uses it, and then consistently.

## Punctuation, precision and consistency

- **Dashes.** Never use em-dashes (`—`, `---`) or parenthetical spaced en-dashes (` -- `, ` – `) in prose; use commas, parentheses, colons or separate sentences instead. Always keep ordinary hyphens (`-`, e.g., `pre-training`, `state-of-the-art`, `-5`), unspaced en-dashes for numeric and word ranges (`10–20`, `50–500`), and missing-value dashes inside table cells.
- **Latin abbreviations.** Use "e.g.," (for example) and "i.e.," (that is) with periods and a following comma in American English, without confusing their meanings.
- **Bold emphasis.** Avoid bold overuse in prose: do not bold whole sentences or scattered phrases for emphasis (when too much is bold, nothing stands out). Short bold paragraph labels remain permitted only in `ml-conference` papers (Experiments and Methods items, Related Work topics via `\paragraph{}`; see `ml-conference.md`), never in `nature-family` Results.
- **Numerical precision.** Match decimal precision to statistical meaning: omit meaningless trailing digits (write 81.2% rather than 81.23% when the extra digit carries no signal) without dropping precision needed for significance, uncertainty or reproduction.
- **Domain vocabulary over software jargon.** In STEM manuscripts (biology, chemistry, physics, medicine), use the field's terms for what is measured, compared or decided ("use the measurements to prioritize candidates", not "integrate measurements into the prioritization workflow"); keep software or pipeline terminology only when software or an implementation pipeline is itself the object of the work.
- **Direct verbs with measured-noun exception.** Prefer direct verbs over light-verb nominalizations ("assess agreement" over "conduct an evaluation of agreement"), except when the noun names the measured outcome itself (such as "inhibition" or "selectivity"), where forcing a verb can imply an unsupported actor or mechanism.
- **Manuscript-wide consistency.** Pick one convention and keep it across the whole paper: italic or roman for "e.g."/"i.e.", hyphenation ("pretraining" vs. "pre-training", "GPT-4" vs. "GPT 4"), sentence-case capitalization (after colons and in table headers and figure labels), and math mode (`$82.8$`) versus plain text (`82.8`) for numbers (tables may follow a separate consistent style from body prose).

## Converting informal notes

| Note | In the paper |
|---|---|
| "seems to" | First decide what the evidence is. A measurement: state it with its number and the tested conditions. An interpretation of indirect evidence: one calibrated verb. Never turn an observed range into independence, causality or generality. |
| "not confirmed", "not run yet", "further experiments needed" | Omit; Notes to author. |
| "mixed" | Exact numbers with their condition (`results.md`, weak results). |
| "probably because" | A mechanism only when an analysis supports it ("is consistent with …"); otherwise omit the cause and keep what the result implies. |
| "baselines are bad" | The specific shortfall of the closest work, cited. |
| "minor detail" | Methods triage (`methods.md`): routine or environment. |

## Limitations without report register

Limitations are boundaries of the evidence, stated where they matter: beside the claim they qualify when they change it, and in the Discussion or the Limitations section a venue requires.

- Report: "Finite systems have not yet been tested."
- Paper: "All simulations use periodic boundary conditions, which limits the evidence for finite systems."

Rephrasing a limitation must not add a failure mechanism, a necessity claim or a remedy that the evidence does not contain.
