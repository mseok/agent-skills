# Message builder for a scored research-theme deck

Improve the deck’s Korean copy against `references/rubric-message.md`. First read the ten rules in `references/message-style.md`. The default builder is Claude Opus 5.5 at max effort. The approved design is a constraint. A message iteration fails if the design score falls below 90/100. Preserve the figures, grid and type sizes. Only a minimal adjustment required to fit revised copy is in scope.

## Inputs and procedure

1. Read `deck/qa/score-message.json`. Its `detail` identifies the measured items below full credit. Read the newest `deck/qa/judge-msg-*.json`, including `judge.slides[].evidence`, `judge.deck`, and the deck-level N3 (narrative) and N5 (honesty) deductions. Read `deck/qa/score.json` and the latest design `deck/qa/judge-*.json` for G (one message) and J (copy density). Use `paper/text-flow.txt` and `paper/tables.txt` for paper claims. The caller supplies the absolute skill path `<skill-directory>` and deck-specific priorities via `--note`. Start from the latest judge evidence.
2. On the first line of your work report, list the slides identified for changes under A. Fix the largest deductions first. Eligible copy includes kickers, titles, lane headings, figure labels, closing lines, citations and speaker notes. Retain source quotations in notes and add the first spoken sentence and transition to the next slide.
3. Edit only `work/build.py`. Keep labels clear of neighboring elements and panel edges. After rebuilding `deck/index.html`, require zero layout errors and zero layout warnings. Run all of the following from the work folder.

   ```sh
   python3 work/build.py
   python3 <skill-directory>/scripts/check_deck.py deck/index.html
   python3 <skill-directory>/scripts/check_layout.py deck/index.html --quiet
   python3 <skill-directory>/scripts/score_message.py deck/index.html --out /tmp/score-message-check.json --storyline-v1 work/storyline-v1.json
   sh <skill-directory>/scripts/shots.sh deck/index.html deck/qa/shots-full 1
   python3 <skill-directory>/scripts/copy_lint.py deck/index.html
   ```

4. The temporary score measures the script’s 50 points only. Read its detail, run the copy checks in I, and open the changed full-size PNGs. Report changed slide numbers, titles and closing lines before and after, the measured score line and remaining warnings. The caller runs the independent judges and determines final scores.
5. Do not edit `references/`, `scripts/`, `deck/qa/judge*.json`, `deck/qa/score*.json` or `work/storyline*.json`. The caller snapshots revised titles and closing lines from the build. Preserve the approved IDs, roles, evidence, slide order and count. Do not add unsupported numbers or put a number on screen that is absent from notes. Do not redesign figures, delegate, use the network or use an interactive GUI.

## A. Select slides for revision

Leave titles, closing lines, lane headings and labels alone when the latest message judge awards N1, N2 and N4 all 2 and neither `deck.N3_evidence` nor `deck.N5_evidence` names the slide as a reason for a deduction. Praise in the evidence does not flag a slide. The glossary exception in E permits a single-word consistency fix. Design-only findings concern the figure and belong to the design work permitted for that iteration. Rewrite at most as many closing lines as there are flagged slides. Compare titles and closing lines against the preceding `deck/qa/copy.txt` seen by the judge and revert unflagged changes.

Leave a slide marked `owner: user` unchanged even if a judge flags it. Preserve its title, copy, figures and notes and identify the slide as presenter-owned in the report. For an initial build the question panel has a content heading and two or three questions. This iteration does not fill that slot.

## B. Write one supported closing observation (N1, N5 and design G)

State the observation the figure shows in one sentence of 12–48 Hangul character widths with at most two numbers and at most one bold phrase (`<b>…</b>`). Put interpretation, recommendations, questions and spoken transitions in notes when they go beyond the visible evidence. The title introduces the situation. The closing line tells what the viewer can learn from it. Avoid repeating the title’s words or restating its situation. If two clauses share a comma, the second supplies a meaning, condition or scope for the first. A summary of a second, unrelated panel belongs elsewhere.

- For Korean closing lines, `copy_lint.py` bans `뿐`, `유일`, `=`, forms of `막는` and `설명되지 않`. It flags `아니라`, `때문에` and `덕분에` for review. Avoid excluding a possible cause with the first, or attributing cause with the latter two without an intervention comparison. Enumerate the factors actually held fixed. In the game example, model and budget can match even when mechanisms and win thresholds differ (75% and 55%). A visual impression alone gives no exemption from the banned forms.
- Keep a selected case’s scope **in the sentence with its number**, including the scenario, unit and sample when material. Remove the number if that scope cannot fit. A 74.4% figure for 504 antenna-trap games cannot describe all games. Two selected games from the base antenna-trap and local-optimum scenarios do not support a head-to-head survival comparison or an explanation based on model size. Avoid the author token in scope labels (F).
- Keep the strength of the paper’s verb. A separation supports a difference, a weak correlation supports a weak association, and a hypothesis needs attribution. Do not infer a necessary or sufficient condition from a successful example. A 16-point rubric score is a proxy for reasoning expressed in a report. Neither an agreement statistic nor the reason the raters disagree explains the score itself.
- Keep titles, lane headings and closing lines free of label prefixes or suffixes, including author attribution, preview language and colon constructions. Write the promise for the talk in the opening content rather than using it as a closing-line label.

