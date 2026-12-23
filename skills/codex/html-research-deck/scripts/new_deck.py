#!/usr/bin/env python3
"""Scaffold an HTML deck folder from this skill's assets, in the research theme.

usage: new_deck.py DEST --title "Talk title" [--lang ko] [--slides title,figure,closing] [--force]

DEST gets css/, js/, vendor/ (engine + theme + fonts + KaTeX), assets/figs/, qa/ and an index.html assembled from
templates/index.template.html (the shape sprite inlined) with the requested slide fragments in order (templates/slide-*.html, default
title,figure,closing). A deck on one carrying picture is started by new_stage.py instead.
With --force an existing DEST keeps its files and only index.html is rewritten (a backup index.html.bak is kept).
Standard library only.
"""
import argparse
import shutil
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / 'assets' / 'deck'
TEMPLATES = ASSETS / 'templates'


PREFIX, DEFAULT = 'slide-', 'title,figure,closing'


def available_slides():
    return sorted(p.stem[len(PREFIX):] for p in TEMPLATES.glob(PREFIX + '*.html'))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('dest', help='deck folder to create (absolute path recommended)')
    ap.add_argument('--title', required=True, help='window title of the deck')
    ap.add_argument('--lang', default='ko', help='html lang attribute (ko or en)')
    ap.add_argument('--slides', help='comma-separated slide fragments, in order: ' + ', '.join(available_slides()))
    ap.add_argument('--force', action='store_true', help='allow an existing DEST; rewrite index.html only')
    a = ap.parse_args()

    dest = Path(a.dest).expanduser().resolve()
    if dest.exists() and not a.force:
        sys.exit(f'{dest} already exists; pass --force to rewrite its index.html')
    names = [s.strip() for s in (a.slides or DEFAULT).split(',') if s.strip()]
    frags = []
    for n in names:
        p = TEMPLATES / f'{PREFIX}{n}.html'
        if not p.is_file():
            sys.exit(f'unknown slide template "{n}"; available: {", ".join(available_slides())}')
        frags.append(p.read_text(encoding='utf-8').strip())

    dest.mkdir(parents=True, exist_ok=True)
    for sub in ('css', 'js', 'vendor'):
        target = dest / sub
        if not target.exists():
            shutil.copytree(ASSETS / sub, target)
    (dest / 'assets' / 'figs').mkdir(parents=True, exist_ok=True)
    (dest / 'qa').mkdir(exist_ok=True)

    tpl = (TEMPLATES / 'index.template.html').read_text(encoding='utf-8')
    sprite = (ASSETS / 'sprite-research.svg').read_text(encoding='utf-8').strip()
    html = (tpl.replace('{{TITLE}}', a.title).replace('{{LANG}}', a.lang)
            .replace('{{SPRITE}}', sprite).replace('{{SLIDES}}', '\n\n'.join(frags)))
    index = dest / 'index.html'
    if index.exists():
        shutil.copy2(index, dest / 'index.html.bak')
    index.write_text(html, encoding='utf-8')
    print(index)
    print(f'slides: {", ".join(names)}')
    print('next: edit index.html; then scripts/check_deck.py, scripts/shots.sh, scripts/export_pdf.sh (see references/qa.md)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
