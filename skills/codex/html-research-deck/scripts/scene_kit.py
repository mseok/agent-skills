#!/usr/bin/env python3
"""scene_kit.py — the drawing kit of the accepted Claude Opus 5.5 decks, importable from any deck's work/build.py.

    import sys; sys.path.insert(0, '<skill>/scripts')
    from scene_kit import *
    init('<talk>/deck')                       # where assets/figs and index.html live
    ...
    write_deck([cover(...), slide(...), ...])

scripts/kit_gallery.py is the worked example: thirteen slides with toy content, rendered in assets/kit-gallery/. Copy a slide's code from there,
keep its sizes and positions, and change the content. Scene coordinates are local to the panel's <svg> (panel x, y + 20); fx() and tex() take the
same coordinates and add the padding themselves.

    cover()            title slide: the title sits on the stage, never in a white box; optional figure panel on the right
    slide(), panel(), notes(), lane()      a content slide; layout presets FULL, L2/R2, LW/RN, P3A/P3B/P3C pass check_deck.py's grid. Stage first: a panel is transparent and the
                       figure sits on the stage; panel(..., cls='panel card') is a white card for one thing among several, such as one small chart of six
    hero_bridge()      the big picture of a transport between two distributions: density field, sample paths, a filled profile at each end
    field(), strands(), vprof(), hprof()   its parts, for a smaller or partial version; Field is the density of x_t between the ends
    dens()             a 2-D distribution: density raster plus real samples (density.cloud); no outline around it
    chain()            a left-to-right row of actors joined by arrows, sized to fill the given width
    enc(), dec(), model_box(), grid(), photo(), picture()   one actor, one drawing on every slide
    bars(), legend(), big()                charts from numbers, with bold value labels and the key number large
    T(), lines(), tex(), fx()              text, several lines, a label with KaTeX, a KaTeX card (cls 'box' white, 'box blue' the deck's key equation; eq= the paper's equation number)
    tile()             a result tile of the closing slide: one figure, one number, one phrase (gallery 8)
    table()            a three-rule table for a backup slide (gallery 20); slide(..., backup=True) numbers it B1
    step(), at()       builds: reveal part of a dense scene at build 1, 2, …; the last build is the whole slide
    init(deck, sections=[…])               turns on the section tracker in the kicker row
    derive()           a derivation as a table: one row per step, its formula on one line and a phrase of what it gives
    node(), edge()     a causal graph only: variables and directed arrows trimmed to their rims
    ggraph(), ring_pts(), RING_TAIL, pair_line()     a graph as a structure: pale discs, thin lines, red outline on the change (gallery 16)
    paper_crop()       a line drawing of the objects the paper studies, cut from the PDF page with no white box (gallery 17); four slides at most, never a distribution, chart or mechanism
    gap_arrow()        the thin arrow from one whole figure to the next, in the gap between them
    plot_axes(), dots(), fit_line(), swarm(), box_stat()   small plots: scatter with a fit, dots on a number line, box plots
    arrow(), qarrow(), curve(), arr(), line(), rect(), card(), circle(), strand(), badge(), check_mark(), lock(), cross()
No reported number ever comes from these drawings; the cite line says what is schematic.
"""
import hashlib
import json
import math
import random
import re
import struct
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
from density import (Frame, bridge, brownian, cloud, gauss1, gaussian, gmm, laplace, laplace1, mixture1, profile, profile_path, samples, uniform,  # noqa: E402,F401
                     uniform1, write_png)

NAVY, INK, SOFT, MUTED = '#1D3A5F', '#1F2933', '#52606D', '#66727F'
BLUE, BLUED, PALE = '#4C72B0', '#2F4C7D', '#DCE6F5'
AMBER, AMBERD, STEEL, STEELD = '#D9A552', '#B7793A', '#7FA7C9', '#4F7CA3'
RED, CORAL, GRAY, GRAYL, GHOST = '#D1495B', '#E76F51', '#8E9AA6', '#CDD3D9', '#AEB7C0'
STAGE = '#FFFFFF'  # figures sit on the stage, so anything that cuts a line under it (a blocked arrow's ×) is stage-coloured; a deck built before 2026-12-23 keeps its warm #FAF8F3
BAR_OTHER = '#C5CDD5'

FULL = (110, 176, 1700, 722)
L2, R2 = (110, 176, 838, 722), (972, 176, 838, 722)
LW, RN = (110, 176, 1012, 722), (1146, 176, 664, 722)
P3A, P3B, P3C = (110, 176, 550, 722), (684, 176, 552, 722), (1260, 176, 550, 722)

BIMODAL = [(0.5, -1.25, 0.32), (0.5, 1.25, 0.32)]
XR2, YR2 = (-2.3, 2.3), (-2.3, 2.3)
DOTS = {STEEL: '#3F66A6', AMBER: AMBERD, '#9AA5B1': '#7C8894'}

_S = SimpleNamespace(deck=None, figs=None, cache_file=None, cache={}, sections=None)


def init(deck_dir, sections=None):
    """Set the deck folder (holds index.html and assets/figs); call once at the top of build.py.
    sections, the deck's section names in order, turns on the section tracker in the kicker row of every slide() whose section is in the list."""
    _S.sections = list(sections) if sections else None
    _S.deck = Path(deck_dir).resolve()
    _S.figs = _S.deck / 'assets' / 'figs'
    _S.figs.mkdir(parents=True, exist_ok=True)
    _S.cache_file = _S.figs / '.figcache.json'
    _S.cache = json.loads(_S.cache_file.read_text()) if _S.cache_file.exists() else {}


def write_deck(slides):
    """Replace the slides of deck/index.html (the head written by new_deck.py stays) and return the path."""
    mark = '<div class="viewport"><div class="stage">'
    index = _S.deck / 'index.html'
    doc = index.read_text(encoding='utf-8')
    head = doc[:doc.index(mark) + len(mark)]
    index.write_text(head + '\n\n' + '\n\n'.join(slides) + '\n\n</div></div>\n</body>\n</html>\n', encoding='utf-8')
    _S.cache_file.write_text(json.dumps(_S.cache, indent=0))
    print(f'{index} · {len(slides)} slides')
    return index


def _once(name, key, make):
    """A slow raster is rewritten only when its parameters change."""
    path = _S.figs / f'dens-{name}.png'
    digest = hashlib.sha256(repr(key).encode()).hexdigest()
    if _S.cache.get(name) != digest or not path.exists():
        make(path)
        _S.cache[name] = digest
    return f'assets/figs/{path.name}'


