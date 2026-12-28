---
name: benchmark-comparison
description: Set up, re-aggregate or audit a benchmark comparison between models, methods, checkpoints or settings before any number is reported or plotted. Use when the user asks to compare, re-evaluate, aggregate, bootstrap, rank, rebuild a results table or figure, or check reproducibility. Not for a single run's status or for manuscript prose.
---

# Benchmark comparison

A comparison is only as good as its matched conditions. Most user corrections in this area were about population, selection rule, evaluator version and aggregation, not about arithmetic.

## 1. Pin the basis before computing

Read the project's facts file (`PROJECT_FACTS.md` or the task-state `decisions`) and write the comparison basis as a table in the working folder before running anything:

| item | value | source |
|---|---|---|
| factor of interest | one factor | user request |
| population and splits | exact ID list or manifest path per cell, with count | manifest file |
| checkpoints and model aliases | name, path, date | facts file |
| evaluator and version | tool, version, settings | facts file |
| budget and seeds | candidates per target, seed pairing, sampling budget | facts file |
| selection rule | confidence-selected, oracle, best-of-N, first | per method |
| metric and direction | name, higher or lower is better, denominator | facts file |
| missingness | drop, impute, report separately | user decision |
| authoritative reference | latest collaborator-posted table, figure or method note, with date and location | project record |
| analysis parameters | value and why (tool default, literature, or convergence check with n) | facts file / code |

Settle factual rows (which inputs, seeds and variants exist per dataset and how they correspond) from the files first, then ask any remaining unknown choices in one round with a recommendation; do not fill from memory. If the facts file does not exist, create it from the answers and record it in the task state so the next thread reads it.

## 1b. Before scaling up from pilot to bulk runs

Exploratory runs and small pilots (`n = 2..3`) should start fast without ceremony. Before scaling a pilot into a bulk multi-arm or expensive run, do three lightweight checks:

1. **Arm parity and `$0` floor table:** print every arm's model, reasoning effort, retry limit, budget and local tools (e.g. RDKit, Python scratchpad) side by side, alongside a `$0` uniform-random (or trivial heuristic) floor. Fix any unintended asymmetry or sub-random baseline before launching paid runs.
2. **Pilot null control and 3-sample inspection:** include at least one cheap null/reference arm (`blind`, `shuffled`, or a vanilla tool-using agent) on the small pilot, and inspect 2-3 raw task inputs and ground-truth labels directly before scaling up.
3. **One isolated code audit:** before committing bulk spend, have a fresh read-only reviewer inspect the curation/oracle code and each baseline's core function for leaks or bugs (`check_results.py` and `check_auc.py` explicitly leave raw inputs and baseline code unchecked).

## 2. Compute with receipts

- Derive membership from the manifest; never hardcode a historical count. Report the population of every cell (n per method per subset) in a denominator table next to the results.
- Recompute every reported number from raw outputs per the benchmark's own evaluation definition; label each table and figure with checkpoint, evaluator version, cohort size and selection rule. Report primary endpoints before favorable secondary metrics; numbers copied from chat, Slack, slides or older figures appear only in panels labelled provisional.
- Preserve source, run, metric direction, numerator, denominator and the dependency unit through every aggregation.
- State for every column which pipeline stage produced its values, with that stage's output folder, the identifier that reads it, and the rule for choosing among several rows per item (smallest/largest of a named column, and the statuses a row must have). Undeclared duplicate rows or ragged files are a refusal, not a silent pick: a merged score file that mixes stages hides which input a column was computed on, and recomputing the table cannot see it.
- Keep data, selection or aggregation, evaluator and cohort as separate axes; changing one is a different experiment and gets its own row, never a silent switch.
- Label oracle or best-of-N selections in the table and legend, and never under the bare model name beside confidence-selected baselines. When asked to look for alternative metrics or subsets, keep the full list of variants tried and report the one adopted with the rest.
- Seed subsets and bootstraps use the same seed pairing across methods; state the unit of every count (targets, seed combinations, complexes).
- Input preparation follows each model's official pipeline; cite the code read, not the documentation summary.
- When the metric is implemented here rather than taken from the benchmark's own library, test that implementation against the written definition with a slow independent reference over exhaustive small inputs and random larger ones, not against a handful of examples. On 24 blind bugs, examples caught 5, property laws 18 and definition comparison 22.

