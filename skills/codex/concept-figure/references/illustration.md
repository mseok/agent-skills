# Scientific illustration principles

Use this for explanatory artwork and mixed figures. A reader should recover the main claim directly by inspecting the objects and their relationships.

## Draw the relation

1. Write a one-sentence claim, the visible difference that demonstrates it, and the strongest plausible misreading.
2. Sketch the invariant background once and vary only supported features across states (e.g., the same sample and mask across branches, or the same cross-section before and after a valve moves).
3. Author custom objects either as editable local SVG assets or as isolated, text-free transparent RGBA cutouts (native `image-generator` / Nano Banana 3 `svg_layering`) placed beneath crisp live vector labels and arrows. Preserve occlusion order and distinguish contact, gap, and overlap. Real structures or observations always use source coordinates/data and the appropriate scientific renderer.
4. For a zoom, identify the source footprint, retain a landmark, and state any orientation or scale change. For comparison, register the critical feature on a shared axis. For process, carry one visible object through transformations. For evidence, reuse the glyph or group key in the quantitative panel and preserve uncertainty.
5. Allocate detail to the decisive interface. Inspect the whole figure at print size, a crop of the decisive interface, a grayscale pass, and a labels-covered pass. Move callouts into nearby quiet areas and verify leader endpoints, clipping, and text legibility in the final rendered output.