# ---------- text ----------
def T(x, y, s, size=24, w=None, fill=None, a=None):
    st = f'font-size:{size}px'
    if w:
        st += f';font-weight:{w}'
    if fill:
        st += f';fill:{fill}'
    anchor = f' text-anchor="{a}"' if a else ''
    return f'<text x="{x:g}" y="{y:g}"{anchor} style="{st}">{s}</text>'


def lane(x, y, s):
    return f'<text x="{x:g}" y="{y:g}" style="font-size:24px;font-weight:650;fill:{SOFT}">{s}</text>'


def inlabel(cx, cy, s, size=24, w=700, fill=None):
    return T(cx, cy + size * 0.36, s, size, w, fill, 'middle')


def lines(x, y, rows, size=24, lh=None, w=None, fill=None, a=None):
    lh = lh or round(size * 1.32)
    return ''.join(T(x, y + i * lh, r, size, w, fill, a) for i, r in enumerate(rows))


def big(x, y, s, size=36, fill=BLUE, a='middle'):
    """The one number a panel is about."""
    return T(x, y, s, size, 800, fill, a)


def fx(x, y, w, h, rows, size=26, cls='box', eq=None):
    """A formula card (HTML + KaTeX). Each row is one whole relation: never split a formula over two rows, widen the card or lower size to 24 instead.
    A row without $ is a caption line. cls: 'box' white card, 'box blue' the deck's key equation. eq is the paper's own equation number,
    shown small in the card's corner so a question can be traced to the paper (check it against the paper, never number a formula yourself)."""
    ps = ''.join(f'<p>{r}</p>' if '$' in r else f'<p class="k">{r}</p>' for r in rows)
    tag = f'<span class="eqn">eq. {eq}</span>' if eq else ''
    return f'<div class="fx {cls}" style="left:{x + 20:g}px;top:{y + 20:g}px;width:{w:g}px;height:{h:g}px;font-size:{size}px">{ps}{tag}</div>'


def tex(x, y, s, size=24, w=600, color=None, a='start'):
    """A label with KaTeX: y is the baseline, x the start, middle or end by a."""
    tr = {'start': '', 'middle': 'transform:translateX(-50%);', 'end': 'transform:translateX(-100%);'}[a]
    col = f'color:{color};' if color else ''
    return f'<div class="fx" style="left:{x + 20:g}px;top:{y + 20 - size * 1.02:g}px;font-size:{size}px;font-weight:{w};{col}{tr}">{s}</div>'


# ---------- shapes ----------
def line(x1, y1, x2, y2, stroke=GRAY, sw=2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{stroke}" stroke-width="{sw:g}"{d}/>'


def rect(x, y, w, h, rx=10, fill='#fff', stroke=GRAY, sw=2, dash=None, op=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    o = f' fill-opacity="{op}"' if op is not None else ''
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}" fill="{fill}" stroke="{stroke}" stroke-width="{sw:g}"{d}{o}/>'


def circle(cx, cy, r, fill='#fff', stroke='none', sw=2, op=None, dash=None):
    o = f' fill-opacity="{op}"' if op is not None else ''
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:g}" fill="{fill}" stroke="{stroke}" stroke-width="{sw:g}"{o}{d}/>'


def curve(d, kind='ar', sw=None, dash=None):
    """kind: ar grey, ard dark grey, arb blue, grad blue dashed (a gradient), arc coral. The head sits on the tangent (sprite markers)."""
    style = {'ar': ('ar', 'ah', ''), 'ard': ('ar', 'ahd', f'stroke:{SOFT}'), 'arb': ('arb', 'ahb', ''),
             'grad': ('arb', 'ahb', 'stroke-dasharray:9 6'), 'arc': ('ar', 'ahc', f'stroke:{CORAL}')}[kind]
    st = style[2]
    if sw:
        st += f';stroke-width:{sw}'
    if dash:
        st += f';stroke-dasharray:{dash}'
    st = f' style="{st}"' if st else ''
    return f'<path class="{style[0]}" d="{d}" marker-end="url(#{style[1]})"{st}/>'


def arrow(x1, y1, x2, y2, kind='ar', sw=None, dash=None):
    return curve(f'M{x1:g} {y1:g} L{x2:g} {y2:g}', kind, sw, dash)


def qarrow(x1, y1, cx, cy, x2, y2, kind='ar', sw=None, dash=None):
    return curve(f'M{x1:g} {y1:g} Q{cx:g} {cy:g} {x2:g} {y2:g}', kind, sw, dash)


def arr(x1, y1, x2, y2, color=GRAY, sw=2.6, dash=None, size=14):
    """A straight arrow in any colour, for the cases arrow()'s four kinds do not cover. The shaft stops short of the head, which sits on the line."""
    d = math.hypot(x2 - x1, y2 - y1) or 1
    ux, uy = (x2 - x1) / d, (y2 - y1) / d
    bx, by = x2 - ux * size, y2 - uy * size
    nx, ny = -uy * size * 0.48, ux * size * 0.48
    return line(x1, y1, bx + ux * 2, by + uy * 2, color, sw, dash) + f'<path d="M{x2:.1f} {y2:.1f} L{bx + nx:.1f} {by + ny:.1f} L{bx - nx:.1f} {by - ny:.1f} Z" fill="{color}"/>'


