# Scientific illustration and paired review

Use this for explanatory artwork and mixed figures. A reader should recover a claim by inspecting the objects and their relationships. The anchors are the twelve main figures of the [October 2026 technical report](https://assets.claude.com/52e1f5d50c47ca3818f56704c27cf19e59b62e77.pdf), reviewed 2026-12-21. Index 100 means comparable performance on a matched communication task. For custom illustrated artwork also run the separate [art review](vector-art.md). The weights are provisional design choices. No perceptual validation is implied.

## Choose the closest reading task before drawing

Match the scope, intended reader and printed size. Select the relevant subpanel when drawing one detail. Inspect the chosen anchor when available and permitted. If unavailable, give a qualitative critique and defer the index. The following are transferable observations, not requirements to include specific components.

| Fig. (page) | What the eye can do | Transfer test |
|---|---|---|
| 1 (3) | Track a domain through staining, anatomy and a timeline. Aligned denominators sit next to affected sites. | Follow one entity across representations without guessing the population. |
| 2 (4) | Locate a small region on a parent object, compare registered sections, then follow consequences in time. Numbered functions reappear at their sites. | Cover labels and point to the changed contact. Trace a zoom back to its source. |
| 3 (6) | Compare silhouettes, then inspect two numbered functions at different scales and find them in the summary matrix. | Trace each summary mark to the exact feature that explains it. |
| 4 (8) | Compare interventions against one untreated view. The same order carries into a table with explicit partial and unknown states. | Hold geometry fixed and vary only the operation. Separate absence from missing evidence. |
| 5 (10) | Start from a shared normal state, compare two failures and follow corresponding proposed or published changes. A central key compresses the comparison. | Can readers pair each change with its own starting condition and tell proposal from observation? |
| 6 (11) | Match a detailed shape to a tiny symbol, an assay sketch to a curve, then symbols to downstream experiments. | Reduce the object to a thumbnail. Keep the feature that distinguishes it. |
| 7 (12) | Contrast what two instruments see, locate the divergence on plots, revisit it in explanatory cartoons. | Separate measurement from interpretation. Link both to the same highlighted case. |
| 8 (14) | Follow one substrate across a process strip, registered variants and control groups. | Preserve orientation across steps and make the negative comparison discoverable. |
| 9 (15) | Map numbered sampling compartments to different measurements and a photograph. | Identify exactly which location, population or aggregation each chart represents. |
| 10 (17) | Read scale from paired silhouettes, timing from a shared axis, and a signal next to its apparatus. | Connect an event to its observation window and the output to its instrument. |
| 11 (18) | Recognize groups by markers and direct labels across curves, individual points and bars. | Trace one group through several views while retaining units, spread and denominators. No illustration needed here. |
| 12 (19) | Follow roles around a loop, then inspect latency, decisions, a countable matrix and examples. | Trace one decision from actor to changed outcome. Distinguish an example from a summary. |

Across the report, thin outlines separate adjoining parts, quiet fields mark shared compartments, bold short assertions organize panels, and nearby labels explain the specific object. Repetition saves reorientation. Scale bars, breaks, dashed hypotheses, control states and uncertainty carry meaning. The dense pages and claim headings are contextual choices. Keep the target venue's typography and the user's caption policy.

## Draw the relation

1. Write a one-sentence claim, the visible difference that would demonstrate it, and the strongest plausible misreading. Choose an anchor and a second, different-domain example as a check on overfitting.
2. Sketch the invariant background once. Reuse geometry through parameters for states, viewpoint, scale and visibility. Change only supported features. In an ML pipeline this could be the same sample and mask across branches. In an instrument it could be the same cross-section before and after a valve moves.
3. Draw custom objects as local editable SVG assets inside the HTML flex layout when kit glyphs cannot express the relation. Keep the generator, named parts, live labels and accessible descriptions. Give each object a distinctive silhouette, named attachment points and a reduced symbol where helpful. Preserve occlusion order and distinguish contact, gap and overlap. Real structures or observations need their source data and the appropriate scientific renderer.
4. For a zoom, identify the source footprint, retain a landmark and state any orientation or scale change. For comparison, register the critical feature on a shared axis. For process, carry one visible object through transformations. For evidence, reuse the glyph or group key in the quantitative panel and preserve uncertainty. Use only devices that answer the question.
5. Allocate detail to the decisive interface. Try a crop of that interface, a small whole-figure view, then a grayscale and labels-covered view. Move callouts into nearby quiet areas. Recheck leader endpoints, clipping, tiny strokes and text inside each imported object in the final output. A clean HTML report cannot certify embedded artwork.

## Reader index

Before seeing the intended answer, record the first sentence and focal point. Compare with the claim and evidence. Review both at their intended size, then zoom for finish. Record a visible observation for **every** row. A score of 4 means at least as effective as the matched reference. A 3 has a localized weakness, 2 requires a detour or substantial caption help, 1 is barely recoverable, 0 fails. Do not give free points for an absent device. Test the underlying function, e.g. continuity within one scene instead of requiring multiple panels.

| Key | Weight | Observable question |
|---|---:|---|
| message | 20 | Does the first reading recover the claim and its direction? |
| mechanism | 20 | With labels hidden, can one locate the decisive relation, transformation or data pattern? |
| continuity | 15 | Can one follow identity, landmarks, order and scale without mentally remapping them? |
| hierarchy | 15 | Does the eye reach the key contrast before secondary detail and then find supporting context? |
| evidence | 10 | Can one trace the claim to the relevant observation or explicitly schematic premise and see its limits? |
| encoding | 10 | Are roles consistent and recoverable in grayscale from shape, position, line or text? |
| lettering | 5 | Are labels legible at print size, near their referents, with unambiguous leaders? |
| finish | 5 | Are joints, outlines, alignment, negative space and small details intentional under zoom? |

Run `python3 scripts/illustration_score.py > review.json` for a blank form. Set blockers to an empty list only after checking for misleading content, invented evidence, broken correspondence, illegible text, overlap and clipping. With unresolved blockers, fix before scoring. Use draft for diagnostic reads. Inspected requires the applicable export and inspection checks and a second reader. Record any prior knowledge in reader. Run `python3 scripts/illustration_score.py review.json --ledger illustration.jsonl`. Sum weight × grade / 4. A tie on every row gives 100 by definition. This ceiling cannot rank two superior works. Never add this index to the legacy layout score.

For a revision, hold task, anchor, width, evidence and rubric version fixed. Change the largest actionable loss, retain both versions, and have a fresh reader compare anonymous A/B renders in varied order. Keep a change only if the target improves without a new misreading or regression. Stop at parity, inconclusive preference or a plateau. Report disagreement and user preference separately. Before changing shared defaults, reproduce the failure and benefit in a different domain and check an unrelated simple example for harm. Keep one-off changes local. Change rubric version when weights or anchors change and re-score baselines.

## Pixel diagnostics

Run `python3 scripts/ink_profile.py figure.png --width-mm 183` with Pillow at the actual width. To reproduce [the measurements](illustration-profile.csv), use `python3 scripts/ink_profile.py report.pdf --corpus` with Poppler. The fixed edition is checked by SHA-256. Each crop spans x = 46–566 pt, y = 50 pt to 4 pt above the caption, including internal margins. At 144 dpi on white, dark is the fraction of pixels with grayscale below 160, chroma the fraction with RGB range at least 48, and edge the mean fraction of horizontal and vertical neighbor pairs differing by at least 32 gray levels. These heuristics include embedded assets. They flag changes in contrast, accent area and fine detail. Photos, backgrounds, crop and antialiasing affect all three. They contribute zero points. Never add texture or color to match the CSV.
