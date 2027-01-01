# Integrated scientific plates

When the user asks for a polished scientific illustration or a dense mixed figure, design the reading surface as carefully as each drawing. Preserve the requested scientific content, evidence, units and uncertainty. For a design-only pass, keep the factual brief unchanged. If there is no brief for the layout, derive it from the reading task. These conventions supersede generic diagram kit spacing and palette rules for illustrated plates.

## Composition before polish

- At the intended column width, start with a compact page. Lay out comparisons across shared baselines and common axes. Match neighboring heights where possible. A nearly square frame often works for a full multi-part plate. Prefer a shallower frame for a row of plots. Check if long vertical tails can move beside the illustration, a table can sit alongside its evidence, or a legend can be placed in an unused corner. Never squash anatomy or data and never shrink all text to meet a target shape.
- Close local gaps first. Connect each label to a particular surface, point, or edge. Reclaim empty corridors between a heading and its subject. Place an explanation near the change it describes, including short text in the image when there is room. Give neighboring subjects a common ground under their feet. Avoid scattering isolated glyphs or captions in white. Divide physical compartments with their boundaries and comparison states with a narrow gutter. Leave real separation between unrelated groups.
- Write short panel headings that express a specific finding when the brief supports it. Use a strong uppercase panel letter and a modest bold heading on one baseline. Prefer near-black for titles, numbers, table text and primary labels (#20201e), neutral gray (#555450) for secondary labels, lighter warm gray for rules. A slightly smaller local caption can carry more information than a large empty legend. For 183 mm width aim for body labels around 6.5–8 pt and headings around 8.5–10 pt. Keep all essential type at least 6 pt. Maintain contrast at actual size.

## Show what changes in the scene

Choose the relationship the reader needs to see. Keep the smallest part of the surrounding structure that explains it. Reuse a recognizable anchor across panels or scales, including its orientation or an explicit change of view. A comparison of parts alone is useful when identity or composition is the question.

- **Contact.** Bring the interacting faces together on the relevant substrate. Keep a visible gap in the unbound state. Trace an attachment to its owner and preserve which side of a boundary each part occupies. Distinguish a proposed interface from a measured pose.
- **Reach or motion.** Hold one reference fixed and show the freedom of the other part. A sweep, a pair of positions, or a short and long configuration can make a constraint visible. Make clear when alternative positions belong to one object. Label illustrative states and avoid implying measured distances, frequencies or simultaneous copies.
- **Passage.** Show the object on the correct side at each supported step. When arrival is unknown, let the unresolved path end at the barrier and identify the open question there. Do not draw the successful outcome as observed.

Trace each possible configuration from its anchor to its endpoint. If an overlay could read as a fork or an extra copy, separate the alternatives into matched views or mark the choice explicitly at the split. For a request to compare several independent design choices, check each one against the drawing. Keep a compact comparison that changes one variable at a time for any important distinction lost in the main scene.

At reading size, cover the explanatory prose. Can a reader point to what touches, what stays fixed, what changes and where the evidence ends? Repair the weakest relationship in the geometry first. Keep only the cues needed for this question. These are independent choices, not a prescribed sequence of panels.

## Match the printed hierarchy

For reference-guided design, measure the physical font family, point size, cut and line spacing by role. Compare at the same final width. Inspect the actual PDF faces, including special characters. A common compact hierarchy uses regular labels, semibold short headings around 1.2 times the label size, and bold panel letters around 1.5 times it. Treat these ratios as starting points. Reserve larger type for a primary result. Avoid applying a single heavy bold face to the entire plate. Use the project or journal profile when it takes priority.

Before filling a void, check whether the draft omitted a relevant image, observation, comparison group, local label or explanatory link. Restore supported detail that the brief allows. Otherwise tighten the group, increase the subject scale, or crop the canvas. A fixed-input evaluation must not acquire new evidence during a design pass. Where surface detail carries meaning, use [rendered image layers](rendered-layers.md) in the focal view and simplify the same object for small keys. Assess the fidelity of the source image separately from illustration craft and composition.

## Put color to work

- Check what each repeated hue means across the entire figure. A specimen color can identify the same component in a plot. Keep unrelated table fills, highlights and annotations neutral unless they have a distinct purpose. In particular, avoid carrying green or teal from a specimen into a general accent by habit.
- Black ink on white is the default. Biological subjects follow the ink, tones and pigments of [biology illustration](biology.md). For other subjects, tints can model material. Keep low-contrast seams, texture and subtle value shifts. Avoid saturated candy gradients and specular blobs. Reserve a clear accent for what changes, for a contact or for data identity. Keep non-focal components warm gray, muted mineral or near-neutral. Use the same hues and marker meanings in the chart and its key. A neutral control helps colored observations stand out.
- Use continuous, softly tinted fields to explain which elements belong together. Examples include an extracellular space, a time window, an intervention column continuing into a table, related assay states across a strip or a shared substrate. Align the field edge to an existing layer, boundary or baseline. Try bone (#f4f1e9), sea glass (#e6f2ed), ash (#f1f0ee) or ice (#e9f0f7) on white. Keep most plots on white unless shading communicates an interval or group. Do not make a dashboard of repeated cards. No decoration behind every header, detached badges, heavy rules or tinted page wash. Remove redundant dividers when the ground already groups the content.
- Check for floating parts at thumbnail size by covering text. Add a supporting surface, shared frame of reference, leader, alignment or visual link when its role is unclear. At full size, check the joins between the foreground and its ground. A subtly colored field with no relationship to its contents fails this test.

## Inspect a draft

Compare whole images at equal width, then inspect matched local crops and grayscale (using T3 Code `html_preview` or rendered PNGs). Look for a single reading order, quiet typography, localized accents, well-supported objects, and economical use of space. Retain anatomical contours and functional differences as the palette recedes. Check label bounds and inspect plotted marks, contacts and uncertainty after every layout change.

### Correct the most expensive misreadings

1. Check whether an overview and its detail share a real visual anchor. Use a cropped reference to the same editable group for a small contact. Verify every leader at both scales after changes. A clipped copy must include both sides of the contact. A labeled example can carry a sequence more effectively than a second legend.
2. In comparisons that continue into a table, retain the same column centers. Shorten non-focal bars vertically while preserving their exact length and scale. For crowded series, reserve space for endpoint names and use short leaders. Keep explicit legends for other panels where needed.
3. Limit high-contrast highlights on small surfaces. Keep continuous fields that align layers, time windows or participants. A repeated background grid is a competing texture when it intersects leaders. A comparison may need just one colored row or band. Compare the page at thumbnail size with and without the field.
4. Give the most important number and its denominator priority over descriptive subheads. Avoid boldface for every entry or coloring every label to match a mark. Check small dark characters on lighter tinted material, including labels placed inside the illustration itself.
5. To check a trusted locally authored SVG, run `uv run --with playwright --with pillow --with numpy python scripts/label_ground.py plate.svg` with Chrome available. This hides SVG text and flags strong ink under label bounds at 1800 px width. Verify flagged locations visually. Embedded labels can legitimately rest on ink. This does not replace testing text collisions, values, image resolution or inspection at intended size.
