#!/usr/bin/env python3
"""new_stage.py /abs/<talk>-deck --name talk --title "Window title" [--lang ko]
Starts a carrying-picture deck (references/carrying-picture.md): art/, src/build.py, and kit/ with the engine, its checks, the fonts and the drawing tools of concept-figure.
Nothing in an existing folder is overwritten except kit/, which is only ever a copy."""
import argparse, shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
FIGURE = SKILL.parent / 'concept-figure'
STAGE = ('stage.py', 'stage_check.py', 'stage_shot.sh', 'stage_pdf.sh', 'stage_run.sh')
DRAW = ('ink.py', 'protein.py', 'check_svg.py', 'inline_svg.py', 'svg_png.sh')
VENDOR = SKILL / 'assets' / 'deck' / 'vendor'
FONTS = [SKILL / 'assets/stage/fonts/InterTight.woff2', SKILL / 'assets/stage/fonts/OFL-InterTight.txt', VENDOR / 'fonts/PretendardVariable.woff2', VENDOR / 'fonts/LICENSE-Pretendard.txt',
         *(VENDOR / 'katex/fonts' / f'KaTeX_{n}.woff2' for n in ('Main-Regular', 'Math-Italic', 'Caligraphic-Regular'))]
BUILD = """from stage import *
D = {folder!r}
d = Deck(D, {name!r}, {title!r}, lang={lang!r})      # motion=False opens without camera movement; M switches while presenting
# One world: draw it once in art/world.svg, then let every slide be a camera inside it.
# d.level('world', 'art/world.svg')
# s = d.slide('Title', 'One line under it', view=('world', 960, 540, 1920)); s.label('Name', part=(700, 400), at=(1300, 380)); s.cite('Source'); s.note('...')
d.save()
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('folder', type=Path); ap.add_argument('--name', required=True); ap.add_argument('--title', required=True); ap.add_argument('--lang', default='ko')
    a = ap.parse_args(); out = a.folder.resolve()
    if SKILL in (out, *out.parents):
        ap.error('build in the project, not inside the skill')
    kit = out / 'kit'
    for sub in ('art', 'src', 'out', 'kit/fonts'):
        (out / sub).mkdir(parents=True, exist_ok=True)
    for src in [HERE / n for n in STAGE] + [FIGURE / 'scripts' / n for n in DRAW]:
        shutil.copy2(src, kit / src.name)
    for src in FONTS:
        shutil.copy2(src, kit / 'fonts' / src.name)
    build = out / 'src' / 'build.py'
    if not build.exists():
        build.write_text(BUILD.format(folder=str(out), name=a.name, title=a.title, lang=a.lang))
    print(out)


if __name__ == '__main__':
    main()
