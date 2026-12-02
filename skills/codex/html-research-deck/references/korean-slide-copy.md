# Korean slide copy

Write Korean titles, subtitles, body explanations, captions, labels and table cells as compact noun phrases. Reserve spoken sentences for the speaker script and ordinary conversation. Watch for declarative endings such as `한다`, `된다`, `있다` and `이다`, including past and polite forms.

Rewrite the whole phrase. Preserve who does what to whom, the scope and the degree of certainty. For instance, if the evidence supports a possible interaction, retain the uncertainty in the noun phrase. Truncating the final syllable or appending `함` to every verb can change the meaning.

The HTML gate is `scripts/check_deck.py`. For an exported Korean PPTX, run:

```sh
python3 scripts/pptx/check_korean_slide_copy.py /absolute/path/deck.pptx --report /absolute/path/qa/korean-copy.json
```

Exit 1 means unresolved findings. The report identifies the slide, XML part, object ID/name, paragraph, text and matched ending. Revise the source, export again and rerun. This read-only suffix check rejoins formatting runs and checks table and chart text. It excludes speaker notes, hidden slides, master-only text and raster labels. Inspect uncovered visible text, especially labels baked into a new image. The check covers a subset of Korean grammar.

Preserve exact quotations, paper titles and proper names. For a false positive in immutable source text, pass `--exceptions /path/literal-exceptions.json`. Each list entry must exactly match the reported `part`, `object_id`, `paragraph` and `text`, and give a nonempty `reason`. Exempted findings remain visible in the report. Wildcards, whole-slide exemptions and exemptions for author-written prose are ineligible.
