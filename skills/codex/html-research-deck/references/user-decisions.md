# Research presentations

## Format and approval

- Develop the storyline and production in this skill. For a new talk, look for one picture that can carry the whole talk while the storyline is still being composed, and show it to the user with the flow (2026-12-23). When one fits, the deck is a camera moving through it. Otherwise use the research HTML theme, including for interactive HTML. [Research theme](research-theme.md) [One carrying picture](carrying-picture.md) Use the bundled twelve-slide dissertation template for PPTX, PowerPoint or Keynote requests. The two HTML layouts are kept fully separate, each with its own guide and tools, behind one shared storyline step. The Folio layout was dropped (2026-12-23).
- Reuse an approved storyline for a request to work as before. After agreeing on the flow for a new talk, show two or three representative slides including one mechanism figure. Compare the design with the accepted three-slide sample `taste-sample-20261030-v4`. This is the single design checkpoint before the full build. Skip it for a handoff that already passed, a headless build or a revision. Test new theme ideas on a copy of the accepted Latent SI v17 deck and obtain approval before adopting them into the theme. Keep the near-parallel paths on its slide 4 as drawn. They are acceptable in that example.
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

## What the audience sees

- Use a plain white ground in the research theme too (2026-12-23). Put figures directly on it. Reserve cards for individual charts or equations and for the closing line. Align the title, content, citation and closing line to a common edge. Keep one 24 px gutter within a slide. Place neither decorative quote bars nor a box behind the title. Include a cover QR only on request.
- State the slide's point in a short title (4–10 words, a noun phrase for Korean slides). End with one lesson or number. Keep panel commentary to two or three lines and put the rest in speaker notes. Use the paper's precise English term when translation obscures the meaning and explain it on first use. Keep terms consistent in the storyline glossary. Place attribution in the citation line. Keep rubric codes, section-label prefixes and paper locators out of visible copy. [Message style](message-style.md)
- For prior work, state the idea that carried over and the limitation the new method addresses. For an LLM agent, show its place in the loop with one count and one decision rule. Identify the method or setting and what the paper actually measured.
- Mark the closing question panel as `owner: user` in `storyline.json`. On initial creation, give it a content heading and two or three questions. Exclude it from automatic revisions. If evaluation flags a factual error there, the coordinator corrects the wording, records the change and reruns both message and layout checks.
- Biology is drawn beautifully as vector SVG for each slide (2026-12-23). The user named this the main goal: mice, people, organs, tissue, cells, proteins and organelles. Use the method of `concept-figure` ([biology illustration](../../concept-figure/references/biology.md)) in place of sprite shapes whenever such a subject carries the slide. Never draw it gross: no packed dots or holes, no raw-flesh reds, no massed hairs.
- Never use a horizontal ball-and-stick plot, that is a lollipop or a dumbbell (2026-12-23). This holds for every deck and figure.
- Use static textbook-style SVG to show mechanisms through to the claimed consequence. Give a curved arrow a head tangent to its path. Draw densities from code and real samples, fade them along their level sets and keep points inside the visible cloud. Render structures with PyMOL or RDKit. Typeset subscripts and equations with KaTeX. Show the equations in a derivation and keep each relation on one line.
- Use 24 px bold as the base, 22–24 px for body text and labels, 24 px for lane headers and 26–28 px for emphasis. Reserve smaller type for reference notes or a dense 30-row chart, with a 19 px floor. Place range indicators beside the data. Keep lines clear of labels and fill panels without uneven empty bands. Standard panel bottom gaps stay within 24 px of the top gap and at most 80 px. [Design system](design-system.md)
- Supported options include a section tracker, source equation numbers, closing result tiles, backup slides with three-rule tables, stepwise reveals on dense slides and the L, Z and T presenter keys.

## Rendering and evaluation

- Run the layout checker and inspect the render for clipping, collisions, tight or off-center text, broken TeX, low contrast and low-resolution crops. Flag text below 4.5:1 contrast, or 3:1 for bold type at least 22 px. Check crop quality against native source pixels. Repeating a graph, spreading two bars too far apart or leaving the final slide empty also warrants inspection. Demonstrate each new check on the earlier faulty render. Resolve every layout error and account for remaining warnings. [QA procedure](qa.md)
- Give GPT builders the nearest worked scene and its code from the approved Opus-style kit. Apply GPT-specific guidance to those builders only. Use appropriate graph templates or a paper crop and reserve the causal-node helpers for causal graphs. Keep Claude builder prompts and judges independent of GPT-specific notes.
- In a scored research-theme improvement run, evaluate design and message separately against the frozen rubrics with fresh judges. The message score combines 50 measured points and 50 independently judged points. Both must reach 90/100. Start the judged loop with three draws. If a single design draw barely clears 90, take two more and report the median. For Astra or Sol at high or xhigh, equivalence to the accepted Claude baseline on the research theme means a difference within ±3 points on **each** dimension. Sonnet 5.5 is an accepted Claude comparison baseline for permitted material. [Builder and evaluation protocol](loops-and-builders.md)
