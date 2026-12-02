# Worked examples and design calibration

The accepted v9 preview (round 12), including all eight examples, is the baseline for changes to the kit's appearance. The designated manuscript Fig. 1 is permanently a style-only reference. The drawing agent must not open it or read its content. Use only measurements that reveal none of its text and a style-only report from an authorized reader. Keep the project name out of public examples. Judge new figures on their own composition. [Standing decisions](user-decisions.md)

## What each example tests

| Example | Inspect the feature that carries the claim |
|---|---|
| [Architecture](../assets/examples/architecture.html) | Centre the patch row on the block axis. Keep LayerNorm and its siblings at one text size. Give each layer a name so its role survives grayscale. Use gray for normalization and keep the enclosing block white. |
| [Pipeline](../assets/examples/pipeline.html) | Follow one example from prompt to prediction. Start the chain at noise, put the generated states inside the denoiser, and connect the condition to the denoiser. Align the captions. |
| [Comparison](../assets/examples/comparison.html) | Copy the block geometry across variants. Retain outlines on the faded baselines, frame the proposal, and point each adapter into its block. Keep the key under the adapters and a share bar under each panel. |
| [Concept](../assets/examples/concept.html) | Name both routes between the same endpoints. Keep ordinary strokes slate and reserve the coloured bow for the one-call route. Use a brace to group the state strip. |
| [Agent loop](../assets/examples/agent-loop.html) | Align task, policy and tools on one axis. Show an answer leaving the policy and a concrete episode writing to memory. Use a rule and equal gaps to distinguish the episode from the loop. |
| [Contrast](../assets/examples/contrast.html) | In the classifier-free guidance comparison, show the sample entering the classifier in the classifier-based row and the empty condition entering its corresponding prediction in the classifier-free row. Label both inputs at each combination. Draw the differing step as an operation on the predictions. |
| [Thumbnails](../assets/examples/thumbnails.html) | Keep text and pictures inside each panel. Check that the branch and join share an axis and that every arrow has a visible shaft. |
| [Kit sheet](../assets/examples/kit-sheet.html) | Inspect glyph centres, stack and chip alignment, wire-label clearance and arrowheads. The component sheet has specific warning exemptions in `check_examples.py` for colour roles, word count and empty space. Do not apply its exemptions to a finished figure. |

## Layout and inspection

Use a 7 pt page margin, an 8 pt minimum visible arrow shaft and a consistent wire family (0.7 pt slate, rounded bends, notched heads). Wire labels stay slate. Scale arrowheads with the square root of stroke width. Put the tail flush on the source and leave clearance at the head. A 10–12 px gap at the tail obscures the origin. Use smooth round bows for return paths. Centre symbols by their ink: the kit renders at eight times print size to reduce pixel snapping, with measured centre error within 0.12 pt. Use the kit's five OKLCH lightness steps and two or three colour roles where possible. Pair a `.strong` contribution with readable `.context` at 62% opacity.

Measure whitespace inside the drawn area. Accepted examples span 6–21% slack. A tighter layout is fine. Investigate a renderer warning above 24% slack or above 12% for the largest empty rectangle. These are inspection thresholds, not target amounts of space. Whitespace accounts for eight of the 40 measured points. [Scoring rubric](rubric.md)

Inspect the whole figure at print size, then the grayscale copy and every enlarged tile. Cover text to trace the flow. Check label clearance, panel boundaries, arrowheads, direction, inputs and outputs. Compare a suspected misalignment against the actual geometry and a suspected dependency against the method. Render all eight examples after a kit change and inspect each changed picture. Record each inspection before using the score. [Inspection checklist](inspection.md)

## Reading the scores

Calibrate a fresh reader on at least two published examples. A single target can reward visual resemblance while the claim is unclear. Ask for the apparent message before showing the brief, then separate semantic errors from craft defects. A single-reader total can vary by roughly two or three points, and individual examples have differed by as much as five between readers. Fix the two or three largest losses. Stop when the gain is under two points and no criterion moves; bring questions of visual identity to the user on the actual scientific figure. [Calibration and stopping rule](rubric.md)

Use shapes, labels or keyed markings alongside hue, particularly for similar box fills. For distant references, a matched pair of chips can replace a long wire. Include two sentences of alt text in the caption file. Keep the fixed print size, conventional labelled module boxes and side-by-side thumbnail comparison. Screen-only controls and responsive layout belong in `visualize`; the print kit has no reference basis for adding oblique faces to modules. [Design rules](design-rules.md)
