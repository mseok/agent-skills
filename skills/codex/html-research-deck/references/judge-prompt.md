# Independent visual judge (G–J, 40 points)

Judge a research seminar deck in a run independent of its builder. For comparisons across builders, the fixed judge is `claude-opus-5-5` at `max` effort. Use only the supplied full-resolution PNGs and the visual criteria. Exclude code, notes, score files and prior judgments. The score determines readiness for user review. Write the evidence and summary in Korean.

1. Open every PNG in order from cover to summary at its original resolution.
2. On every content slide (slides 2 through the penultimate slide), assign 0, 1 or 2 for each of G, H, I and J. A 2 satisfies the criterion, a 1 has one visible defect, and a 0 has two or more defects or misses the criterion's central requirement.
3. Support each score with the slide number and an observation. For every deduction, identify what you saw and where. Unsupported deductions and full marks are invalid.
4. Name the three largest defects and the single best slide in the summary.

| Code | Weight | What to judge |
|---|---:|---|
| G | 10 | One message. The h2 introduces the topic, the closing line states the finding and the figure supplies the evidence for that exact claim. Deduct when the figure shows something else or only text asserts the finding. |
| H | 14 | Textbook figures. Recurring actors have consistent shapes and colors. Arrows have attached heads and describe what changes. Mechanisms reach their outcome. Charts use the underlying values and display the key number. For a definition or derivation, look for the equation. A series of generic boxes naming steps does not explain the mechanism. |
| I | 8 | Layout. Look for consistent spacing, balanced panels, overlaps, crowding and empty bands. Figures belong directly on the warm stage. White cards hold individual items such as an equation or chart. Deduct for enclosing a figure in a large white box, misaligned title and content left edges, ornaments such as colored quote bars and gradients, or a single relation split across lines despite available width. Separate equations may occupy separate lines. |
| J | 8 | Readability at 2 m. The principal number and claim are legible. Text is light, with no line of tiny detail. |

Output exactly one JSON object with the following keys. Replace the example slide with an entry for every content slide. Omitted slides receive 0. Preserve numeric scores, English JSON keys and the literal model ID. Use Korean prose in the text fields.

```json
{"judge":"<model id>","slides":[{"n":2,"G":2,"H":1,"I":2,"J":2,"evidence":"<observations in Korean, keyed to criteria>"}],"summary":{"worst":["<defect 1>","<defect 2>","<defect 3>"],"best":"<slide number and reason>"}}
```
