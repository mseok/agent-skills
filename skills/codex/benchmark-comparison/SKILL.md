---
name: benchmark-comparison
description: Set up, re-aggregate or audit a benchmark comparison between models, methods, checkpoints or settings before any number is reported or plotted. Use when the user asks to compare, re-evaluate, aggregate, bootstrap, rank, rebuild a results table or figure, or check reproducibility. Not for a single run's status or for manuscript prose.
---

# Benchmark comparison

A comparison is only as good as its matched conditions. Most corrections in this area are about population, selection rule, evaluator version, and aggregation rather than arithmetic.

## 1. Pin the basis before computing

Read the project's facts file (or recorded decisions) and write the comparison basis as a table in the working folder before running anything:

| item | value | source |
|---|---|---|
| factor of interest | one factor | user request |
| population and splits | exact ID list or manifest path per cell, with count | manifest file |
| checkpoints and model aliases | name, path, date | facts file |
| evaluator and version | tool, version, settings | facts file |
| budget and seeds | candidates per target, seed pairing, sampling budget | facts file |
| selection rule | confidence-selected, oracle, best-of-N, first (with deterministic tie-break: seed, then sample index) | per method |
| metric and direction | name, higher or lower is better, denominator | facts file |
| missingness | drop, impute, report separately | user decision |
| authoritative reference | latest collaborator-posted table, figure or method note, with date and location | project record |
| analysis parameters | value and why (tool default, literature, or convergence check with n) | facts file / code |

Settle factual rows from the files first, then ask any remaining unknown choices in one round with a recommendation; never fill from memory. In a data × method 2×2, fix the population on the new-data × new-method cell unless the user says otherwise ("old" means published numbers). Mark exactly one cohort per benchmark as current in the manifest. Before building more than three test items for a skill, prompt, or benchmark, write down the target, given/withheld inputs, metric, and one sample item in the working folder, ask one yes/no confirmation question, and have a second reader check for leaked answers before running.

## 1b. Before scaling up from pilot to bulk runs

Exploratory runs and small pilots (`n = 2..3`) should start fast without ceremony. Before scaling a pilot into a bulk multi-arm or expensive run, do three lightweight checks:

1. **Arm parity and `$0` floor table:** print every arm's model, reasoning effort, retry limit, budget, and local tools (e.g. RDKit, Python scratchpad) side by side alongside a `$0` uniform-random (or trivial heuristic) floor. Fix unintended asymmetry or sub-random baselines before launching paid runs.
2. **Pilot null control and 3-sample inspection:** include at least one cheap null/reference arm (`blind`, `shuffled`, or a vanilla tool-using agent) on the small pilot, and inspect 2–3 raw task inputs and ground-truth labels directly before scaling up.
3. **One isolated code audit:** before committing bulk spend, have a fresh read-only reviewer inspect curation/oracle code and each baseline's core function for leaks or bugs (`check_results.py` and `check_auc.py` leave raw inputs and baseline code unchecked).

## 2. Compute with receipts

- Derive membership from the manifest; never hardcode a historical count. Report the population of every cell (`n` per method per subset) in a denominator table next to the results. When a cohort shrinks, report what was removed (counts, IDs) separately from why (with a cited message, commit, or document; otherwise state `unknown`).
- Recompute every reported number from raw outputs per the benchmark's own evaluation definition; label each table and figure with checkpoint, evaluator version, cohort size, and selection rule. Report primary endpoints before favorable secondary metrics; numbers copied from chat, Slack, slides, or older figures appear only in panels labelled provisional.
- Preserve source, run, metric direction, numerator, denominator, and dependency unit through every aggregation.
- State for every column which pipeline stage produced its values, that stage's output folder, its identifier, and the rule for choosing among multiple rows per item. Undeclared duplicate rows or ragged files are a refusal, not a silent pick.
- Keep data, selection/aggregation, evaluator, and cohort as separate axes; changing one is a different experiment and gets its own row, never a silent switch.
- Label oracle or best-of-N selections in the table and legend (never under a bare model name beside confidence-selected baselines; if the user explicitly requests a bare model name, note the mismatch once, comply, and keep the selection rule in captions/legends). When proposing a new or redefined metric, state how it relates to existing metrics and what claims it cannot support before showing rankings.
- Seed subsets and bootstraps use the same seed pairing across methods; state the unit of every count (targets, seed combinations, complexes).
- Input preparation follows each model's official pipeline: before claiming prepared inputs match official handling, run that model's installed loader or featurizer on the prepared inputs and compare features (cite the code read, not doc summaries).
- When implementing a metric locally rather than calling the benchmark's library, test it against an independent slow reference over exhaustive small inputs and random larger inputs.

## 3. Verify before reporting

- **Full recomputation for deliverables:** For any table or figure going into a report, manuscript, deck, or decision (or quoted outside the working folder), recompute every cell from raw per-item files against a SHA-256-pinned spec:
  - `python3 -I -B <skill folder>/scripts/check_results.py <spec.json> --approved <sha256>` (per-item means)
  - `python3 -I -B <skill folder>/scripts/check_auc.py <spec.json> --approved <sha256>` (rank statistics such as active/decoy AUC)
  Bind each column to its stage's own output (`verified_against`) whenever reachable. Report what recomputation could not cover (declared metric direction, unreached stages, spec alignment) plus raw value ranges and any below-chance column means.
- **Comparison against prior numbers & defects:** Reproduce or reconcile against the latest collaborator-posted numbers for the same benchmark before calling text manuscript-ready (label provisional until explained, and search captions/READMEs/SI for documented exceptions before flagging a defect). Flag any difference from a manuscript or prior figure on line 1. When a defect is found in scoring, extraction, or aggregation code, log it in the project facts file in the same turn with affected tables and delivered artifacts, and ask one yes/no question about auditing affected deliverables.
- **Verification receipt:** Write a short receipt (`basis`, `cohorts`, `panels`, plus `full_recomputation` spec metadata when full recomputation ran, or `spot_checks` >= 2 raw-output entity traces for routine mid-run checks where writing a full spec is skipped) beside outputs and run `python3 -I -B <skill folder>/scripts/check_comparison_receipt.py <receipt.json>` (`--manifest <ids>` when available) until exit `0`. The receipt is a readable summary of declarations, not a substitute for full recomputation.

## 4. Deliver

Draft the table or figure in the working folder with a versioned name; show it inline; apply to a manuscript or shared deck only on explicit instruction (`paper-writing`, `nature-figure`). Record the comparison as a milestone with `research-workflow` when it changes a judgment, and as an `experiment-ledger` entry when it is a terminal comparable result.

Before editing this skill itself, read `references/user-decisions.md`.
