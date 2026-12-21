# First-principles patterns for proposal decisions

Why experienced PIs make recurring structural, methodological and operational revisions to a first draft. Apply the underlying decision rule to the current project's own evidence; never copy generic placeholders into a proposal as commitments.

## 1. Separate a necessary proxy from the decision-relevant property

- **Why a PI intervenes.** Early computational or screening results often score well on a proxy (affinity, similarity, correlation, predictive accuracy on a surrogate benchmark) while failing to separate outcomes that matter for the actual decision (desired direction of effect, selectivity, toxicity or operating regime). Claiming the screen "worked" leaves the hardest scientific risk unaddressed.
- **What to write instead.** Name the specific failure mode that passes the proxy, specify the discriminator and experimental readout that resolve it, and evaluate whether adding that discriminator improves candidate selection over the proxy baseline under the same test budget. Treat predicted mechanisms as hypotheses until tested by the corresponding functional readout.

## 2. Preserve provenance and causal granularity in prior-knowledge models

- **Why a PI intervenes.** Aggregated graphs, curated databases or multi-step biological/physical models routinely conflate direct measurements with literature-cited claims, blur distinct compartments or actors, and drop experimental context (condition, dose/regime, time).
- **What to write instead.** Record provenance and context explicitly. When a downstream readout could arise from more than one causal pathway, specify paired observations that distinguish the competing explanations, and state how a marker-without-function outcome versus a function-without-marker outcome changes the next selection round.

## 3. Decouple critical-path bottlenecks with an early subset

- **Why a PI intervenes.** When wet-lab, fabrication or partner validation has long lead times or fixed calendar windows, blocking the partner until a complete, expanded computational screen finishes wastes months and creates unrealistic schedules.
- **What to write instead.** Check real inventory, assay availability, delivery lead time and repeat capacity before citing dates. Unblock an early pilot with immediately available inputs while expanded discovery continues in parallel, and keep computational delivery milestones explicitly distinct from partner-experiment dates.

## 4. Gate candidate handoffs on controls, real-world feasibility and actionable specs

- **Why a PI intervenes.** Listing model architectures without selection rules or ignoring real-world constraints (physical availability, achievable exposure/concentration, manufacturability, delivery, safety) produces candidates the experimental team cannot test or use.
- **What to write instead.** Benchmark early recovery and overall discrimination against property-matched controls; prioritize immediately testable inventory before broadening search; screen for practical feasibility and safety constraints upstream; and define each handoff as the concrete specification the recipient needs (candidates, target, expected direction/regime, test range and readouts) rather than a list of algorithm names.

## 5. Lock decision rules pre-pilot, preserve option spaces and gate disclosure

- **Why a PI intervenes.** Tightening prose often erodes operational rigor: moving a pass/fail threshold relative to a positive control from pre-pilot to post-hoc turns a confirmatory test into exploratory fitting; collapsing an optional follow-up into a mandatory deliverable (or silently dropping a fallback) alters resource risk; and softening an IP/regulatory prerequisite into "a discussion" leaves disclosure unguarded.
- **What to write instead.** Keep pre-specified success criteria locked before data collection; preserve explicit conditional branches (`if feasible`, alternative assays) as distinct options rather than obligations; and state IP filing, data-readiness or approval prerequisites as binding gates with named owners before public release.

## 6. Design fair, budget-matched tests under experimental bottlenecks

- **Why a PI intervenes.** When a partner can synthesize, fabricate or assay only a small fraction of proposed candidates, claiming method superiority without matching the candidate pool and test budget conflates modeling gains with selection luck or resource differences.
- **What to write instead.** Frame the rationale around the bottleneck decision (what to make or test next). Compare against current practice on the identical eligible pool and identical test budget, explicitly accounting for untestable proposals, and separate evidence for one modeling component (holding compute and pool fixed) from evidence for the joint workflow as a whole.

## Synthetic paragraph-level transition (domain-agnostic)

> "A proxy filter ranked both target-regime and off-regime candidates at the top, showing that similarity scoring alone does not separate the desired operating response. We therefore pair the filter with a directional discriminator and select an equal number of candidates with each strategy to compare the fraction confirmed in the target operating regime."

The final sentence is a proposed comparison; state it as a commitment only when the current project's design and resources support it.