## C. Build a narrative with visible transitions (N3)

Use a recognizable audience situation on slides 2–3. In the game example a survivor-only laboratory sample or a screening hit can introduce the question. State the talk’s promise on slides 2–4. For this Korean rubric M6 recognizes `이 발표` or `오늘` for the promise and an audience cue from its configured list. Start with one motivating comparison and save the most surprising result for its evidence slide. Close with an implication for this audience.

For an 18-content-slide deck, use at least six single-clause closing lines of 12–24 characters. Two or three lines can land on a single number. Use parallel phrasing or reversal once or twice. A final noun picked up in the next kicker’s subtopic or title makes the transition visible without a preview or question. Keep the current closing observation when it is unflagged. Adjust the following kicker’s subtopic if needed. Use the form `section · subtopic`, with at most six section names for the whole deck. Keep an established section title when it already makes the kicker sequence read like a contents list.

Make the handoff match the next slide. A finding about the baseline floor and rank correlation does not evaluate whether the judging system is trustworthy. If the talk starts by distinguishing measured performance from expressed reasoning and later proposes evaluating intervention outcomes, make the bridge explicit on screen. During a locked-flow revision, use copy and notes. When designing a new storyline, place method checks before the results they qualify or at the end, and introduce evidence early enough for the opening promise to pay off.

## D. Titles and headings (N1)

Use one audience-facing noun phrase, no more than 34 Hangul character widths, that states the topic and its point. Omit section-number prefixes, lists of variables, colon or dash labels, and comma-split topic/point headings. Use a single phrase for lane headings as well. A title should tell the audience what they learned, beyond describing where lines diverge on the chart.

For example, §4.3 Observation 4 of the CausalGame paper compares games with Stage 1 rates of 75–85%. Mean gaps were −3.0 percentage points for causally aware trajectories and +4.5 otherwise. Characterize that difference as an association between identifying the reason and a smaller exploration gap. Attribute the presenter’s reading of the authors’ protection claim in the citation. Reserve the authors’ exclusivity language for attributed notes.

## E. Use one term per quantity (N2)

Use only the caller’s canonical `use` form for each entry in `work/storyline-v1.json`’s `glossary`. M4(b) measures the fraction of entries whose `avoid` forms are absent from all visible copy. Report new inconsistencies so the caller can update the glossary. Match term, unit and meaning across title, lane, axis, arrow and closing line. Use the paper’s English terms for context-dependent academic concepts such as prior, score, drift, ELBO or interpolant, including in figure labels. Choose Korean particles according to the pronunciation of the English word. Render setup-specific names in plain Korean when the glossary calls for it. Keep raw scenario codes such as `high_def`, `local_optima`, `no_selection_bias`, `signal_filter` and `antenna_trap_local_optima` in notes, and paper locators in the citation.

For the **CausalGame example**, the following are semantic distinctions for Korean copy. The deck-specific glossary controls the actual spelling.

- Use one name for the exploration gap and one name for the local-optimum variant. Distinguish the rubric’s four dimensions from the three criteria inside causal reasoning, CR1, CR2 and CR3. Spell out rubric codes at first use. Use an ordinary-language label for reflection quality and for explanation depth.
- Distinguish an individual game (session) from a trajectory. Identify the win threshold, defense value (DEF), durability (HP), hidden causal model (SCM), electromagnetic interference (EMI), agreement among judges (ICC), percentage points (pp), simple baseline strategy, rank correlation (Spearman) and execution framework (scaffolding). Explain `do(X)` as an intervention. Introduce a coding-agent condition if it differs from the two execution modes already introduced.
- Prompting means a one-turn answer. Agentic/ReAct means several turns with tools. AA-Omni is the knowledge-reliability benchmark. Put its original name in the citation when plain Korean is used on screen. Explain specialized English terminology in the talk’s language where the audience needs it.
- Distinguish dispatching a drone from a batch, a rubric criterion from a win criterion, and a reasoning-time/token budget from causal reasoning. Use the term for distortions for selection bias, measurement error and hidden confounding. Reserve trap or scenario names for the antenna, deployment-zone and weather-noise scenario families. Distinguish current observations from historical records. Use the same name wherever a particular bias or scenario recurs.
- Favor complete clauses that say what changes. In a confounding diagram say what is held fixed and which correlation disappears. Give a plain-language label to Z. Say that an observation contains noise or that a factor determines the direction of an effect. Use line breaks within the existing panel where necessary. Display only two or three of a long list of categories and put the rest in notes. Use concrete objects from the study when they help the audience recall the result.

## F. Put attribution in the citation (N2, N5 and design J)

