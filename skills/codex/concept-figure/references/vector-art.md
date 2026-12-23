# Drawing for visual appeal

For animals, organs, tissue, cells, organelles and proteins use [biology illustration](biology.md). This guide covers other subjects and the review of any artwork.

For original scientific artwork, aim for a figure worth looking at even before reading its labels. Evaluate beauty separately from explanation. A clean export, a strong message and a familiar palette cannot establish a compelling illustration.

## Art direction before layout

Read the supplied reference at thumbnail and working size. Identify the dominant silhouette, the most appealing junction, the rhythm of large and small forms, the quietest field, and the distribution of warm, cool, light and dark masses. Translate these into a short direction for the new subject. Choose a focal motif and one alternative treatment. Try both on a small region before multiplying a weak shape across the page. Keep the better render. Reference-guided original work borrows principles. Literal reconstruction, when requested, uses the SVG design skill's separate fidelity criteria.

## Construct a small visual vocabulary

- Start with an outer path, meaningful extrema and anatomical or mechanical attachment points. Use long smooth curves for calm spans, local direction changes where the object bends or joins. A bead, a capsule and a folded domain deserve distinct silhouettes. Flat geometry can be beautiful when it describes the object.
- Resolve who passes behind whom. Use a second face, inset rim, or a small clipped highlight only when it clarifies an actual surface. Preserve silhouettes at thumbnail size. Maintain a common light direction. Avoid decorative shadows and artificial 3D effects. Never suggest a measured surface with invented geometry.
- Keep a small palette with enough lightness separation to hold up in gray. Test the broad color masses with text covered. Let the saturated area mark a meaningful feature. Use a lighter structural line for supporting detail than for the decisive contour.
- Reuse local groups for genuinely repeated parts. Vary orientation and curvature along the parent path. Avoid uniform stamps where the subject changes shape. For an inset reuse the exact same source group through SVG use and a clip, or name the abstraction. Check adjoining context and enforce unique IDs when assembling panels.
- Give labels a quiet edge. Compare with the labels turned off. If all visual interest disappears, improve the underlying forms before changing type. A drawing can have one rich region and still leave the eye somewhere to rest.

| Subject | Worth drawing | Avoid |
|---|---|---|
| Biological section | A membrane following a contour, a joint that visibly meets or separates, a repeated structure receding behind the interface | Every component represented by the same circles |
| Machine learning | An actual patch split, mask, shared operator, or evolving sample shown consistently at two scales | Replacing every operation with an unrelated icon |
| Instrument | A cutaway retaining wall thickness, seams, occlusion and aligned ports | Detached fittings or gloss hiding a join |
| Spatial data | A representative object anchored in a field with a faithfully registered detail | Decoration that distorts positions, area or magnitude |

## Review art independently

Before reading a caption, compare anonymous versions at matched size. Record which image draws the eye, where it lands, and the visible cause. A tie is valid. Then compare each against the chosen reference. Inspect a matched crop, the whole frame, grayscale, and enlarged edges. State whether the reader knew the order. Use a second reader when available. User taste takes priority in a close call.

Use `python3 scripts/illustration_score.py --art > art.json` and `python3 scripts/illustration_score.py --art art.json --ledger art.jsonl`. Same review fields and 0–4 anchors as [paired review](illustration.md), with these independent questions. Grade 4 for comparable appeal or better, 3 for a small visible shortfall, 2 for a substantial weakness, 1 for a generic substitute, 0 for a broken feature.

| Key | Weight | Question |
|---|---:|---|
| composition | 20 | Is the distribution of mass and negative space pleasing before the text is read? |
| character | 20 | Do contour, proportion and distinctive small forms give the subject its own identity? |
| palette | 20 | Do the broad colors, values and accents form a coherent whole? |
| layers | 20 | Do contacts, overlaps and edge treatments convey a believable or intentionally flat spatial order? |
| rhythm | 20 | Do repetition, variation, detail and rest reward a closer look without visual noise? |

Use one located observation per grade. Do not average the art and communication indices. Resolve faulty contacts, misleading content or illegibility before ranking. Prefer a more beautiful revision when the evidence and reading survive. If visual preference and ratings disagree, record why before changing the weights. Neither the weights nor the example style are user-approved constants.

