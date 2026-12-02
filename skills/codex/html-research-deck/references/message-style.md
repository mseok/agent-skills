# Copy for a Korean research seminar

Write the visible copy and speaker notes in Korean. A listener should be able to state the finding from the title and figure, and remember its significance from the closing line. Use `rubric-message.md` to score the copy and `rubric.md` to check that the design still works.

The public style reference is Yuanqi Du’s *A New Era of Molecular Simulation via Neural Samplers*. Its brief titles, sparse comparisons and figure captions illustrate how a research talk can carry an argument. Adapt the register to a third-person seminar when presenting another group's work.

## Shape the talk around the audience

- Open with a problem or familiar success the audience recognizes. On slides 2–3, connect it to their own data, methods or decisions. On slides 2–4, state what the talk will show, beginning the Korean promise with `이 발표` or `오늘`. Give each roadmap item a reason to listen.
- Introduce the problem, explain how the method or setting works, then order the findings so each makes the next intelligible. Identify the work and contributors where appropriate. A research talk can end with a synthesis, a conclusion, an open question and acknowledgments. The final substantive point should say what the work means for this audience.
- Give each body of related work one line for its contribution and one for its remaining limitation. Then state what the paper adds. Prefer this sequence to a long comparison table.
- When an agent is part of a method, name its action within the experiment, the cost or number of expensive evaluations, and one finding a researcher can interpret. Identify candidates that still require validation in the citation line.

## Write each slide

**Kicker.** Use `section · subtopic` with one spaced middle dot. Keep at most six sections. Read the kickers in order to check that they form an outline.

**Title.** Write a Korean noun phrase that joins the subject to the slide's point. Use at most 34 Hangul-width characters, counting each Latin letter or digit as 0.6 and formulas at their rendered width. A question can motivate the reasoning in the talk. Avoid section names with numbers, lists of experimental variables and score breakdowns as titles. Do not use a colon in a title, closing line, or lane header. Write one continuous phrase. A comma between two label-like fragments has the same defect. Use a dash prefix only rarely.

**Body.** Give a short bold label followed by one clause. Three to five such lines can carry a slide if distributed within the panel limits, or use one equation and one line explaining it. Keep any one panel to three commentary lines. Use visible equations for mathematical definitions and derivations.

**Closing line.** Give one observation supported by the figure or one result whose number carries the lesson. Use 12–48 Hangul-width characters, at most two numbers and at most one bold phrase. It should add to the title. Leave out role prefixes, rubric codes and paper locators. To bridge to the next slide, finish on a noun that recurs in its kicker subtopic or title. The closing line must still describe the current figure. Vary the rhythm with single clauses and lines ending in a number. Use comma-linked pairs of clauses on at most half the slides.

**Terms.** Keep context-dependent field terms in the paper's English spelling. For example, an interpolant trajectory describes an interpolated path, while a diffusion bridge conditions a diffusion on an endpoint. Use Korean for ordinary words, particles and predicates. Choose particles by the term's pronunciation. At first use, explain an unfamiliar term or symbol in a short clause. Translate setup-specific names and internal codes into ordinary language, and use one name per quantity throughout. Do not put a term definition or an attribution tag in parentheses. Parentheses carrying a number or a unit and parentheses in mathematical notation retain their usual meaning.

**Numbers.** Use the paper's printed values. Select a few comparisons, show their baselines and make the key value large enough to read. Across the kicker, title, closing line and lane headers, use at most three number groups per slide. Chart ticks are exempt.

**Sources and scope.** Put section, table and figure locators in the citation line. Use that line to distinguish schematics from measured results, values read from figure coordinates from printed values, and the cost of a reference calculation where relevant. For a seminar on another group's paper, attribute an interpretation, translation, hypothesis or analogy to the presenter in the citation line. Keep these attributions out of titles, lane headers, labels and closing lines. Preserve the strength of the paper's verbs. An association alone does not establish equality, exclusivity, prevention or exclusion of another cause. For numbers from only one or two examples, state that scope in the same sentence.

**Speaker notes.** Include the source of each number, the sentence the presenter can open with and a spoken transition to the next slide. Use natural spoken Korean in the notes and the noun-phrase convention in `korean-slide-copy.md` for the visible copy.

## Revise within the approved storyline

Preserve the slide count and the approved IDs, roles and evidence. Titles, messages, closing lines and transitions can change in a copy revision. Save the revised snapshot in `work/storyline.json` for user review. Keep numerical claims within the printed paper and add no new values when revising copy. Figure construction, grid and font sizes follow `design-system.md` and `rubric.md`.
