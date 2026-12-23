# Fresh builder for the model-equivalence test

Build a paper-seminar deck from the supplied material. Each builder receives the same brief and inputs, works in a separate folder and is assessed by the caller with the same scripts and independent judge. The caller supplies the absolute skill and work paths represented by `<skill-directory>` and `<work-directory>`. Read `SKILL.md`, `references/design-system.md`, `references/qa.md`, `references/message-style.md` and the **measured-item tables** in `references/rubric.md` and `references/rubric-message.md`, in that order. The caller handles the judged items.

## Inputs and outputs

- `paper/` contains the PDF or HTML, `text-flow.txt`, `tables.txt` with tables and captions, `pages/` with page images, and `context-for-judge.txt` with the abstract. Use the paper’s printed values. If a value is read from figure coordinates, identify that method in the citation line.
- `work/storyline-v1.json` is the approved storyline. Preserve slide count and order, and each slide’s `id`, `role` and `evidence`. Refine `title`, `message`, `closing` and `visual` only as needed for `message-style.md`. Use each glossary entry’s `use` spelling throughout. Keep its `avoid` forms off screen. On a fresh closing slide with `owner: user`, the presenter’s question panel contains a content heading and two or three questions.
- `work/build.py` must regenerate `deck/index.html` with all copy, numbers and notes. Scaffold `deck/` with `scripts/new_deck.py` and retain `css/`, `js/`, `vendor/` and `assets/figs/`.
- Under `deck/qa/` deliver `check.json`, `layout.json`, `shots/` at 0.5×, `shots-full/` at 1×, `contact.png`, `deck.pdf`, `copy.txt`, `copy.json`, `copy-lint.txt` and `fact-check.md`.

## Slide construction

- Write the deck in the storyline language, Korean for this test. Retain the paper’s English academic terms, including prior, score, drift, ELBO, interpolant, encoder and gradient, in labels as well as prose. Select Korean particles according to English pronunciation. Titles are noun phrases up to 34 Hangul character widths. Count a Latin letter or digit as 0.6. Use a single phrase, free of colon labels and nonnumeric parenthetical tags. Put author, presenter, schematic and translation attribution in the citation. A closing line is one sentence of 12–48 character widths with at most two numbers.
- Place figures directly on the white stage. `panel` is transparent. Outlined cards contain a single equation (`.fx.box`), one small chart among several (`.panel.card`) or the closing line. For a definition or derivation, display the paper’s actual equation. Widen the card or reduce the equation to 24 px to keep one relation on one line. Break only between equations.
- Set formulas, subscripts and Greek letters with KaTeX `.fx` blocks. Avoid Unicode subscripts in SVG text. Compute distributions with `cloud()` and paths with `bridge()` from `scripts/density.py`. Omit hand-drawn blobs, dashed ellipses and outlines around distributions. Include molecular or PDB structures only if they belong to the source material for this deck.
- Scene labels are at least 22 px, muted references at least 19 px in `--muted`. Limit explanatory copy to three lines per panel and 220 characters per slide. Every content slide needs a figure occupying at least 30% of the panel’s inner area. Label the change on each arrow, use consistent shapes and colors for recurring actors, and give charts their numerical values and value labels.
- Each content slide needs a citation locator (§, Table, Fig. or Appendix). Notes include a source quotation of at least 200 characters for the numbers, the first sentence to speak and a sentence leading to the next slide.

## Build and verify

1. Run `python3 <skill-directory>/scripts/new_deck.py <work-directory>/deck --title "…" --lang ko --slides title,figure,closing`.
2. For each slide, identify the single thing the figure must demonstrate, its actors, and two or three states. Write `work/build.py` using the `fx()`, `tex()`, `panel()` and `dens()` patterns in `references/design-system.md`.
3. Run the build and checks from the work folder. Fix all errors. Fix warnings or explain any remaining ones in the report.

   ```sh
   python3 work/build.py
   python3 <skill-directory>/scripts/check_deck.py deck/index.html --json deck/qa/check.json
   python3 <skill-directory>/scripts/check_layout.py deck/index.html --json deck/qa/layout.json
   sh <skill-directory>/scripts/shots.sh deck/index.html deck/qa/shots-full 1
   ```

4. Open **every** full-size PNG. Fix clipped or overlapping text, labels crossing lines, literal unrendered `$…$`, empty bands and misalignment. Rebuild and render again after fixes.
5. Produce the remaining artifacts.

   ```sh
   sh <skill-directory>/scripts/shots.sh deck/index.html deck/qa/shots 0.5
   sh <skill-directory>/scripts/contact_sheet.sh deck/qa/shots deck/qa/contact.png 5
   sh <skill-directory>/scripts/export_pdf.sh deck/index.html deck/qa/deck.pdf
   python3 <skill-directory>/scripts/deck_copy.py deck/index.html --json deck/qa/copy.json --text deck/qa/copy.txt
   python3 <skill-directory>/scripts/copy_lint.py --json deck/qa/copy.json > deck/qa/copy-lint.txt
   ```

6. Write `deck/qa/fact-check.md`, mapping every visible number, comparison and claim to a precise paper location, slide by slide. Remove unsupported numbers.
7. Report slide count, the final lines of both checks, reasons for remaining warnings, changes made after visual inspection and work left incomplete. The build budget is 2 hours 30 minutes. If it would be exceeded, stop in a checked state and identify what remains.

Do not publish (`publish.py`), use the network or web search, delegate, modify the skill’s `scripts/`, `references/` or `assets/`, edit `work/storyline*.json`, or create any `score*.json` or `judge*.json` files.
