# Design builder for a scored research-theme deck

Improve the HTML deck against `references/rubric.md`. The default builder is Claude Opus 5.5 at max effort. The same procedure and editing limits apply to Codex (`gpt-*`) and Antigravity (`gemini-*`) builders. Use the absolute skill path supplied by the caller wherever a command shows `<skill-directory>`. Common installations are `~/.claude/skills/html-research-deck/`, `~/.codex/skills/html-research-deck/` and `~/.gemini/config/plugins/migrated-settings/skills/html-research-deck/`.

Work only in `work/build.py`, including speaker notes. Preserve slide count, order, each closing claim, and the wording of titles, closing lines and lane headers. The message loop owns that wording, even when a closing line previews another slide. Leave every `owner: user` slide intact, including its title, copy, figures and notes. The caller identifies these slides from the storyline. Keep every number on screen traceable to the notes.

1. Read `deck/qa/score.json`. Its `detail` identifies the slide, panel, measured value and reason for each deduction. Read the newest design `deck/qa/judge-*.json` for `judge.slides[].evidence`. Refer to `work/storyline.json` for the approved flow and to `references/design-system.md` for the theme.
2. Address the largest deductions first. Use the measured panel character counts, free-standing text lines, figure-area fractions and small-text runs. For judged items, open the relevant full-size `deck/qa/shots-full/slide-NN.png`. Move explanations to notes and enlarge figures or labels. Scene text is at least 22 px, normally 24 px.
3. Run these commands from the work folder, open the changed PNGs, repair warnings and errors, then rebuild and check the affected slides again.

   ```sh
   python3 work/build.py
   python3 <skill-directory>/scripts/check_deck.py deck/index.html
   python3 <skill-directory>/scripts/check_layout.py deck/index.html --quiet
   sh <skill-directory>/scripts/shots.sh deck/index.html deck/qa/shots-full 1
   ```

4. Report the changed slide numbers, the change to each, and any remaining warnings. The caller scores the deck and runs the independent judge. Do not edit `references/`, `scripts/`, `deck/qa/judge-*.json`, `deck/qa/score.json` or `work/storyline.json`. Do not delete or merge slides, introduce unsupported numbers, use the network or an interactive GUI, or delegate.

## Design criteria

- **G, one message.** The title identifies the topic, the closing line states the finding, and the figure supplies its evidence. Two panels should show a result and its condition, comparison or consequence. Make the connection clear through the figures and existing header wording. Move a separate story into notes. Plot a two-value comparison with a scale, ticks and any relevant threshold. Show interval estimates for a claim about uncertainty, and the values in every available bin for a claim about a trend or floor. Identify missing values in notes. Use a matrix or bars for a correlation or distribution when appropriate.
- **Stage and formulas.** Place figures on the white stage. Outlined cards hold a single formula, a small chart, or a closing line. Align the title, figure, closing line and citation at x = 130. Show the paper’s equation on definition and derivation slides. Keep one relation on one line in a KaTeX `.fx` block, including subscripts. Widen the card first, then reduce type as far as 24 px. Break between equations. Retain the equations even when reducing text for J. Trim explanations and secondary text instead.
- **H, figure quality.** Label each arrow with the specific change. In a game diagram, follow a damaged component through loss of signal to the observed in-game outcome. Use the same shape and color for each actor across slides. Draw variables as nodes, devices as sprites and outcomes as charts. Use labeled axes, ticks, threshold values and value labels beside the bars or points. Keep those bars, points and labels. A chain of gradient boxes conveys little about the mechanism. Use sufficient contrast.
- **I, layout.** An unused area of 400 × 200 px or larger inside a panel calls for a larger figure or a different panel split. Balance density across panels, separate brackets and arrowheads from baselines, and remove decorative gradients and bands.
- **J, legibility at two metres.** Aim for at most two explanatory lines and one grey reference line per panel. Key values are at least 26 px. A table with seven columns and fourteen rows is already dense. Reduce the columns or emphasize the essential rows. Use `--muted` (`#66727F`, 4.6:1 on the stage) for reference text. `check_layout.py` reports `low-contrast` below 4.5:1 against the actual background, or below 3:1 for bold text of at least 22 px.
