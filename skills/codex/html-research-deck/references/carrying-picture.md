# One carrying picture

The whole talk is one drawing, and each slide is a camera stop inside it. The listener always knows where they are, and each message is something that happens in front of them: a block disappears, a layer lights up, a gap widens.

This is the layout for a talk whose user chose the moving camera (`SKILL.md`, Storyline step 3). The picture is found **with the storyline, before approval**. It decides the order of the slides, what one slide may carry and what becomes a note, so it cannot be added afterwards.

## 1. Find it while the storyline is still open

1. **Say the talk in one sentence about a thing and what happens to it**, without method names: "Drug discovery follows an order, one step is missing from it, and we put it back." If no such sentence exists, the talk has two arguments or none. Settle that with the user first.
2. **See what kind of sentence it is.**

   | the talk says | the picture | what moves |
   |---|---|---|
   | an order of work, and something wrong or new in it | the path, with the real object standing on every step | a step is missing, moves, is put in |
   | a cause at one scale and its effect at another | the largest thing, with the next one at its true place inside | the camera goes in and comes back |
   | a system or model in which one thing is changed | the whole system, its parts countable | one part lights up, is added, is exchanged |
   | two alternatives meet the same test | the same scene side by side | one thing between them changes, the distance grows |
   | something accumulates, runs out or is caught up | the amount itself, as a length or as real things | it runs, and each side stops where it stopped |

3. **Write every core message as an event:** what was there before, what is different now. One event per slide. A message without an event is usually background for its neighbour, a speaker note or a backup slide; two events are two slides. Propose these changes to the user: this is where the picture improves the storyline.
4. **Think of three pictures of different kinds** and test each. The first idea is rarely the best one.
   - Cover the titles. Does a stranger say the message from the change alone?
   - Does the change show **what** happened, or only when or where? On a calendar, a timeline, a map or a list of parts, "this mark lights up" says when or where. Such a picture carries a talk whose message is time or place, and no other. A slide that has to open a framed card over the picture to say its message is a plain slide.
   - Can everything on it be the actual object (the cell, the layer, the sample, the month)? A device that only puts real objects in order (a row of blocks, an axis, a stream) is fine. A metaphor that needs explaining (a bridge, a mountain, a puzzle) is not.
   - Take each object away in thought. What does the listener no longer learn? An object with no answer goes: an emblem of the field, something left over from another deck, a thing that only fills the place. The same holds for depth: draw in three dimensions when the third one says something (inside and outside, in front of and behind), not to dress up a flat list or chart.
   - Does every number have a place, on the thing it was measured on?
   - Does it claim anything the evidence does not: a size, an order, a cause, an equality?
   - Do all stops fit in one drawing, within about twenty times zoom?
5. **Show it to the user with the storyline.** Before the slide table: the one sentence, the recommended picture and why it fits, on how many of the content slides the change alone says the message (name the others), and the runner-up in one line. In the table, `visual` says where the camera stands and what changes from the slide before. Then ask one question: does this picture carry your talk? Add a rough storyboard when words leave it open: the world in plain grey shapes, one frame per slide (section 6 commands plus `scripts/contact_sheet.sh`). It takes minutes and settles more than a paragraph.
6. **When none passes, say so and propose the research theme.** Surveys of many papers, lists of unrelated results, benchmark reports and long derivations often have no such picture; a forced one hides the content. In a longer talk the picture carries the core and returns after each excursion; the title, a definition, a large table and backup slides are plain slides in the same type and colours. If it carries fewer than half of the content slides, it is not carrying the talk.

Record the choice in `storyline.json`: `brief.layout = "picture"`, `brief.picture` = the picture in one sentence, and for each slide `stop` and `change`, or `plain: true` ([format](storyline-format.md)).