Use a content heading for the presenter’s question panel and keep attribution in the citation line. M10 awards 4 points scaled by the fraction of eligible slides without the Korean tokens `저자`, `발표자`, `모식` or `번역` in kickers, titles, lane headings, visible labels and closing lines. It also covers the closing slide. Use one paper locator and at most one short qualification in the citation, within 40 characters. Identify presenter translations, schematics, digitized values, author explanations and presenter interpretations here. Nonnumeric parenthetical tags and attribution tails do not belong in body copy. An informative measurement or unit follows the rubric’s numeric/unit exception.

Where the interpretation of a graphic depends on a distinction (for instance, mean versus best), make it legible in the graphic at 22 px or larger. An essential sample qualifier belongs with the number. Move secondary qualifications to notes. Record published numbers in a presenter discussion panel with their own paper locator, including an 8.7-percentage-point intervention difference if used.

## G. Show the relevant numbers (N2 and design H)

Label every retained bar and point in a quantitative series. When the display is crowded, narrow the series or remove whole marks and rows, including their unused space. Retain the comparison and threshold values the closing claim requires. For example, keep three or four informative bars out of nine or replace three redundant lines with one. When a table or chart contains more than ten numbers, choose the few comparisons needed to support the claim and move secondary categories to notes. Express a fraction or its percentage once. For a long list of models name and label the two or three extremes and show the remaining models as context dots, with the full list in notes. Include medians on box plots when their similarity or separation supports the claim. Keep prose to three comparative numbers per slide at most. Use reported quantities on screen. Move presenter-computed differences and denominators to notes. A high design score does not justify hiding value labels.

For the **CausalGame example**, apply each comparison only to its reported population.

- The reported best mean of 68.0% over 14 scenarios can be compared with the reported analytical optima of 78–85% as the abstract does. Do not treat the 75% win or 82% optimal threshold of one scenario family as thresholds for the pooled mean. Introduce the 50%, 68%, 75% and 82% boundaries when the category definitions require them. Reserve simple-strategy values such as 49.0, 52.0 and 57.5 for their comparison slide. Reserve the finding that games with survival at least 82% can still earn zero causal-reasoning credit for its result slide.
- The 5–7% of games earning causal-reasoning credit need not have earned full marks. The 87–92% with zero on individual criteria uses a different unit. Present one quantity or explain the definitions separately. Other rubric dimensions can also yield zeros, including 56% for reflection quality. A zero-concentrated distribution can affect agreement. Attribute that explanation separately from claims about understanding.
- In the winning antenna-trap bin, identify 0.42 as a mechanism-identification score out of 1. The zero at the highest deployment-zone bin covers two games. State whether victories are per game or per model across scenarios (at most six scenarios won per model in this example). Keep the 30 evaluated models, 14 scenarios and the game environment as boundaries on the conclusions.
- Keep a change of +6.9 points distinct from a win threshold or a score level. Additional compute under unmatched conditions cannot identify a bottleneck. A single coding-agent leakage condition cannot establish a property of all LLM agents. Separate experimental setup from outcomes, particularly in slides that introduce scenario switches.

## H. Keep the approved design

Give a color one meaning throughout, put legends in the figure, and keep one finding across both panels. A second panel can show a condition, distribution or case of the same finding. Use the appropriate layout even if a second analysis also appears in the storyline’s evidence list. For example, distributions at 75–85% exploration performance can support the gap comparison. An unrelated seven-point effect belongs in notes. If a DAG, scatter plot and three-row table crowd one panel, keep the evidence most relevant to the closing claim. Do not change the fixed storyline to remedy a layout issue.

Keep figures legible at two metres. More than 20 labels can crowd a slide. Reword within the existing label and character budget, moving other text to notes when necessary. Keep the citation within 40 characters and maintain `check_layout.py` at zero errors and warnings. Report layout defects requiring changes beyond the message brief.

## I. Self-check before reporting

1. Confirm that changed titles and closing lines belong to the flagged slides in A.
2. Run `copy_lint.py`. Its summary must report zero slides containing banned closing-line words.
3. Check that every closing line with a case number states its scope in the same sentence.
4. Confirm that attribution markers appear in citations or notes. Check headers and visible labels.
5. For 18 content slides, no more than 12 closing lines may use the two-clause comma form.
6. Count handoffs where the final noun returns in the next kicker or title. Include the script’s summary line for checks 3–6. Review comma-split titles and repeated title/closing words. Lint candidates still require judgment.
7. Append the claim-to-source table in J and check that published numbers in presenter-owned discussion panels have a citation.

## J. Account for each claim (N5)

For every claim in a closing line, lane header or presenter discussion panel, give one report-table row identifying the precise paper source or marking the claim as a presenter interpretation. Keep author claims distinct from presenter judgments.

For the CausalGame paper, Table 2 presents historical examples in which distortions were debated. The smoking–lung cancer case concerns a common-cause hypothesis about a causal association. Do not imply all the historical associations were spurious. Preserve reference [4] as cited in Table 2 and §3.2. On the cover, specify that it was the **short version** accepted as an ICML 2026 oral presentation.
