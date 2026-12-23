"""inline_svg.py drawing.svg --id crypt [--box X Y W H] > crypt.g : one <g> to paste inside another SVG (a slide scene, a figure panel).

Removes a full-canvas paper rectangle, prefixes every id with --id so that several drawings can share one document, and scales the
drawing into --box in the target's units (centred, proportions kept). Without --box the drawing keeps its own coordinates.
"""
import argparse, re, sys
from xml.etree import ElementTree as E

XL = '{http://www.w3.org/1999/xlink}href'


def inline(path, name, box=None):
    E.register_namespace('', 'http://www.w3.org/2000/svg'); E.register_namespace('xlink', XL[1:-5])
    root = E.parse(path).getroot(); tag = lambda e: e.tag.split('}')[-1]
    x, y, w, h = map(float, root.get('viewBox', f"0 0 {root.get('width', '0').rstrip('px')} {root.get('height', '0').rstrip('px')}").replace(',', ' ').split())
    if any(tag(e) == 'style' for e in root.iter()): sys.exit(f'{path}: has a <style> block that would leak into the page; write the colours on the elements')
    for e in list(root):
        if tag(e) == 'rect' and float(e.get('width', '0').rstrip('%')) >= w and float(e.get('height', '0').rstrip('%')) >= h: root.remove(e)
    ids = {e.get('id') for e in root.iter() if e.get('id')}
    for e in root.iter():
        if e.get('id'): e.set('id', f"{name}-{e.get('id')}")
        for k, v in list(e.attrib.items()):
            if k in ('href', XL): e.set(k, f'#{name}-{v[1:]}' if v[:1] == '#' and v[1:] in ids else v)
            elif 'url(#' in v: e.set(k, re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{name}-{m[1]})' if m[1] in ids else m[0], v))
    g = E.Element('{http://www.w3.org/2000/svg}g', {**{k: v for k, v in root.attrib.items() if k.startswith(('fill', 'stroke'))}, 'id': name})
    if box: s = min(box[2] / w, box[3] / h); g.set('transform', f'translate({box[0] + (box[2] - w * s) / 2 - x * s:.2f} {box[1] + (box[3] - h * s) / 2 - y * s:.2f}) scale({s:.5f})')
    g.extend(list(root)); return E.tostring(g, encoding='unicode')


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('svg'); a.add_argument('--id', required=True); a.add_argument('--box', nargs=4, type=float); a = a.parse_args()
    print(inline(a.svg, a.id, a.box))
