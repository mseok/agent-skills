# Rendered images in scientific figures

Choose the medium per panel while planning the composition. Write down what the reader must see, the available source and which layers must stay editable. Test a crop at print size before committing to a rendering style.

| What the reader needs to see | Use | Keep editable above it |
|---|---|---|
| The depth, fit, occlusion or surface of an object | A genuine render of the relevant model, simulation or geometry | Labels, cut lines, contact markers, scale and uncertainty |
| A particular specimen, stain, acquisition or measured field | The corresponding original image with documented processing | Regions, channel keys and a calibrated bar |
| An animal, organ, tissue, cell, organelle or whole protein, as an explanation | A vector drawing by [biology illustration](biology.md) or an isolated text-free transparent RGBA cutout (native `image-generator` / Nano Banana 3 `svg_layering`) | Names, arrows and the link to the data (live editable vector text) |
| A change of state, a process or a small legend key | A clear vector drawing. Use a depth rendering in the detail view if the topology is hidden in projection | Names, arrows, shared components and the link to the detail |
| A purely conceptual scene with no claim about exact geometry | Original vector illustration or a transparent RGBA cutout (`image-generator` / Nano Banana 3) where layering or material helps | Text, definitions and a clear indication that the scene is illustrative |
| A quantity or distribution | Vector marks from the data | Points, axes, thresholds, error bars and keys |

## Source and placement

1. Look for project renders, source images, coordinates, simulation results or a scene that can be rendered again. Prefer a new render from the right source when the camera, selection or subject changes. Save the renderer inputs, version, view, projection, selection, lights, material settings and output resolution. Use the profile's scientific renderer for a coordinate model. If only a conceptual explanation is supported, make an explicitly schematic view and omit unsupported dimensional claims.
2. In an authorized adaptation, a published render of the *same* subject can be placed directly with attribution. Inspect the page and match each occurrence to its panel. Preserve the original and record source, page, occurrence, crop, orientation, scale and permissions for the intended use. A PDF image may be flipped, reused or partially hidden. Check masks, clipping paths, page rotation, annotations and any scale bars drawn outside the image. A whole-panel screenshot flattens every label and chart. Prefer clean native layers. If the source is flattened or contains unresolved masks, obtain a clean source or redraw what can be supported.
3. In a new project, a style reference supplies design observations only. Never transfer a specimen, predicted structure, field or geometry to an unrelated example. In content-only evaluations, give the drawing worker only the authorized inputs. If the original is opened or its images, plotted coordinates or measurements are used, report the result separately as a reference-guided adaptation. Never count reuse toward independent drawing performance.
4. Match repeated views by camera, magnification, origin, illumination and focal plane when they should be comparable. A shared frame or surface makes a contact readable. Reserve quiet regions *inside* or immediately beside the render for direct labels. Put a light keyline under a thin leader where it crosses detailed material. Keep contact markers distinct in gray. A simpler glyph in the legend should retain the same identifying feature as the detailed rendering.
5. Keep the raster as a replaceable layer. Group its annotations separately. Check points of contact after every crop or resize. Compute local scale from the calibrated source and placement. A scale bar in source pixels scales by the displayed image width divided by source width for an upright, uncropped image. A PDF bar in page points uses the same placement transform as the corresponding image. Account for cropping, rotation and later resizing. Do not infer object-space dimensions from dpi.

## Check what the view reveals

1. Name the feature that carries the claim and locate it in the evidence. For an assembly, check which motif belongs to each subunit, which units repeat, and how much of the assembly the source actually includes. Distinguish one copy per subunit from multiple sites within one subunit.
2. Inspect the full view at the proposed printed size with the caption hidden. Can a reader distinguish the copies, trace the interface or see which side is occupied? A correct coordinate file can project several features onto the same visible patch. Colouring the selection alone may leave this unresolved.
3. If it fails, compare views of the same evidence. Look across a stack, rotate an occluding surface away, expose a cross-section, or switch from a surface to a backbone, ribbon or cutaway. Solve camera axes and any cutting surface analytically from coordinates first (for example principal axes of the focal molecule, displacement vectors of moving parts, and zero foreground cut-plane overlap on the intact cargo) in a single script before running full ray-traced renders, rather than iterating through multi-panel ray-trace angle sweeps. For a pocket or cavity cutaway, keep open exterior space on one side of the frame rather than slicing straight down the mouth into an edge-to-edge interior slab; bevel or orient the cut plane so the focal ligand or cargo remains uncut inside the 3D concave cavity, close internal mask pinholes before tracing cross-section contours, place cut-rim strokes beneath foreground uncut structures, and snap vector leaders or motion arrows directly to traced contour vertices. When semi-transparent surrounding structure provides local context on a light ground, feather its outer crop margins smoothly so no rectangular image seam appears. When both overall form and local detail matter, anchor the new view to the exact source region. Identify a rotated view and the subset shown in the caption. Keep the underlying geometry and scale relationships truthful. Do not duplicate units to simulate a longer assembly.
4. Choose the simplest view that makes the relation legible. Check the actual reduced proof, grayscale and rasterized PDF again. If the evidence lacks the feature, narrow the claim. If only a schematic can convey it, mark its status. Record the source selection, projected feature, and any remaining ambiguity in the figure specification.

For an isolated set of repeated marks that should be individually separable, [repeat_visibility.py](../scripts/repeat_visibility.py) compares candidate crops at reading size. Derive the expected count for the **shown subset** independently from the source. Use the same subset and magnification across a candidate comparison. Exclude labels and unrelated marks. Set the minimum area from the smallest meaningful mark at the chosen scale. Keep that setting fixed across views. Inspect the proposed view yourself. A patch count can flag an occlusion, but cannot establish identity, chemistry or stoichiometry. Skip pixel counting when marks touch by design or cannot be isolated.

## Local tools

From the concept-figure directory, inspect before selecting. Page and occurrence numbers start at one. The first two commands only print an inventory. The last command writes the requested native PNGs and a manifest with hashes, dimensions and placement transforms.

```sh
uv run --with pillow python scripts/render_assets.py model.png --width-mm 56
uv run --with pymupdf python scripts/render_assets.py source.pdf --page 3
uv run --with pymupdf python scripts/render_assets.py source.pdf --page 3 --take 1 3 --out assets --width-mm 56
```

Import the helper in the generator with the scripts directory on the Python path. Declare the SVG xlink namespace. For a local render use the first choice below. For the selected PDF occurrence use the second choice **instead**, since the raw PNG alone may be upside down.

```python
from pathlib import Path
import json
from render_assets import effective_ppi, local_image, svg_image

directory = Path("assets")
item = local_image(directory / "model.png")
# For PDF placement use the manifest entry in place of local_image.
# item = json.loads((directory / "renders.json").read_text())["images"][0]
print(effective_ppi(item, width_mm=56))
tag, height = svg_image(directory, item, x=12, y=20, width=320)
```

Insert the returned tag in a named SVG group with no additional stretching. For the HTML kit use an image element for upright local assets or wrap the placed image in an SVG. Inspect the result in the destination. Measure the effective pixels per inch of *each* image at its final physical size, including insets. Raising the proof dpi cannot recover missing detail. When comparing to the source inspect the native image, rendered composition, grayscale, enlarged crops, extracted PDF fonts and final PDF image dimensions. Watch for swapped states, clipped boundaries, substituted type and detached pointers.
