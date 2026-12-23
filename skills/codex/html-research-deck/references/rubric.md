# Research HTML deck design rubric (100 points)

Score the research theme with `scripts/score_deck.py`. Measurement contributes 60 points and independent visual judgment contributes 40. A valid score of at least 90 is ready for user review. Content slides exclude slide 1 (cover) and the final summary. Only criteria A, B and F apply to the cover and summary.

## Measured criteria (60 points)

| Code | Criterion | Points | Measurement |
|---|---|---:|---|
| A1 | Grid, closing line, citations and Korean endings | 5 | Award 5 for zero errors from `check_deck.py`, otherwise 0. |
| A2 | Rendered layout | 10 | Multiply 10 by the fraction of content slides with zero errors or warnings from `check_layout.py`. Check out-of-panel text, collisions, lines crossing text, shapes crossing borders, centered text in boxes and panel fill. Top and bottom gaps differ by at most 24 px and are at most 80 px. Measure contrast against the actual background of the panel. |
| B1 | Scene text at least 22 px | 6 | Let r be the fraction of text runs below 22 px after exceptions. Gray reference text in `#9AA5B1`, `#8A96A3` or `#66727F`, and text in dense chart panels with more than 40 runs, may be as small as 19 px. Award 6 if r = 0, 5 if 0 < r ≤ 0.02, 3 if 0.02 < r ≤ 0.05, otherwise 0. |
| B2 | Absolute 19 px floor | 2 | Award 0 if any scene text run is below 19 px, otherwise 2. |
| B3 | One-line closing line and title of at most two lines | 2 | Award 2 when there are no `closing-wraps` or `html-overflow` findings, otherwise 0. |
| C1 | At most three commentary lines per panel | 6 | Multiply 6 by the fraction of compliant panels. Count free text runs spanning at least 40% of the panel's inner width. Exclude lane headers, gray reference notes, runs in the drawing's vertical span and headings directly above a shape within 30 px. |
| C2 | Commentary length | 6 | Multiply 6 by the fraction of content slides with at most 220 commentary characters, excluding spaces. |
| D1 | Figure extent | 6 | Multiply 6 by the fraction of content slides with at least one figure panel where the bounding box of the non-text drawing and its labels covers at least 30% of the inner panel area. |
| D2 | Decoration | 4 | Deduct 1 per violation type found in HTML/CSS, down to 0. Check colored quote bars or callouts, gradient text, letter-spaced capitals, colored progress bars and animated canvases. |
| E1 | Citation line | 4 | Multiply 4 by the fraction of content slides with a source locator such as §, Table, Fig., Appendix or Observation in the citation line. |
| E2 | Speaker notes | 4 | Multiply 4 by the fraction of content slides with at least 200 characters of notes including a source token and the source of the numerical claims. |
| F | Research theme | 5 | Deduct 1 per violation type. Use a plain white stage with figures placed directly on it, outlined cards for single items, an outlined closing-line card, kicker and h2, Pretendard and static SVG scenes. |

## Judged criteria

Use a separate model run that did not build the deck. Use the fixed comparison judge `claude-opus-5-5` at `max` effort across builders. Give it the full-resolution slide PNGs and the visual judging instructions and criteria only. Score G, H, I and J for every content slide from 0 to 2. A 2 meets the criterion, a 1 has one visible defect and a 0 has two or more defects or misses the point. Record the slide number and an observation supporting each judgment. Unsupported scores are invalid.

| Code | Criterion | Points | Evidence |
|---|---|---:|---|
| G | One message per slide | 10 | The h2 gives the topic, the closing line states the finding and the figure supplies evidence for that specific claim. Multiply the mean by 5. |
| H | Textbook-quality figures | 14 | Use consistent shapes and colors for recurring actors, a change label on each arrow, attached arrowheads and a mechanism that reaches its outcome or effect. Draw charts from numbers and show the key value. Show the equation when presenting a definition or derivation. Deduct for generic chains of boxes with only stage names. Multiply the mean by 7. |
| I | Layout | 8 | Check consistent margins, balanced panels, overlaps, cramped areas and empty bands. Place figures on the white stage, use outlined cards for single items and align the content's left edge with the title. Keep one relation on one line when it fits. Distinct equations may occupy separate lines. Deduct for large frames around figures or decorative quote bars, gradients and accents. Multiply the mean by 4. |
| J | Readability at 2 m | 8 | The audience can read the key value and claim at 2 m. Copy is light, without lines of tiny detail. Multiply the mean by 4. |

## Scoring integrity

1. Record SHA-256 for this file, `score_deck.py`, `judge-prompt.md`, `check_layout.py` and `check_deck.py` in the score file. Compare with the hashes frozen at the start of the goal. Mark a changed hash invalid. Obtain user approval for a rule change and reopen the goal before scoring under the new rules. Keep weights and thresholds fixed during improvement.
2. Preserve the independent judge's raw result in `qa/judge-<timestamp>.json`. The builder may neither write nor edit judge files.
3. Preserve the approved slide count, `work/storyline.json` approval's `flow_sha256` and per-slide titles in a design iteration. Keep each slide separate.
4. Use numbers from the paper's tables or text. Rerun `fact_check.py` on each iteration. Resolve an open finding only with evidence. Include the source in the notes before putting a number on a slide.
5. Preserve the closing claim when shortening copy. Explanatory detail may move into notes, but the figure must still support the claim for G.
6. User review is the final approval.
