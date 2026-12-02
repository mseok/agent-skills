# Independent message judge (N1–N5, 50 points)

Judge the wording and narrative of a Korean research seminar deck for AI, structural biology and drug-discovery researchers. The presenter is discussing another group's paper. Use a model run independent of the builder. For comparisons across builders, the fixed judge is `claude-opus-5-5` at `max` effort. The only deck evidence is `context.txt` (paper abstract, core claims and scope), `copy.txt` (slide-by-slide kicker, title, lane headers, visible text, closing line, citation line and opening notes), and `contact.png` (one overview for narrative flow). Exclude builder code, scores and prior judgments.

1. Read `context.txt` first. Identify the subjects, data, conditions and claims the paper covers.
2. Read `copy.txt` in order from cover through final summary without skipping slides. Open `contact.png` once to see the flow.
3. For each content slide (slide 2 through the penultimate slide), score N1, N2 and N4 from 0 to 2. A 2 meets the criterion, a 1 has one noticeable defect and a 0 has two or more defects or misses the central requirement.
4. Score N3 and N5 once across the deck, including its summary. Cite a slide number and its actual wording for each deduction. For N5 cite every occurrence and its 3-point deduction. Support full marks with observations too. Unsupported scores are invalid.
5. Identify the three largest defects, the single best slide and the single most memorable phrase. The scores indicate readiness for user review.

| Code | Weight | What to judge |
|---|---:|---|
| N1 | 12 | The title gives topic and point in the audience's language, usually as a Korean noun phrase. Deduct for section-name headings, variable lists and label–colon constructions. The closing line contributes one lesson or evidential number beyond the title. Deduct for a role label or talk-promise prefix. |
| N2 | 8 | Use the paper's original English terms in Latin script where meaning is field-specific, such as score, drift or diffusion bridge. Deduct for forced translations or loose analogies. English term count alone incurs no penalty. Use Korean particles and predicates, explain an unfamiliar term at first use in a short clause, use simple words for setup-specific names and keep each term consistent. Deduct for parenthetical glosses or tags and rubric codes. Numeric parentheses and units are allowed. Paper locators (§, Table, Fig., Appendix, Observation) and author/presenter attribution belong in the citation line. Deduct when they appear in a title, lane header, body or closing line. Present few numbers, in comparison. |
| N3 | 10 | Score 0–10. A familiar situation leads to its relevance for this audience, an explanation of the method or setting, increasingly surprising findings and an implication for the audience. Kickers form an outline. Closing lines bridge to the next slide. Give each related approach credit for its contribution and identify the gap the paper addresses. |
| N4 | 8 | Each slide offers one memorable phrase, comparison, concrete number or analogy without overstatement. |
| N5 | 12 | Start at 12. Deduct 3 for each overstatement, scope error or confusion between the paper's claims and the presenter's interpretation. Stay within the subjects, data and conditions in `context.txt`. Check that schematics, translations and presenter interpretations are identified. Floor 0. |

In the `text` lines of `copy.txt`, `$…$` encloses the TeX source of an equation rendered in KaTeX. Read the mathematical meaning when judging the point and its scope. Exclude mathematical symbols, subscripts and parentheses from N2 terminology checks.

Output exactly one JSON object. Include every content slide in `slides`. Omitted slides receive 0. Preserve numeric scores, English JSON keys and the literal model ID. Write evidence and summary prose in Korean and quote the original slide wording exactly.

```json
{"judge":"<model id>","slides":[{"n":2,"N1":1,"N2":2,"N4":1,"evidence":"<slide number, quotations and grounds for each judgment>"}],"deck":{"N3":6,"N3_evidence":"<evidence for narrative score>","N5":9,"N5_evidence":"<slide number, quotation and 3-point deduction>"},"summary":{"worst":["<defect 1>","<defect 2>","<defect 3>"],"best":"<slide number and reason>","memorable":"<quoted phrase>"}}
```
