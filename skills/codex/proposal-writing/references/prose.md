# Proposal prose (Korean and English)

Paragraph-level writing, polishing, diagnosis and source-vs-revision wording checks for Korean and English research proposals. Use this guide standalone for passage requests and during narrative drafting or polishing inside `proposal-writing` (including assigned institutional sections).

## Choose the operation requested

- **Draft from notes.** Establish what this paragraph needs to tell the reviewer. Group facts by actor, action, object, condition and purpose. For a motivation paragraph, keep the general problem at its original scope, then introduce the applicant's particular example. For a joint procedure, start with what the partners record or do together and follow those observations to their intended use. The order of a list of notes carries no such instruction. Follow the author's emphasis if specified. When matching a supplied writing sample, borrow its progression and voice; ground the new claims in the notes for the new passage. End on the last supported point; never invent a question, motivation or next step.
- **Polish a draft.** Read the whole paragraph and give it one natural edit. Reorder clauses, split a long sentence, or leave an effective phrase alone. Keep qualifiers and their referents together. Distinct work packages can stay in separate sentences. Use the source to decide whether a result from one informs another.
- **Diagnose only.** Point to the exact phrase, describe the reading problem, and suggest a local alternative if the evidence supports one. Preserve the author's text. Use the language-specific examples in `references/patterns.md` to distinguish a useful technical expression from a generic one.
- **Verify an edit.** Compare the source or notes and the revision, claim by claim. Check actor, action, recipient, timing, quantity, unit, comparator, negation, uncertainty and scope where they carry meaning. A responsibility to record a decision does not confer authority to make it. Check which evidence is being updated, which evidence is being used, and for which decision. Quote the mismatch and its consequence. If the source is ambiguous, preserve its wording or flag the interpretation. With only a draft, limit findings to the prose and identify any factual question that needs a source.

## Write and check

- **Voice and modality.** In an individual English proposal, distinguish what the applicant has done, what collaborators do, and what the applicant proposes. Keep each sentence's modality aligned with its source: describe planned work prospectively in the applicant's voice and reserve completed tense for evidenced results.
- **Korean phrasing.** Let a finite verb carry the action where a list of nouns obscures it, and keep at most one middle-dot (`·`) list per sentence. When converting notes into prose, preserve the role marked by labels such as 대상, 근거 and 수단. Reread the verb with its particle: changing a direct object marked 을/를 into a means marked (으)로 assigns a different role to the same noun.
- **Domain terminology.** In either language, prefer the field's terms for what will be measured, compared or decided. Keep software terminology (`pipeline`, `workflow`) only when software is the object of the work or when an implementation detail affects interpretation.
- **Evidence re-read.** After drafting or polishing, reread against the supplied evidence once. Compare each connective and main verb with the source ("Measure A before choosing B" establishes order; claiming that A guides B also requires evidence of a decision rule). Preserve uncertainty about prior work without inventing a history. Keep each number attached to its entity and each hedge attached to its claim.

## Literal anchor check

For two text files with many numbers or protected labels, run `scripts/check_anchors.py`:

```sh
python3 -I <skill folder>/scripts/check_anchors.py source.txt revision.txt --protect 'Aim 2'
```

It compares digit strings and explicitly supplied phrases. Equal counts still require checking units, signs, ownership and meaning in context.

For a draft or polish request, return the passage in the requested format. For diagnosis or review, return findings and any requested repairs; if the supplied evidence supports the draft, say which aspect was checked and leave the wording alone.
