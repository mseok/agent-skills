# Research presentations

## Format and approval

- Develop the storyline and production in this skill. For a new talk, ask at the start which way the deck should work: one picture with a moving camera, or slide by slide in the research theme (2026-12-23). The user sees the choice as depending on the kind of talk, so recommend one with its reason and let them choose. For the first way, look for the picture while the storyline is still being composed and show it with the flow. Use the research theme when they choose it, for interactive HTML, and when no picture fits. [Research theme](research-theme.md) [One carrying picture](carrying-picture.md) Use the bundled twelve-slide dissertation template for PPTX, PowerPoint or Keynote requests. The two HTML layouts are kept fully separate, each with its own guide and tools, behind one shared storyline step. The Folio layout was dropped (2026-12-23).
- Reuse an approved storyline for a request to work as before. After agreeing on the flow for a new talk, show two or three representative slides including one mechanism figure. This is the single design checkpoint before the full build. Skip it for a handoff that already passed, a headless build or a revision.
- Archive slides as a PDF and the original-length script as Markdown under `Slides/`. Name them by date and title without a version suffix, and link both from the presentation note. [Archive procedure](workflow.md)

## One carrying picture (2026-12-23)

The user judged a trial of three talks with three slides each. The drug-discovery talk, one drawing with a moving camera, was the best by far; REPA, built the same way, was all good; BCL-2, three drawings faded into each other, had disappointing transitions.

- Keep one drawing per talk and move the camera inside it.
- When the camera moves, let the words travel with the picture and fade as they go, and let the new words settle in as it stops. The user chose this over taking the words off first.
- Keep two versions of such a deck available: with movement, and without it, as the decks were before. Movement is the default. One file holds both, and the M key switches.
- A move must run without stutter. The user noticed it at once on the 14-slide talk. `scripts/stage_smooth.py` must report no slow move before delivery; do not simplify the picture before the cause is measured.
- Use a plain white ground. The user finds coloured slide backgrounds unfamiliar.
- Keep every object recognisable and named in a close-up. A simplified, unlabelled mitochondrion was not understood.
- Show nothing outside the 16:9 stage, whatever the shape of the window.

## Talks in the speaker's own voice (2026-12-29)

From the year-end talk of 2026-12-29, for which several complete decks were built before its content was settled. The user asked that these rules serve other talks and not be fitted to that one (2026-12-30). [Procedure](personal-talk.md)

- Settle the content of every slide with the user before building or varying the design. Show each slide as its key content and how it is shown, not as a script.
- Add no wit, and no story about preparing the talk. Do not put the user's chat wording on a slide as it stands.
- Leave out technical detail that the audience does not need for the point. Prefer real examples from the user's records wherever there are some.
- Every object needs a reason to be there. The user rejected a world in forced 3D that repeated flat slides, with proteins beside a story that had none, although it had passed all checks.
- A request to see what the updated skill makes means a new build, not a look at earlier decks.
- The deck the user kept was made outside both layouts: shapes of one slide turned into those of the next. It is one accepted deck, not a third layout, and its accent bars and boxed text stay outside the design rules. Offer such a form only when the user asks for movement of that kind.

## What the audience sees

- Use a plain white ground in the research theme too (2026-12-23). Put figures directly on it. Reserve cards for individual charts or equations and for the closing line. Align the title, content, citation and closing line to a common edge. Keep one 24 px gutter within a slide. Place neither decorative quote bars nor a box behind the title. Include a cover QR only on request.
- State the slide's point in a short title (4–10 words, a noun phrase for Korean slides). End with one lesson or number. Keep panel commentary to two or three lines and put the rest in speaker notes. Use the paper's precise English term when translation obscures the meaning and explain it on first use. Keep terms consistent in the storyline glossary. Place attribution in the citation line. Keep rubric codes, section-label prefixes and paper locators out of visible copy. [Message style](message-style.md)
- For prior work, state the idea that carried over and the limitation the new method addresses. For an LLM agent, show its place in the loop with one count and one decision rule. Identify the method or setting and what the paper actually measured.
- Mark the closing question panel as `owner: user` in `storyline.json`. On initial creation, give it a content heading and two or three questions. Exclude it from automatic revisions. If evaluation flags a factual error there, the coordinator corrects the wording, records the change and reruns both message and layout checks.
- Biology illustrations (mice, people, organs, tissue, cells, organelles, proteins) follow `concept-figure` ([biology illustration](../../concept-figure/references/biology.md)) in place of sprite shapes whenever such a subject carries the slide: editable vector curves, coordinate-based `protein.py`, or native Nano Banana 3 transparent RGBA cutouts / `svg_layering` beneath live editable vector labels (never generated images for data plots or measured poses). Never draw it gross: no packed dots or holes, no raw-flesh reds, no massed hairs. Avoid contrived drawn people in talk scenes.
- Never use a horizontal ball-and-stick plot, that is a lollipop or a dumbbell (2026-12-23). This holds for every deck and figure.
- Use static textbook-style SVG to show mechanisms through to the claimed consequence. Give a curved arrow a head tangent to its path. Draw densities from code and real samples, fade them along their level sets and keep points inside the visible cloud. Render structures with PyMOL or RDKit. Typeset subscripts and equations with KaTeX. Show the equations in a derivation and keep each relation on one line.
- Use 24 px bold as the base, 22–24 px for body text and labels, 24 px for lane headers and 26–28 px for emphasis. Reserve smaller type for reference notes or a dense 30-row chart, with a 19 px floor. Place range indicators beside the data. Keep lines clear of labels and fill panels without uneven empty bands. Standard panel bottom gaps stay within 24 px of the top gap and at most 80 px. [Design system](design-system.md)
- Supported options include a section tracker, source equation numbers, closing result tiles, backup slides with three-rule tables, stepwise reveals on dense slides and the L, Z and T presenter keys.

## Rendering and evaluation

- Run the layout checker and inspect the render (in T3 Code `html_preview` / `html_render` or full-size PNGs) for clipping, collisions, tight or off-center text, broken TeX, low contrast and low-resolution crops. Flag text below 4.5:1 contrast, or 3:1 for bold type at least 22 px. Check crop quality against native source pixels. Repeating a graph, spreading two bars too far apart or leaving the final slide empty also warrants inspection. Demonstrate each new check on the earlier faulty render. Resolve every layout error and account for remaining warnings. [QA procedure](qa.md)
