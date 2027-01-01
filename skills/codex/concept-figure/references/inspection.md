# Visual inspection

Inspect every figure version, even when `render.py` reports zero errors and warnings. A label may cross a line, a short arrow may show only its head, or a box may look smaller than its peers.

## How

1. `render.py` writes `<stem>.pdf`, `<stem>.png`, `<stem>.preview.png`, `<stem>.gray.png`, zoomed crops in `<stem>.tiles/`, and `<stem>.report.json`.
2. Fix every error and every warning (or state why a warning is an intentional exception).
3. Inspect the rendered figure at print size (in T3 Code `html_preview` or `<stem>.preview.png` at 100 %), check `<stem>.gray.png` so hue is never the sole cue, and zoom into `<stem>.tiles/` where text or arrows are tight.
4. Fix any visible defect and re-render before delivery. For kit changes (`assets/kit/`), run `python3 scripts/check_examples.py` and inspect any changed example renders before `--accept`.

## Checklist

| | Look for |
|---|---|
| text | text touching or crossing a line, a box edge, a picture, a panel rule or other text; text cut by a frame; a caption nearer to a neighbour than to its own object; raw `$` or unrendered math |
| arrows | an arrow that starts beside its source or stops short of its target; a bend with only the head after it; a leg shorter than the head; an arrow through an unrelated box or label; two arrows that merge or cross without meaning to; a direction the method does not have |
| levels | boxes at one level with different text size, height, corner or outline; arrows of one kind with different weight or head; one caption style in one place and another elsewhere |
| alignment | centres that should share an axis and miss it by a little; captions on different baselines; unequal gaps in one row; a symbol off-centre in its circle; a glyph glued to the text beside it |
| colour | a colour whose meaning the figure does not state; the baseline louder than the contribution; a focal highlight box buried inside a panel tinted in the same hue; a faded part (`.context`) whose small labels or wires wash out at print size; in the grayscale copy, two roles that carry the message and differ only by hue, with no second cue (badge, outline style, label) |
| white space | an empty band or corner; an object small in a large frame; an arrow longer than its label needs |
| content | an input that is missing; an arrow that implies the wrong dependency or order; a label on the wrong object; a component the example never uses; a masked/cropped part that does not visibly match its source image; compared alternatives stacked so back copies are occluded |
| whole figure | at print size: is the reading order obvious, is the smallest text readable, does the eye land on the contribution rather than an auxiliary/training-only branch; with the text covered, can the kinds of object, the flow and the contribution still be told apart |

When a look finds a class of defect that a check could have caught, add the check to `figure.js` in the same change and name it in [kit.md](kit.md). The visual check stays: automated checks catch geometry/export bugs, visual inspection catches communication and finish defects.
