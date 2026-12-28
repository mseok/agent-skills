# Designing benchmark items

- Before building four or more evaluation items, record the target skill, the information supplied and withheld, what the outcome measures, and one sample item in the working folder. Ask one yes-or-no question about proceeding with that design.
- Before any evaluation run, have a second reader check the items for clues that reveal the answers.

# Verifying a reported table (2026-12-28)

- Recompute every cell of a reported table from the raw per-item files with `scripts/check_results.py` (per-item means) or
  `scripts/check_auc.py` (rank statistics such as active/decoy AUC), against a spec pinned by its sha256. Spot-checking two
  cells is no longer sufficient: on 160 planted mistakes it caught 10, and full recomputation caught 160 with no false
  refusal in 60 honest projects. `scripts/check_comparison_receipt.py` stays as the check on the written receipt, which is a
  record of self-declarations and never the check on the numbers.
- Declare each column's producing stage and bind it to that stage's own output whenever the raw files are reachable. This is
  the only check that catches a column described as computed on the wrong input, which was one of the two corrections in the
  2026-11-17 collaborator report and the one recomputation cannot see.
- When the metric is implemented in the project rather than taken from the benchmark's library, test it against the written
  definition with an independent slow reference, not with example cases.
- Apply this gate to tables and figures that leave the working folder; routine mid-run checks keep the cheap spot-check,
  because a spec takes about half an hour to write.
- Do not add contract-style prose (Requires/Ensures/Trusted guidance text) to this skill. An A/B over three hard items found
  no measurable difference: Opus 5.5 at medium effort passed 15 of 15 runs with and without it. The checker carried the
  effect, not the wording.

# Scaling up from pilot to bulk runs (2026-12-28)

- Do not add a heavy domain-specific pre-run JSON checker before exploratory runs or small pilots: a schema overfitted to
  discrete-pool benchmarks risks false alarms on legitimate domain correlations and slows down starting experiments.
- Place the lightweight check at the pilot-to-bulk scale-up boundary instead (`SKILL.md`, section 1b): print an arm-parity
  and `$0` random-floor table, include a cheap null/vanilla control on the small pilot while inspecting 2-3 raw task inputs
  and labels directly, and run one fresh read-only code audit of curation, oracle and baseline functions before committing
  bulk spend.