**Worked example** (the user's favourite of the first trial). Messages: a good drug needs three things known; in practice the third is learned last; learn it before the design. Sentence: an order of work with a missing step. Picture: a row of stone blocks, on each the real thing learned there (the leukemia cell, the protein with the drug in its groove, the platelet that must be spared). Events: the three blocks stand there; the third is gone and what stood on it turns up far down the row; it is put back before the design. A flow chart with the same words would have needed a caption to say this.

## 2. Plan the stops

`plan.md`, one row per slide, before drawing: the sentence the audience can say afterwards; camera; the one change; at most three numbers and where they sit; the words on the slide.

## 3. Draw one world

- **One drawing, one level.** Every slide is a camera inside it. The first trial's weakest talk used three separate drawings faded into each other: the transitions looked like double exposures. Give the stops their places in the world first (perspective, scale, spacing), then draw. A second level only when scales differ by more than about twenty times, laid exactly over its small version.
- Biology by `../../concept-figure/references/biology.md`. Everything else in the same hand: dark tapered ink, two to four flat tones, light from the upper left, a visible thickness, a cut where the inside matters. Draw the real thing, never a box with its name in it.
- White ground. A tint is used only where it means something (a dose range, the step in question).
- The picture may run off the edges, and its subject takes at least half the stage on every slide. Few large forms; detail only where the message is.
- **Close-ups keep what the wide view showed.** An organelle keeps its inner structure when it grows, and everything large on a slide is named on that slide, even if it was named before. A flat pink capsule was not recognised as the mitochondrion of the slide before.
- In a close-up the surroundings are either fully there or gone (`data-on`, a white area over them). A faint trace of the wide view behind the title and the numbers looks like dirt.
- A name that stays with its object over several slides is lettering in the picture, not an overlay: it has to move and grow with the object.
- The same object keeps its colour, shape and place until the message changes it. `OBJ` for the thing studied, `ACC` for the one point, `AUX` for a third thing; say what a colour means beside its first use.

## 4. Put the message on it

- Title: what happens, in the listener's words, one line. Under it one short line, which is the storyline's `closing`; there is no closing card. Copy rules: [message-style.md](message-style.md).
- Results sit on the thing they were measured on: a number beside its protein, a curve over its layers. A plot is drawn large, with its axis in plain words, the unit, n and direct labels. Never a horizontal ball-and-stick plot.
- One number per slide may be large (70 to 110 px). A number stands with the thing it measures: beside a gap arrow only the size of the gap.
- Leave a calm side for reading, or use `quiet()` over a close-up. Read every label aloud together with what it touches: "found here" standing on the wrong block is a wrong statement.
- No cards, panels, frames, icons as decoration or bullet lists. Text at least 22 px, under 60 words; the rest goes into `note()`.
- The source line names papers and structures, and says what is schematic, fitted or predicted. Where the picture reaches the bottom of the page, `cite(text, on='#93C1C8')` (the colour under the line) keeps line and page number readable; over drawers, papers or other detail move the camera instead.

## 5. Move, or do not

**One deck serves both.** With movement (the default) the camera travels between the stops. Without it every slide is simply there at the next key press, as in an ordinary deck. The pictures, words and PDF are the same. `Deck(..., motion=False)` builds the version that opens without movement, and the `M` key switches either version while presenting. Once the user has chosen this layout, build with movement unless they ask for the other; that is not a second question. Every slide must therefore be complete at rest: what happened since the slide before is also readable from the still picture and its title.

With movement, the words belong to the picture. Names, numbers and leaders ride along with it while they fade, the picture changes on the way, and the new words settle in as the camera stops. The engine does this. Words that stay fixed on the screen while the picture moves under them look like a mistake.

- `data-on="1 3"` on a group: it is there on those slides only. `data-from="70 -120"`: it leaves to, and comes from, that offset; a captive lifts out, a drug comes in.
- `data-when="start"`: it leaves with the first step. Give it to everything that would lie under the new words, or be in the way of the zoom (an old graph where the next equation arrives).
- Lettering drawn into the picture is `<text data-on="...">` of its own, not part of a larger group: then it leaves and arrives with the other words.
- A move must not stutter: the user stopped at that on a 14-slide talk whose pictures they liked. Run `stage_smooth.py`. When a move is SLOW, look for filters, masks, blurs, embedded photographs far larger than they are shown, or many thousands of points outside the view, before taking anything off the picture.
- An exchange inside an object (the same protein with and without its ligand) is drawn as layers in one pose, so that the body stays and only its content moves.

## 6. Build, look, fix

```sh
python3 scripts/new_stage.py /abs/<talk>-deck --name talk --title "…" --lang ko    # kit/, art/, src/build.py
cd /abs/<talk>-deck
kit/stage_run.sh src/build.py                       # talk.html (one file), slides/, talk-print.html
kit/stage_shot.sh . talk                            # out/talk-1.png …; add stops: 1.5 is the middle of the move from 1 to 2, 1.2 the words leaving, 1.85 the new ones arriving
uv run --no-project --with pillow,numpy python kit/stage_check.py . talk
uv run --no-project --with playwright python <skill>/scripts/stage_smooth.py . talk    # work per frame of every move; no move may be SLOW
uv run --no-project --with playwright,pillow,numpy python <skill>/scripts/check_window.py talk.html    # the whole stage in a laptop, a 4:3 and a wide window
kit/stage_pdf.sh . talk                             # one vector page per slide
```

API: the docstring of `scripts/stage.py`. Slow drawings go into separate scripts that write into `art/`, so that several can run at once and the build stays fast. `check_deck.py` and `check_layout.py` measure the other layouts and are not used here; `stage_check.py` takes their place. Fact check, copy lint by eye, PDF, publishing and archiving stay as in `SKILL.md`.

Look at every slide at full size and at the middle of every move. As a stranger: what do I see first, what happened since the last slide, what is the point? If the answer is not the message within three seconds, change the picture, not the caption. Then as a specialist for what is wrong, and as a designer for what is empty, crowded, small or generic. Redraw the weakest slide completely at least once. At least three rounds. Press the keys once with movement and once after `M`. The checks measure whether a slide is clean, not whether the picture says the message: a deck with zero errors can still be the wrong picture.

## Accepted sample and limits

`assets/stage-gallery/overview.jpg`: three talks of three slides from 2026-12-23 (order of work, two cells, a model). They set the standard of finish. Look at them after your own plan is written, and never reuse their pictures for another subject. A 14-slide journal-club talk built the same way was accepted on 2026-12-23, after its stutter was fixed. Still show the two- or three-slide benchmark of `SKILL.md` first: the world, the first stop and the turning point.