## Save and verify

Keep named groups, editable paths and live text. Check references after combining SVGs. Test a representative edit in a copy and render again to confirm the intended components change together. If using the svg-3d-design skill, apply its SVG construction and export checks at the planned dimensions. Compare the final rasterized SVG and publication rendering visually. Record renderer differences, sizes and limitations separately from aesthetics.

## Testing from content only

When the author supplies panel facts without a design, preserve that separation. The drawing pass receives only the facts, evidence assets and general skill guidance. Keep the reference, its descriptions, pairwise critiques and benchmark scores with the evaluator. Retain the first pass. Log factual additions separately from changes to drawing technique. Use fresh readers for generalization claims.

For a multi-panel explanation, check what each section would say with its prose hidden. Turn reported transitions into visible changes of the same subject, give counts a denominator and place dates on a truthful time scale when known. If data are sparse, display the available observations or interval directly. Never fabricate trajectories. Show a defining detail in its spatial context and ensure adjoining edges connect at final size. Avoid leaving a paragraph to do the whole work of an illustration.

For a series, preserve identities from one illustration to the next. Choose a small family of full and abbreviated shapes. At high magnification keep the distinguishing joint, contour or partition visible. Reserve strongest contrast for the finding. Use common scales for like quantities, mark censoring and avoid mixing dimensions. Check that foreground parts do not cover labels or keys. Verify that measured versus illustrative content can be distinguished without the reader having to guess.

For a family of related scenes, inspect the defining connections at the same zoom as a reader. Trace each illustrated path from its source to the actual receiving surface. Distinguish a missing component from one that is present but inactive. A shared symbol must lose a structural part when the underlying object loses it. Avoid one universal glyph for every role. Keep muted context present around the principal contacts. Review neighboring labels against the actual contours. At page scale look for competing headings, disconnected text and repeated empty regions. Replace incidental prose with local identifiers where this preserves meaning. For a study, retain the hierarchy between observations, model, explanation and summary. Make the visual comparison possible without calculating from a table.

### A second drawing pass with identical facts

At thumbnail size, choose the weakest illustrated area, then try a different construction there. Merely polishing existing marks often preserves the first draft's weakness. For crowded junctions, separate the anchors in local coordinates or reuse a magnified detail. For uniformly thin scenes, let a cross-section or cutaway expose the supporting structure. For a temporal narrative, make earlier and later states recognizable as the same subject and align relevant evidence to a common timeline. In human workflows give actors recognizable actions and connect decisions to consequences. For a set of alternatives let the baseline stay visible and distinguish partial support from absence. Apply only the strategy relevant to the claim.

Test scale discipline. Use an explicit schematic qualification when proportions or poses could be mistaken for data. Keep estimated geometry away from measured axes. In a matched scene check the direction of the contact and which element receives it. Follow every leader to a single object and keep it out of other labels. For overlapping series, use distinguishable marks and label the quantity and the unit close to the plotted region. Stop adding visual details when they compete with the evidence.

### Paired regeneration benchmark

Freeze the target before the first comparison. Use separate reader forms from `python3 scripts/illustration_score.py --art` and `python3 scripts/illustration_score.py --science`. For science-v1 compare the conclusion and direction of effect, coverage of the requested panels, identity and geometry of the participants, quantities with units and denominators, and provenance with uncertainty. Rate each 0 (missing or contradicted), 1 (token mention), 2 (material simplification), 3 (local shortfall) or 4 (equivalent). Each step counts five points. Inspect the whole source even when the prompt omitted an important fact. Log any discrepancies between the text and the visual. A falsely implied mechanism, fabricated observation or unresolved critical ambiguity blocks acceptance. Record failed drafts too. For a target of 95 require both axes to reach it on each figure. Report the pass count alongside means. Do not adjust weights after seeing results. Keep one unchanged prompt test and a fresh subject for transfer testing before claiming generalization.

When whole-plate finish is in question, use the [plate design review](plate-design.md) separately from art-v1. Inspect the unmodified baseline, a color-only proof and a reflowed proof at matched width. Keep a content-only forward test distinct from any subsequent art direction by a reader who saw the reference. Never present reader-edited results as a blind test of the skill.