## 3. Verify before reporting

- Recompute every cell from the raw per-item files, not a sample of cells, with a checker that reads those files and an approved spec pinned by its sha256: `python3 -I -B <skill folder>/scripts/check_results.py <spec.json> --approved <sha256>` for a table of per-item means, `check_auc.py` for a table of rank statistics such as active/decoy AUC (a rank statistic is not a weighted mean of per-item values, so it needs the second checker). Spot-checking two cells caught 10 of 160 planted mistakes; recomputing every cell caught 160 of 160 with no false refusal in 60 honest projects. Bind each column to its stage's own output (`verified_against`) whenever that stage's raw files are reachable; nothing else detects a column described as computed on the wrong input.
- Compare against the previously reported numbers for the same cell and explain every difference by one of the axes above.
- A result that differs from the manuscript or a prior figure is a finding to flag in the first line, not to absorb quietly.
- Write a short verification receipt (10-row basis, denominator/cohort counts with `removed_ids` and `removal_reason_source` whenever a cohort shrinks, panel comparator rows, spot checks, differences explained) beside the outputs and run `python3 -I -B <skill folder>/scripts/check_comparison_receipt.py <receipt.json>` (`--manifest <ids>` when available) until it exits `0`; a figure or table rebuild ships with that receipt and the exact data version. The receipt is the document a person reads; it is a record of self-declarations and never the check itself.
- Report what the recomputation could not cover, every time it passes: which direction of each metric was declared rather than verified, which columns were not read back from their stage, and whether the spec asks the right question. Print the raw value range per column and any column whose mean is below chance, so a mislabelled quantity or a flipped direction shows in the numbers.
- Apply this gate to a table or figure that goes into a report, manuscript, deck or decision, and to any number quoted outside the working folder. A spec costs about half an hour to write, so routine mid-run checks keep the cheap spot-check instead.

## 4. Deliver

Draft the table or figure in the working folder with a versioned name; show it inline; apply to a manuscript or shared deck only on explicit instruction (`paper-writing`, `nature-figure`). Record the comparison as a milestone with `research-workflow` when it changes a judgment, and as an `experiment-ledger` entry when it is a terminal comparable result.

## Verified additions (2026-10-17 audit)

- In a data × method 2×2, fix the population on the new-data × new-method cell unless the user says otherwise; "old" means the published numbers. The manifest marks exactly one cohort per benchmark as current; superseded cohorts appear only in the provenance document. When a population shrinks, report what was removed (counts, IDs) separately from why; the why needs a cited message, commit or document, otherwise say it is unknown.
- Selection rules state a deterministic tie-break (seed, then sample index), never file or completion order. If the user still asks for a bare model name on an oracle or best-of-N result, state the mismatch once, comply, and keep the selection rule in every exported caption and legend.
- Before saying prepared inputs match a model's official handling, run that model's installed loader or featurizer on every prepared input and compare its output with the intended features; until then the match is unverified. Preparing benchmark inputs for a comparison is in scope of this skill.
- Reproduce the latest collaborator-posted numbers for the same benchmark before calling any text manuscript-ready; until they match or each difference is explained, label the text provisional. Trace at least two selected rows to the evaluator's native per-item output and confirm the value belongs to the intended entity and reference copy ("reproduces the stored table" is not validation). Before calling something a defect, search captions, READMEs and the SI for a documented exception.
- When proposing a new or redefined metric, state whether it implies or is implied by an existing one and which claim it cannot support before showing rankings on it.

## Found defects (2026-10-17 audit)

When you find a defect in scoring, extraction or aggregation code, write it to the project facts file in the same turn with the affected tables, list the delivered work built on them (manuscript text, figures, handoffs to colleagues) and ask one yes/no question about auditing that work; a "rest not checked" caveat is not a finding.

## Test items before bulk building (2026-11-10)

Before building more than three test items for a skill, prompt or benchmark, write down in the working folder the target skill, what is given, what is withheld, what the outcome stands for and one sample item, and ask the user one yes/no question about that design. Before any run, a second reader checks the items for leaked answers. Read `references/user-decisions.md` before editing this skill.
