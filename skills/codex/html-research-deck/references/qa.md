# QA and delivery

A deck on one carrying picture is measured by its own `kit/stage_check.py` ([carrying-picture.md](carrying-picture.md), section 6) in place of `check_deck.py` and `check_layout.py`; the inspection pass, `pdf_compare.py`, publishing and the report below apply to it unchanged.

All commands run from the skill directory with absolute paths; `CHROME` may point at another Chromium build. Outputs go under the deck folder's `qa/`, never into the skill.

```sh
python3 scripts/check_deck.py /abs/deck/index.html --json /abs/deck/qa/check.json   # exit 1 on grid/citation/copy errors
python3 scripts/check_layout.py /abs/deck/index.html --json /abs/deck/qa/layout.json # measured boxes: text outside its panel, label collisions, rim crossings, closing-line wrap, empty bands
scripts/shots.sh /abs/deck/index.html /abs/deck/qa/shots 0.5                        # one PNG per slide, final build state
scripts/shots.sh /abs/deck/index.html /abs/deck/qa/shots-full 1                     # full size for the inspection pass
sh scripts/contact_sheet.sh /abs/deck/qa/shots /abs/deck/qa/contact.png 5           # whole deck on one image
scripts/export_pdf.sh /abs/deck/index.html /abs/deck/qa/deck.pdf                    # one 1440×810 pt page per slide (?print mode)
python3 scripts/pdf_compare.py /abs/deck/qa/deck.pdf --json /abs/deck/qa/pdf-compare.json   # Poppler and Ghostscript renderings side by side; exit 1 on a flagged page or an unembedded font
python3 scripts/banned_copy_lint.py /abs/deck/index.html --json /abs/deck/qa/banned-copy.json  # exit 1 on a banned copy pattern
uv run --no-project --with playwright,pillow,numpy python scripts/check_window.py /abs/deck/index.html   # every slide in a laptop, a 4:3 and a wide window; exit 1 when the stage is cut, shifted or squeezed (any HTML deck, any engine)
python3 scripts/regression_run.py                                                   # checks every recorded regression case; exit 1 on FAIL; run it again after any change to a checker or the theme
```

Run `check_layout.py` in headless Chrome to measure text, shapes, paths, rasters and HTML blocks in stage pixels. Resolve all errors before delivery. Fix each warning or explain why the measured exception is acceptable.

**Errors (exit 1)**

- Keep every label inside its panel, stage and SVG viewport, clear of the 20 px panel padding. Check shapes and images for clipping as well.
- Keep glyphs clear of other labels, HTML blocks, rasters, and the rims of rectangles, circles, ellipses and polygons. Keep reference lines clear of value labels. Inspect curves, polylines and polygon edges too, including arrowheads and trapezoids.
- Never use a horizontal ball-and-stick plot (`ball-and-stick`): three or more rows of a level line ending in a dot or joining two dots.
- Keep slide-level HTML blocks separate. A research title or closing line must fit one line; a wrapped title can overlap the subtitle or panels.
- Render every formula and keep it within its HTML block. Check for a `.katex-error` span or visible TeX commands, dollar delimiters and HTML entities. Escape an entity only once so that an expression such as `\beta > 0` renders correctly.
- Leave at least 6 px between box text and either side and at least 3 px above and below.

**Warnings**

- Centre text in its box and measure contrast against the actual background. Normal text needs at least 4.5:1 contrast; bold text at least 22 px needs 3:1. For notes viewed at 2 m, 3.0:1 gray text falls below the normal-text threshold. The theme's muted colour `#66727F` gives 4.9:1 on white; check the cite line against the stage.
- Centre wide formula strips. For strips spanning at least 60 % of the panel, left and right gaps may differ by at most 16 px. A 20 px gap opposite a 60 px gap exceeds this limit.
- Inspect non-nested overlaps between shapes of at least 24 px. Balance each panel's top and bottom gaps: keep both under 80 px and within 24 px of each other. A lane header at y 24+4 gives a top gap of about 27 px; an empty band of 100–170 px exceeds the fill limit.

Fix the layout in the builder. Enlarge the figure, move labels clear of curves and limit commentary to two or three lines per panel. Follow the type scale in `design-system.md` (24 px base, nothing under 22 except reference notes and a 30-row chart).

Inspection pass (the part no script does): open every full-size PNG; look for rows of equal things with unequal spacing or misaligned edges, table rules that run past the last column, arrowheads detached from their line, an arrow that leaves from empty space or points between two things (follow each one from start to head and name both ends), uneven inner margins, a panel row with different heights, raw `$…$` where KaTeX did not render, a density raster with its dots off the cloud, anything that reads as decoration. Fix in the builder or `index.html`, re-shoot the touched slides, look again. Then open two PDF pages at low resolution (`pdftoppm -r 48`) to confirm gradients, shadows and fonts survive printing (`pdffonts` lists Pretendard as embedded). `pdf_compare.py` does the same on every page with two renderers; open both renderings of each page it flags, and name any flag you leave in the report. The MANUAL lines of `regression_run.py` are the defects no script measures: check each one on the full-size PNGs.

Preview (default): show the interactive deck in T3 Code using `html_preview` / `html_render` (or open the rendered PNGs and PDF).

Publish (only when an external HTTPS share link is requested, Mac mini): copy the deck into a clean bundle with `deck.pdf` beside `index.html`, run the host's `publish.py` with `--entry index.html --slug <talk>-<date>[-vN]`, then verify the served state — `curl` the local URL and `cmp` the bytes with the source `index.html`; request every asset the page needs (css, js, fonts, each figure, `deck.pdf`) and expect 200 with the right sizes; request the HTTPS URL with `--resolve` to the Tailscale address and expect 200 with `ssl_verify=0`. Give the user the HTTPS link first and the local link second. Previous slugs stay online; name the current one.


Report format: done/blocked per requested slide; what was verified (check_deck result, PNGs inspected, PDF pages and fonts, served bytes identical, assets 200, HTTPS verified); what was not (keyboard interactions such as the presenter window, other browsers); visible word count per slide from `check_deck.py` when the user is watching text density; and any scientific content you added beyond the approved storyline, as a question, never silently.

The gates in SKILL.md apply before delivery: the fact-check list (every number, comparison, citation and claim mapped to its source) and the Korean copy rule; `check_deck.py` covers the markers and endings mechanically, not the truth of the claims.
