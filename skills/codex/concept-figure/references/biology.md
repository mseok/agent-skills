# Biology illustration

The method for every biological subject: animal, person, organ, tissue, cell, organelle, protein. For these subjects it takes priority over the general drawing guides. Use it for the picture itself; labels, panels and plots around it follow the figure or the slide it goes into.

The result is a picture people want to look at and that a specialist finds correct. Everything is vector and every part is a named group.

## 1. Turn the request into a scene brief
A one-line request leaves out the picture. Decide it before drawing and write it to `scene.md`, in under 100 words per picture:
- **What the viewer sees first**, in one sentence. One subject fills about three quarters of the canvas.
- **What happens**, if the subject is an event: what changes, and the one thing that carries through it. Draw that same thing before, during and after (the cargo in the sac, in the neck and in the free vesicle), so the event reads without arrows or words. Colour it as the accent.
- **View and cut**: from where, what is opened, peeled back or pulled out so the inside explains itself. Cut along one clean plane through the place where it happens, wide enough to see in; a small window in a closed surface looks like a sticker. Prefer one solid object seen at an angle to a row of flat icons.
- **Cast**: each part, where it sits, what lies in front of what, how many, and the one feature that makes it recognisable without a label.
- **Pigments**: one calm colour per kind of part, the strongest contrast on the part that matters, quiet neutrals for the rest. Paper #FBFCFC, ink #0E2A33.
- **Facts to get right**: order of layers, sides of a membrane, counts, contacts, handedness. Look up what you are not sure of. For proteins name the structure entries. Note what stays schematic.

## 2. Draw
**Animals, organs, tissue, cells, organelles: draw each one directly with curves for this scene.** No stock shapes, no stamped copies of one blob.
- Build a part in layers: silhouette in its base colour; two to four flat tone shapes clipped to it that follow the form, light from the upper left; one small highlight; then ink.
- Ink is a filled stroke that swells and tapers, heavier on the shadow side and where forms overlap, thin inside. Outer contour strongest.
- Make overlaps real: a layer has a visible thickness at its cut edge and drops a soft-edged flat shadow on the layer below. Things that hold each other touch.
- Repeated parts vary in length, angle and curvature along their parent. Repeating patterns stay in register where biology keeps them in register.
- Give every kind of part its own silhouette, so that it is recognised with the colours removed.

**Proteins: use real coordinates.** [protein.py](../scripts/protein.py) turns structure files into flat-toned vector surfaces at one scale, moves molecules as rigid bodies and checks them. Do not draw a known protein as an invented blob. Turn the assembly until the contact or feature that matters is visible in projection, and leave open paper around it. Linkers, disordered tails, sugars and lipids are drawn schematically with curves around the projected anchors.

Work in the project's folder. The protein tools need no installation:
`PYTHONPATH=<this skill>/scripts uv run --no-project --with moderngl,scipy,scikit-image,gemmi,numpy python draw.py`
Side chains, ligand contacts and pockets that must be read atom by atom are rendered in PyMOL as described in the main skill file.

## 3. Taste
- Never gross: no surfaces packed with dots or holes, no raw-flesh reds, no hairy or finger-like fringes in masses, no wet gloss. Where nature is crowded, draw fewer, larger, smoother ones.
- Avoid accidental faces and eyes: a pale almond with a dark round nucleus reads as an eye. Change its shape, angle or value.
- Detail gathers at the focus and thins out toward the edges. No candy gradients.

## 4. Look, then fix
Render to PNG (`scripts/svg_png.sh 1600 1000 file.svg`) and look at the whole picture at full size, then at enlarged crops of the focus, the joins and the edges. Write down the three weakest places and redraw them, not just polish them. Do at least three rounds, and check once in gray and once at a quarter size. Typical faults: gaps between things that should touch, parts floating or poking through a wall, a part on the wrong side of a layer, broken or dashed ink, tone bands that look like facets or streaks, translucent patches with a visible straight edge, empty holes beside an inserted protein.

## 5. Check
- `scripts/check_svg.py file.svg` : no bitmaps or filters, named groups, unique ids, size.
- `Scene.report()` in `protein.py` : no mirrored molecule, no clash, the intended partners are the closest ones.
- Reread `scene.md` against the picture, item by item. Report what is schematic and what is still weak.

## 6. Put it in a figure or a slide
- Draw the picture without text. Names, leaders and arrows go on top in the figure's or the deck's own type, so that they stay editable and the picture can be reused.
- `scripts/inline_svg.py drawing.svg --id crypt --box X Y W H` prints one group to paste into a slide scene or a figure: it drops the paper rectangle, keeps ids apart when several drawings share a page and fits the box. Label it there, and check in the render that every leader ends on the part it names.
- Keep one light direction, one scale of line and one pigment per kind of part across all pictures of the same document.
- The same actor keeps its drawing in every state and panel. Reuse the group and change only what the event changes.