def strand(pts, stroke=NAVY, sw=1.6, op=0.55, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    points = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    return f'<polyline points="{points}" fill="none" stroke="{stroke}" stroke-width="{sw:g}" stroke-opacity="{op:g}" stroke-linejoin="round"{d}/>'


# ---------- actors: one drawing on every slide ----------
def _trap(cx, cy, w, hl, hr, lab, size, ghost):
    x0, x1 = cx - w / 2, cx + w / 2
    pts = f'{x0:.1f},{cy - hl / 2:.1f} {x1:.1f},{cy - hr / 2:.1f} {x1:.1f},{cy + hr / 2:.1f} {x0:.1f},{cy + hl / 2:.1f}'
    if ghost:
        shape = f'<polygon points="{pts}" fill="none" stroke="{GHOST}" stroke-width="2.4" stroke-dasharray="7 5"/>'
    else:
        shape = f'<polygon points="{pts}" fill="url(#gGray)" stroke="{GRAY}" stroke-width="2.4"/>'
    return shape + (inlabel(cx, cy, lab, size, 700, MUTED if ghost else None) if lab else '')


def enc(cx, cy, w=130, h=100, narrow=0.5, lab='encoder', size=24, ghost=False):
    """Encoder: wide on the left, narrow on the right."""
    return _trap(cx, cy, w, h, h * narrow, lab, size, ghost)


def dec(cx, cy, w=130, h=100, narrow=0.5, lab='decoder', size=24, ghost=False):
    """Decoder: narrow on the left, wide on the right."""
    return _trap(cx, cy, w, h * narrow, h, lab, size, ghost)


def model_box(cx, cy, w=240, h=84, lab='model', size=26):
    """The deck's main model: the one solid blue actor, the same box on every slide."""
    return rect(cx - w / 2, cy - h / 2, w, h, 14, BLUE, BLUED, 2.4) + (inlabel(cx, cy, lab, size, 700, '#fff') if lab else '')


def grid(cx, cy, s=60, ghost=False):
    """A latent code as a small grid; ghost = not observed."""
    out = rect(cx - s / 2, cy - s / 2, s, s, 8, 'none' if ghost else '#EEF2F7', GHOST if ghost else '#5F718A', 2.2, '6 5' if ghost else None)
    if not ghost:
        for k in (1, 2):
            out += line(cx - s / 2 + k * s / 3, cy - s / 2, cx - s / 2 + k * s / 3, cy + s / 2, '#5F718A', 1.4)
            out += line(cx - s / 2, cy - s / 2 + k * s / 3, cx + s / 2, cy - s / 2 + k * s / 3, '#5F718A', 1.4)
    return out


def photo(x, y, s, name):
    """A real image from the paper (assets/figs/<name>.png, taken out of the PDF with pdfimages, unprocessed)."""
    return f'<image href="assets/figs/{name}.png" x="{x:g}" y="{y:g}" width="{s:g}" height="{s:g}"/>'


def _crop_source_px(pdf, page, box, page_w, page_h):
    """The PDF's own bitmap under the crop as (pixels the crop spans across, its resolution in ppi, its placement on the page); None for a vector drawing, which stays sharp at any size. A higher dpi cannot add what the bitmap does not hold."""
    with tempfile.TemporaryDirectory() as td:
        svg = Path(td) / 'p.svg'
        r = subprocess.run(['pdftocairo', '-svg', '-f', str(page), '-l', str(page), str(pdf), str(svg)], capture_output=True)
        if r.returncode or not svg.exists():
            return None
        s = re.sub(r'base64,[^"]*', '', svg.read_text(encoding='utf-8', errors='ignore'))
    sizes = {m.group(1): (float(m.group(2)), float(m.group(3))) for m in re.finditer(r'<image\b[^>]*?\bid="([^"]+)"[^>]*?\bwidth="([\d.]+)"[^>]*?\bheight="([\d.]+)"', s)}
    cx0, cy0, cx1, cy1 = box[0] * page_w, box[1] * page_h, box[2] * page_w, box[3] * page_h
    best = None
    for m in re.finditer(r'<use\b[^>]*?href="#([^"]+)"[^>]*?\btransform="matrix\(([^)]*)\)"', s):
        if m.group(1) not in sizes:
            continue
        a, _, _, d, e, f = [float(v) for v in re.split(r'[ ,]+', m.group(2).strip())]
        iw, ih = sizes[m.group(1)]
        x0, x1 = sorted((e, e + a * iw))
        y0, y1 = sorted((f, f + d * ih))
        ow, oh = min(cx1, x1) - max(cx0, x0), min(cy1, y1) - max(cy0, y0)
        if a and ow > 0 and oh > 0 and ow * oh > 0.2 * (cx1 - cx0) * (cy1 - cy0):
            px = (cx1 - cx0) / abs(a)
            if best is None or px < best[0]:
                best = (px, 72 / abs(a), (iw, ih, a, d, e, f))
    return best


def _ink_cells(rows, bpp, level, size=8):
    return {(x // size, y // size) for y, row in enumerate(rows) for x in range(0, len(row) // bpp) if min(row[x * bpp:x * bpp + 3]) < level}


def _bitmap_rows(pdf, page, box, page_w, page_h, place, render):
    """The crop's rows straight from the PDF's bitmap, no resampling: poppler smears a bitmap's edges even at the bitmap's own resolution (2026-11-03, a 220 ppi drawing: median edge 3 px rendered, 1 px in the bitmap). None when that would not show the page faithfully: the crop spills off the bitmap, the bitmap is mirrored or in a format read_png does not take, or the page draws something over it or masks it, which only the rendered page shows."""
    from style_gap import read_png
    iw, ih, a, d, e, f = place
    if a <= 0 or d <= 0:
        return None
    x0, y0, x1, y1 = (box[0] * page_w - e) / a, (box[1] * page_h - f) / d, (box[2] * page_w - e) / a, (box[3] * page_h - f) / d
    if x0 < -3 or y0 < -3 or x1 > iw + 3 or y1 > ih + 3:
        return None
    x0, y0, x1, y1 = max(0, round(x0)), max(0, round(y0)), min(int(iw), round(x1)), min(int(ih), round(y1))
    with tempfile.TemporaryDirectory() as td:
        listing = subprocess.run(['pdfimages', '-list', '-f', str(page), '-l', str(page), str(pdf)], capture_output=True, text=True).stdout
        found = [int(c[1]) for c in (line.split() for line in listing.splitlines()[2:]) if len(c) > 4 and c[2] == 'image' and (int(c[3]), int(c[4])) == (int(iw), int(ih))]
        if len(found) != 1:
            return None
        subprocess.run(['pdfimages', '-png', '-f', str(page), '-l', str(page), str(pdf), f'{td}/x'], check=True)
        try:
            _, _, bpp, rows = read_png(f'{td}/x-{found[0]:03d}.png')
        except ValueError:
            return None
    rows = [bytes(row[x0 * bpp:x1 * bpp]) for row in rows[y0:y1]]
    _, _, rbpp, seen = render()
    near = lambda c, cells: any((c[0] + i, c[1] + j) in cells for i in (-1, 0, 1) for j in (-1, 0, 1))
    dark, faint = _ink_cells(rows, bpp, 128), _ink_cells(rows, bpp, 235)
    seen_dark, seen_faint = _ink_cells(seen, rbpp, 128), _ink_cells(seen, rbpp, 235)
    if sum(not near(c, faint) for c in seen_dark) + sum(not near(c, seen_faint) for c in dark) > 0.02 * max(1, len(dark)):
        return None
    return x1 - x0, y1 - y0, bpp, rows


def paper_crop(name, pdf, page, box, x, y, w=None, h=None, dpi=None, pad=8):
    """A line drawing of the objects the paper studies, cut out of the rendered PDF page: vector drawings come out too (pdfimages finds only bitmaps), and no white box sits on the stage, because its white is
    multiplied by the stage colour (a CSS blend mode does not survive the PDF export). At most four slides of a deck, each with a drawing of its own beside the crop. Never a distribution, path, curve, chart, table,
    mechanism or model diagram: those are drawn with this kit even when the paper has them. box = (left, top, right, bottom) as fractions of the page, read off paper/pages/*.png; leave out the caption, the a./b.
    letters and neighbouring figures, then open the PNG to check; white margins are trimmed down to pad pixels. Width at least 480 px, 300 px on the cover; never the same region twice. A figure stored in the PDF as a bitmap holds only so many pixels: its pixels are taken from the PDF as they are, and w=None places them at exactly that size, which is the sharpest it can be. Shown wider than its pixels it is blurred whatever the dpi, so this prints a warning and style_gap.py flags it; use more of the figure at its own size, pick a sharper figure (pdfimages -list shows each page's x-ppi) or draw the thing with ggraph(). A vector drawing needs w, and is rendered at twice that size. h follows the crop's shape when omitted. x, y, w, h are scene coordinates."""
    info = subprocess.run(['pdfinfo', '-f', str(page), '-l', str(page), str(pdf)], capture_output=True, text=True, check=True).stdout
    m = re.search(rf'Page\s+{page} size:\s+([\d.]+) x ([\d.]+)', info)
    source = _crop_source_px(pdf, page, box, float(m.group(1)), float(m.group(2)))
    if source is not None:
        dpi = min(1200.0, source[1])  # twice the shown size would interpolate here, and the browser would scale it back: soft
    elif dpi is None:
        if w is None:
            raise ValueError(f'paper_crop {name}: page {page} is a vector drawing here, so give w')
        dpi = max(300, min(1200, math.ceil(72 * 2 * w / ((box[2] - box[0]) * float(m.group(1))))))

    def render():
        from style_gap import read_png
        pw, ph = float(m.group(1)) * dpi / 72, float(m.group(2)) * dpi / 72
        area = [int(box[0] * pw), int(box[1] * ph), int((box[2] - box[0]) * pw), int((box[3] - box[1]) * ph)]
        with tempfile.TemporaryDirectory() as td:
            subprocess.run(['pdftoppm', '-f', str(page), '-l', str(page), '-r', str(dpi), '-x', str(area[0]), '-y', str(area[1]), '-W', str(area[2]), '-H', str(area[3]), '-png', '-singlefile', str(pdf), f'{td}/c'], check=True)
            return read_png(f'{td}/c.png')

    def make(path):
        iw, ih, bpp, rows = (_bitmap_rows(pdf, page, box, float(m.group(1)), float(m.group(2)), source[2], render) if source is not None else None) or render()
        ink = [(px, py) for py in range(0, ih) for px in range(0, iw) if min(rows[py][px * bpp:px * bpp + 3]) < 245]
        x0, x1 = max(0, min(p[0] for p in ink) - pad), min(iw, max(p[0] for p in ink) + pad + 1)
        y0, y1 = max(0, min(p[1] for p in ink) - pad), min(ih, max(p[1] for p in ink) + pad + 1)
        st = [int(STAGE[k:k + 2], 16) for k in (1, 3, 5)]
        out = []
        for py in range(y0, y1):
            row, line_ = bytearray(), rows[py]
            for px in range(x0, x1):
                o = px * bpp
                r, g, b = (255, 255, 255) if min(line_[o:o + 3]) >= 250 else line_[o:o + 3]  # a page ground of 254 would show as a faint box
                row += bytes((r * st[0] // 255, g * st[1] // 255, b * st[2] // 255, 255))
            out.append(bytes(row))
        write_png(path, x1 - x0, y1 - y0, out)
    href = _once(f'crop-{name}', ('crop', str(pdf), page, tuple(box), dpi) + (('bitmap pixels',) if source is not None else ()) + ((pad,) if pad != 8 else ()), make)
    iw, ih = struct.unpack('>II', (_S.deck / href).read_bytes()[16:24])
    w = iw if w is None else w
    h = w * ih / iw if h is None else h
    src = f'{page}:{box[0]:g},{box[1]:g},{box[2]:g},{box[3]:g}'
    native = ''
    if source is not None:
        kept = iw / ((box[2] - box[0]) * float(m.group(1)) * dpi / 72)  # the part left after the white margins are trimmed
        native = f' data-native="{source[0] * min(1.0, kept):.0f}"'
        if source[0] * min(1.0, kept) < 0.98 * w:  # a pixel or two lost to rounding is not visible
            print(f'paper_crop {name}: page {page} is a bitmap; this crop holds {source[0] * min(1.0, kept):.0f} source px and is shown at {w:g} px, so it will look blurred', file=sys.stderr)
    return f'<image href="{href}" data-crop="{src}"{native} x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}"/>'


def picture(x, y, s):
    """A stand-in when the paper has no image to show: a framed hill and sun."""
    w, h = s, s
    out = rect(x, y, w, h, 8, '#fff', '#5F718A', 2.2)
    out += f'<path d="M{x + 6:g} {y + h - 7:g} L{x + w * .36:g} {y + h * .42:g} L{x + w * .55:g} {y + h * .7:g} L{x + w * .7:g} {y + h * .52:g} L{x + w - 6:g} {y + h - 7:g} Z" fill="#EEF2F7" stroke="#5F718A" stroke-width="1.8" stroke-linejoin="round"/>'
    return out + circle(x + w * .76, y + h * .3, max(4, s / 12), '#E9B96A')


def card(x, y, w, h, rx=14):
    """A white card on the stage for one statement or one drawing; the same shadow as the formula cards. Never around a whole figure."""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}" fill="#fff" stroke="#DCE3E8" stroke-width="1" style="filter:drop-shadow(0 1px 1px rgba(31,41,51,.05)) drop-shadow(0 3px 8px rgba(31,41,51,.07))"/>'


def lock(cx, cy, s=1.0, color=SOFT):
    r = 7.5 * s
    return (f'<path d="M{cx - r:.1f} {cy:.1f} v{-6 * s:.1f} a{r:.1f} {r:.1f} 0 0 1 {2 * r:.1f} 0 v{6 * s:.1f}" fill="none" stroke="{color}" stroke-width="{3 * s:.1f}"/>'
            + f'<rect x="{cx - 11 * s:.1f}" y="{cy:.1f}" width="{22 * s:.1f}" height="{17 * s:.1f}" rx="{3 * s:.1f}" fill="{color}"/>')


def cross(cx, cy, r=11):
    return (circle(cx, cy, r + 7, STAGE) + f'<line class="x" x1="{cx - r}" y1="{cy - r}" x2="{cx + r}" y2="{cy + r}"/>'
            + f'<line class="x" x1="{cx - r}" y1="{cy + r}" x2="{cx + r}" y2="{cy - r}"/>')


def badge(cx, cy, n):
    return circle(cx, cy, 17, NAVY) + T(cx, cy + 8, str(n), 22, 700, '#fff', 'middle')


def check_mark(cx, cy, on=True):
    if on:
        return circle(cx, cy, 24, NAVY) + (f'<path d="M{cx - 11} {cy + 1} L{cx - 3} {cy + 9} L{cx + 12} {cy - 9}" fill="none" stroke="#fff" '
                                           'stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>')
    return circle(cx, cy, 24, 'none', GHOST, 2.4, dash='6 5')


def node(cx, cy, label, r=36, hidden=False, outcome=False, size=24, stroke=None):
    """A variable in a causal graph: a flat circle; hidden = dashed and unfilled, outcome = amber. Label lines split on newline."""
    fill = 'none' if hidden else '#F8E3BF' if outcome else '#EEF2F7'
    edge_col = stroke or (GRAY if hidden else AMBERD if outcome else '#5F718A')
    out = circle(cx, cy, r, fill, edge_col, 2.6, dash='7 6' if hidden else None)
    parts = label.split('\n')
    lh = size * 1.18
    for k, part in enumerate(parts):
        out += T(cx, cy - (len(parts) - 1) * lh / 2 + k * lh + size * 0.36, part, size, 700, SOFT if hidden else None, 'middle')
    return out


def ring_pts(n=6, r=1.0, phase=-math.pi / 2):
    """The n vertices of a regular n-gon in unit coordinates, first vertex at the top."""
    return [(r * math.cos(phase + 2 * math.pi * k / n), r * math.sin(phase + 2 * math.pi * k / n)) for k in range(n)]


RING_TAIL = (ring_pts(6) + [(1.9, 0.52), (2.75, -0.02), (-1.9, -0.52)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (2, 6), (6, 7), (5, 8)])


def ggraph(cx, cy, pts, edges, s=70, nr=None, sw=None, mark_nodes=(), mark_edges=(), ghost_edges=(), labels=None, size=22):
    """One graph as the accepted decks draw it: pale discs, thin lines, a red outline on what this cell changes, no flooded node. pts are unit coordinates multiplied by s; RING_TAIL is a neutral shape when the
    paper shows none. nr defaults to 0.3 s and sw to 3.4 from s = 60 up, 2.6 below; both are capped (a 44 px disc, a 3.4 px line). Hero figure s = 70, table icon s = 22. labels = one letter per node, only on a slide
    about which node is which. Do not write your own graph function and do not scale this up to fill a panel: put a table or a chart under it (gallery 16). If the paper draws the thing, crop it instead (paper_crop)."""
    nr = min(22, 0.3 * s if nr is None else nr)
    sw = min(3.4, (3.4 if s >= 60 else 2.6) if sw is None else sw)
    P = [(cx + x * s, cy + y * s) for x, y in pts]
    out = ''
    for k, (i, j) in enumerate(edges):
        if k in ghost_edges:
            out += line(P[i][0], P[i][1], P[j][0], P[j][1], GHOST, 2.4, '7 5')
        else:
            hit = k in mark_edges
            out += line(P[i][0], P[i][1], P[j][0], P[j][1], RED if hit else '#5F718A', 4.4 if hit else sw)
    for k, (x, y) in enumerate(P):
        hit = k in mark_nodes
        out += circle(x, y, nr, '#FBE7EA' if hit else '#EEF2F7', RED if hit else '#5F718A', 3.2 if hit else 2.4)
        if labels:
            out += T(x, y + size * 0.36, labels[k], size, 700, None, 'middle')
    return out


def pair_line(x1, y1, x2, y2, color=GRAY, sw=2.2, dash='8 6'):
    """One dashed correspondence line between two graphs, thin enough that five of them can cross."""
    return line(x1, y1, x2, y2, color, sw, dash)


def gap_arrow(x1, x2, y, label='', color=GRAY):
    """From one whole figure to the next: thin and straight in the empty gap between them, with what changes written above it. It never touches a node or a small box."""
    return arr(x1, y, x2, y, color, 3.2, size=16) + (T((x1 + x2) / 2, y - 18, label, 24, 650, SOFT, 'middle') if label else '')


def edge(x1, y1, x2, y2, r1=36, r2=36, color=GRAY, dash=None, sw=2.6):
    """An arrow between two nodes, trimmed to their rims."""
    d = math.hypot(x2 - x1, y2 - y1) or 1
    ux, uy = (x2 - x1) / d, (y2 - y1) / d
    return arr(x1 + ux * r1, y1 + uy * r1, x2 - ux * (r2 + 4), y2 - uy * (r2 + 4), color, sw, dash)


def plot_axes(x, y, w, h, xlab='', ylab=''):
    """L-shaped axes of a small schematic plot, with the axis letters beside the ends."""
    out = line(x, y, x, y + h, SOFT, 2) + line(x, y + h, x + w, y + h, SOFT, 2)
    return out + (T(x + w + 10, y + h + 8, xlab, 24, 600, SOFT) if xlab else '') + (T(x - 12, y + 16, ylab, 24, 600, SOFT, 'end') if ylab else '')


def dots(pts, x, y, w, h, fill=BLUE, r=5):
    """Scatter points of the unit square mapped into the frame (x, y, w, h)."""
    return ''.join(circle(x + px * w, y + h - py * h, r, fill) for px, py in pts)


def fit_line(pts, x, y, w, h, color=RED, sw=3, dash=None):
    """Least-squares line of unit-square points, across their x range inside the frame."""
    n = len(pts)
    mx, my = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n
    den = sum((p[0] - mx) ** 2 for p in pts) or 1
    b = sum((p[0] - mx) * (p[1] - my) for p in pts) / den
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    return line(x + x0 * w, y + h - (my + b * (x0 - mx)) * h, x + x1 * w, y + h - (my + b * (x1 - mx)) * h, color, sw, dash)


def swarm(xs, y, r, color):
    """Dots on a number line (xs in scene px), stacked just enough that equal values stay visible."""
    placed, out = [], ''
    for v in sorted(xs):
        yy = y
        for k in (0, -1, 1, -2, 2, -3, 3):
            yy = y + k * (r + 3)
            if all(math.hypot(v - px, yy - py) >= 2 * r + 1 for px, py in placed):
                break
        placed.append((v, yy))
        out += circle(v, yy, r, color, '#fff', 1.2)
    return out


def box_stat(x, stat, y_of, color=BLUE, w=46):
    """One box of a box plot: whiskers, quartile box and a white median line. stat = (low, q1, median, q3, high); y_of maps a value to scene y."""
    lo, q1, med, q3, hi = stat
    return (line(x, y_of(lo), x, y_of(hi), color, 2.4) + rect(x - w / 2, y_of(q3), w, y_of(q1) - y_of(q3), 2, color, 'none', 0)
            + line(x - w / 2, y_of(med), x + w / 2, y_of(med), '#fff', 3))


# ---------- distributions ----------
def dens(name, dist, x, y, w, h, xr=XR2, yr=YR2, tint=STEEL, n=36, seed=1, r=None, alpha=0.72):
    """A 2-D distribution: raster fading along the density itself, plus real samples. Over 250 px wide: 70-80 dots at r 2.3; smaller: 40-60 at r 1.6-1.9; under 100 px: raster alone."""
    return cloud(dist, Frame(x, y, w, h, xr, yr), _S.figs, name, tint=tint, n=n, seed=seed, r=r or (2.3 if w > 250 else 1.8), dot=DOTS.get(tint), alpha=alpha)


def vprof(pdf, lo, hi, axis_x, ybot, ytop, bulge, fill, stroke, op=0.75, sw=2, dash=None):
    """A 1-D density on a vertical axis: value lo at ybot, hi at ytop, bulging sideways by bulge px (negative = to the left)."""
    d = profile_path(profile(pdf, lo, hi, 160), (ybot, ytop), axis_x, bulge, vertical=True)
    ds = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<path d="{d}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw:g}"{ds}/>'


def hprof(pdf, lo, hi, x0, x1, axis_y, bulge, fill, stroke, op=0.78, sw=2.4, dash=None):
    """A 1-D density on a horizontal axis: value lo at x0, hi at x1, rising bulge px above axis_y."""
    d = profile_path(profile(pdf, lo, hi, 160), (x0, x1), axis_y, bulge, vertical=False)
    ds = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<path d="{d}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw:g}"{ds}/>'


class Field:
    """Marginal density p_t(x) of x_t = (1-t) x0 + t x1 + sig*sqrt(t(1-t)) eps, with x0 ~ N(mu0, s0²) and x1 a Gaussian mixture [(weight, mean, sd), …]."""

    def __init__(self, s0=0.62, comps=BIMODAL, sig=1.0, mu0=0.0):
        self.s0, self.comps, self.sig, self.mu0 = s0, comps, sig, mu0

    def pdf(self, t, x):
        p = 0.0
        for w, mu, sd in self.comps:
            m = (1 - t) * self.mu0 + t * mu
            v = max((1 - t) ** 2 * self.s0 ** 2 + t * t * sd * sd + self.sig ** 2 * t * (1 - t), 1e-6)
            p += w * math.exp(-0.5 * (x - m) ** 2 / v) / math.sqrt(v)
        return p

    def p0(self):
        return gauss1(self.mu0, self.s0)

    def p1(self):
        return mixture1(self.comps)


def _field_png(F, path, fr, ca=AMBER, cb=STEEL, alpha=0.8, gamma=0.5, scale=1.2, fade=0.0):
    W, H = int(fr.w * scale), int(fr.h * scale)
    ca_, cb_ = [tuple(int(c.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)) for c in (ca, cb)]
    cols = []
    for i in range(W):
        t = (i + 0.5) / W
        col = [F.pdf(t, fr.yr[1] - (j + 0.5) / H * (fr.yr[1] - fr.yr[0])) for j in range(H)]
        mx = max(col) or 1.0
        cols.append([c / mx for c in col])
    rows = []
    for j in range(H):
        row = bytearray()
        for i in range(W):
            t = (i + 0.5) / W
            q = cols[i][j]
            a = q ** gamma * min(1.0, q / 0.05)
            if fade:
                a *= min(1.0, t / fade, (1 - t) / fade)
            row += bytes((int(ca_[0] + (cb_[0] - ca_[0]) * t), int(ca_[1] + (cb_[1] - ca_[1]) * t), int(ca_[2] + (cb_[2] - ca_[2]) * t), int(255 * alpha * a)))
        rows.append(bytes(row))
    write_png(path, W, H, rows)


def field(name, F, x, y, w, h, yr=(-2.7, 2.7), **kw):
    """The (t, x) plane as a density raster whose colour moves from the prior's amber to the target's steel. Returns (frame, image svg)."""
    fr = Frame(x, y, w, h, (0.0, 1.0), yr)
    href = _once(name, ('field', F.s0, tuple(F.comps), F.sig, F.mu0, w, h, yr, sorted(kw.items())), lambda p: _field_png(F, p, fr, **kw))
    return fr, fr.image(href)


def strands(fr, F, n, seed, stroke=NAVY, sw=1.7, op=0.6, steps=64):
    """n sample paths of F between real end samples, as smooth curves. Returns (svg, [(x0, x1), …])."""
    rng = random.Random(seed)
    out, ends = '', []
    for k in range(n):
        x0 = rng.gauss(F.mu0, F.s0)
        u, acc, pick = rng.random(), 0.0, F.comps[-1]
        for c in F.comps:
            acc += c[0]
            if u <= acc:
                pick = c
                break
        x1 = rng.gauss(pick[1], pick[2])
        out += strand([fr.px(t, v) for t, v in bridge(x0, x1, F.sig, steps, seed * 100 + k)], stroke, sw, op)
        ends.append((x0, x1))
    return out, ends


def hero_bridge(name, F, x0, x1, y0, y1, yr=(-2.7, 2.7), bulge=170, n=9, seed=7, axis=True, dots=True):
    """The big transport picture between two distributions, spanning scene x0..x1 and y0..y1, with a filled profile bulging outward at each end.
    Leave bulge px free on both sides. Returns (frame, svg); put the labels on with tex()."""
    fr, img = field(name, F, x0, y0, x1 - x0, y1 - y0, yr)
    paths, ends = strands(fr, F, n, seed)
    s = img + paths
    s += vprof(F.p0(), yr[0], yr[1], x0, y1, y0, -bulge, AMBER, AMBERD) + vprof(F.p1(), yr[0], yr[1], x1, y1, y0, bulge, STEEL, STEELD)
    if dots:
        for a, b in ends:
            s += circle(*fr.px(0, a), 5, AMBERD, '#fff', 1.5) + circle(*fr.px(1, b), 5, STEELD, '#fff', 1.5)
    if axis:
        s += line(x0, y1 + 12, x1, y1 + 12, GRAY, 2)
        for t in (0, 0.5, 1):
            s += line(x0 + t * (x1 - x0), y1 + 12, x0 + t * (x1 - x0), y1 + 21, GRAY, 2)
    return fr, s


# ---------- chains and charts ----------
def chain(y, parts, x0=0, x1=798, kind='ar', name='chain'):
    """A row of actors joined by arrows, spread over x0..x1 so the row fills its panel. Each part is one of
    ('photo', image, size) ('picture', size) ('enc', w, h, label) ('dec', w, h, label) ('model', w, h, label) ('grid', size) ('prior', size) ('latent', size).
    Returns (svg, centres); use centres to hang labels, locks and gradient arrows on the actors."""
    widths = []
    for p in parts:
        widths.append(p[1] if p[0] in ('enc', 'dec', 'model', 'grid', 'prior', 'latent', 'picture') else p[2])
    gap = (x1 - x0 - sum(widths)) / (len(parts) - 1)
    if gap < 34:
        raise ValueError(f'chain does not fit: {gap:.0f} px between actors; shrink an actor or widen the row')
    out, centres, x = '', [], x0
    for i, (p, w) in enumerate(zip(parts, widths)):
        cx = x + w / 2
        centres.append(cx)
        k = p[0]
        if k == 'photo':
            out += photo(x, y - w / 2, w, p[1])
        elif k == 'picture':
            out += picture(x, y - w / 2, w)
        elif k == 'enc':
            out += enc(cx, y, w, p[2], lab=p[3] if len(p) > 3 else 'encoder')
        elif k == 'dec':
            out += dec(cx, y, w, p[2], lab=p[3] if len(p) > 3 else 'decoder')
        elif k == 'model':
            out += model_box(cx, y, w, p[2], p[3] if len(p) > 3 else 'model')
        elif k == 'grid':
            out += grid(cx, y, w)
        elif k == 'prior':
            out += dens(f'{name}-{i}', gaussian((0, 0), (0.85, 0.85)), x, y - w / 2, w, w, tint=AMBER, n=0 if w < 100 else 26, seed=i + 3)
        elif k == 'latent':
            d = gmm([(0.34, (-0.95, 0.8), (0.34, 0.3)), (0.36, (1.0, 0.45), (0.36, 0.34)), (0.3, (0.0, -1.1), (0.36, 0.3))])
            out += dens(f'{name}-{i}', d, x, y - w / 2, w, w, tint=STEEL, n=0 if w < 100 else 26, seed=i + 5)
        else:
            raise ValueError(k)
        if i < len(parts) - 1:
            out += arrow(x + w + 4, y, x + w + gap - 6, y, kind)
        x += w + gap
    return out, centres


def legend(x, y, items, size=23):
    """Colour squares with names on one line: items = [(name, colour), …]."""
    out = ''
    for lab, col in items:
        out += rect(x, y - 18, 22, 22, 4, col, 'none', 0) + T(x + 30, y, lab, size, 600)
        x += 30 + len(lab) * size * 0.78 + 28
    return out


def bars(x0, x1, base, top, groups, vmax, colors=(BLUE, BAR_OTHER), inks=(BLUE, INK), fmt='{:g}', val_size=30, name_size=26, hl=(), hl_color=BLUE):
    """Bars from numbers, wide and with bold values above them: groups = [(name, [v1, v2, …]), …], one colour per series, zero at base, vmax at top.
    hl = {(group, series), …} paints a bar in hl_color (a single series with one bar picked out). Names under the axis take KaTeX. Returns (svg, html)."""
    slot = (x1 - x0) / len(groups)
    k = len(groups[0][1])
    bw = min(96, (slot * 0.8 - (k - 1) * 8) / k)
    s, h = '', ''
    for i, (nm, vals) in enumerate(groups):
        cx = x0 + slot * (i + 0.5)
        left = cx - (k * bw + (k - 1) * 8) / 2
        for j, v in enumerate(vals):
            on = (i, j) in hl
            yt = base - (base - top) * v / vmax
            s += rect(left + j * (bw + 8), yt, bw, base - yt, 5, hl_color if on else colors[j % len(colors)], 'none', 0)
            s += T(left + j * (bw + 8) + bw / 2, yt - 12, fmt.format(v), val_size, 700, hl_color if on else inks[j % len(inks)], 'middle')
        h += tex(cx, base + 42, nm, name_size, 650, None, 'middle')
    return s + line(x0, base, x1, base, GRAY, 2), h


def derive(rows, w=972, y0=52, rh=74, size=28, note_size=24):
    """A derivation: rows = [(tex, phrase), …], one relation on each line. The formulas are the content, so a step is never a box holding only its name. Returns (svg, html)."""
    s, h = '', ''
    for k, (formula, phrase) in enumerate(rows):
        y = y0 + k * rh
        s += line(0, y, w, y, '#D9DEE3', 1.5) + T(8, y + rh * 0.64, str(k + 1), 26, 700, NAVY) + T(w, y + rh * 0.64, phrase, note_size, 600, INK, 'end')
        h += tex(44, y + rh * 0.66, formula, size, 500)
    return s + line(0, y0 + len(rows) * rh, w, y0 + len(rows) * rh, '#D9DEE3', 1.5), h


# ---------- slides ----------
def panel(x, y, w, h, svg='', html='', cls='panel'):
    iw, ih = w - 40, h - 40
    return (f'<div class="{cls}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">'
            f'<svg class="sc" width="{iw}" height="{ih}" viewBox="0 0 {iw} {ih}">{svg}</svg>{html}</div>')


def notes(*paras):
    return '<aside class="notes">' + ''.join(f'<p>{p}</p>' for p in paras) + '</aside>'


def tracker(section):
    """The section tracker of the kicker row: every section of the deck in muted text, the current one in navy."""
    return '<div class="tracker">' + ''.join(f'<span class="on">{s}</span>' if s == section else f'<span>{s}</span>' for s in _S.sections) + '</div>'


def step(f, svg):
    """Reveal a part of a scene at build f (1, 2, …): wrap its SVG. The last build shows everything, so PNGs and the PDF do not change.
    Use it on a dense mechanism (two or three steps in the order the talk tells them), not on every slide."""
    return f'<g data-f="{f}" class="fade">{svg}</g>'


def at(f, html):
    """The same for HTML blocks (tex(), fx(), tile(), table()): every block in the string appears at build f."""
    return re.sub(r'<(div|table) class="(fx|tile|bt)', lambda m: f'<{m.group(1)} data-f="{f}" class="fade {m.group(2)}', html)


def tile(col, row, title, body, tw=474, th=292, x0=0, y0=52, gap=24):
    """A result tile for the closing slide (HTML; put it in panel(..., html=)): a white card with a one-line title and one small drawing
    in tile coordinates (0..tw, 0..th; the title takes the top 60 px): one figure, one number, one phrase. The sentences go to the notes.
    Four tiles in two columns fill the LW panel under its lane header."""
    x, y = x0 + 20 + col * (tw + gap), y0 + 20 + row * (th + gap)
    return (f'<div class="tile" style="left:{x:g}px;top:{y:g}px;width:{tw:g}px;height:{th:g}px"><h3>{title}</h3>'
            f'<svg width="{tw:g}" height="{th:g}" viewBox="0 0 {tw:g} {th:g}">{body}</svg></div>')


def table(cols, rows, groups=None, x=0, y=52, w=1660, row_h=None):
    """A three-rule table for a backup slide (HTML; put it in panel(..., html=)). cols are the column labels, the first names the rows.
    rows = [[cell, …]]: a cell is text, (text, small) with a second line in small type, or (text, small, 'em') for the value the slide
    is about (small may be ''). groups = [(label, n_columns), …] is an optional first header row over the columns after the first.
    Numbers are right-aligned in tabular numerals; row_h (px) sets the body row height so the table fills its panel."""
    opens, j = set(), 1
    for gi, (_, n) in enumerate(groups or ()):
        if gi:
            opens.add(j)
        j += n
    gap = lambda j: ' gap' if j in opens else ''
    if groups:
        j, top = 1, f'<th class="l" rowspan="2">{cols[0]}</th>'
        for label, n in groups:
            top += f'<th class="grp{gap(j)}" colspan="{n}"><span>{label}</span></th>'
            j += n
        head = f'<tr>{top}</tr><tr>' + ''.join(f'<th class="{gap(j).strip()}">{c}</th>' for j, c in enumerate(cols[1:], 1)) + '</tr>'
    else:
        head = '<tr>' + ''.join(f'<th class="{"l" if j == 0 else ""}">{c}</th>' for j, c in enumerate(cols)) + '</tr>'
    body = ''
    for r in rows:
        tds = ''
        for j, c in enumerate(r):
            c = tuple(c) if isinstance(c, (tuple, list)) else (c,)
            small = f'<small>{c[1]}</small>' if len(c) > 1 and c[1] else ''
            cls = ('l name' if j == 0 else '') + gap(j) + (' em' if len(c) > 2 and c[2] == 'em' else '')
            tds += f'<td class="{cls.strip()}">{c[0]}{small}</td>'
        body += f'<tr>{tds}</tr>'
    var = f';--row:{row_h:g}px' if row_h else ''
    return f'<table class="bt" style="left:{x + 20:g}px;top:{y + 20:g}px;width:{w:g}px{var}"><thead>{head}</thead><tbody>{body}</tbody></table>'


def slide(section, kicker, h2, panels, closing, cite, note, backup=False):
    """One content slide. h2 is the point of the slide, closing the one line under the panels. backup=True makes it a backup slide:
    it sits after the closing slide, is numbered B1, B2, … and is left out of the progress count."""
    plain = h2.replace('$', '').replace('\\', '')
    trk = f'\n  {tracker(section)}' if _S.sections and section in _S.sections else ''
    return (f'<section class="slide" data-title="{plain}" data-section="{section}"{" data-backup" if backup else ""}>\n'
            f'  <div class="kicker blue">{kicker}</div>{trk}\n  <h2>{h2}</h2>\n  ' + '\n  '.join(panels) + '\n'
            f'  <div class="takeaway">{closing}</div>\n  <div class="cite">{cite}</div>\n  {note}\n</section>')


def cover(title, english='', subtitle='', who='', aff='', venue='', hero='', hero_html='', note='', section='표지'):
    """The title slide. The title sits on the stage, never in a white box, with no kicker, closing line or h2.
    title is HTML: <em> marks the blue words, <br> breaks the line. hero is the optional SVG of one figure on the right-hand panel; with a hero, break the title into three lines."""
    plain = title.replace('<br>', ' ').replace('<em>', '').replace('</em>', '')
    tall = title.count('<br>') >= 2
    h1 = f'{title}<small>{english}</small>' if english else title
    st = ['top:176px;width:880px;font-size:78px', 'top:540px', 'top:666px', 'top:718px', 'top:798px'] if tall else [f'width:{880 if hero else 1500}px', '', '', '', '']
    a = lambda s: f' style="{s}"' if s else ''
    body = f'<h1{a(st[0])}>{h1}</h1>'
    for cls, val, sty in (('subtitle', subtitle, st[1]), ('who', who, st[2]), ('aff', aff, st[3]), ('venue', venue, st[4])):
        if val:
            body += f'\n  <div class="{cls}"{a(sty)}>{val}</div>'
    if hero:
        body += '\n  ' + panel(1030, 176, 780, 722, hero, hero_html, 'panel cover')
    return f'<section class="slide title-slide" data-title="{plain}" data-section="{section}">\n  {body}\n  {note}\n</section>'
