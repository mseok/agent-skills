#!/usr/bin/env python3
"""check_window.py DECK.html [--max 60] : is the whole 16:9 stage visible in windows of other shapes?
Works on any HTML deck that moves on with the right arrow key, whatever engine drew it. Every slide is photographed in a 1920x1080 window
and in a laptop, a 4:3 and a wide window; the stage must be the same picture, only smaller, centred, with nothing beside it.
Needs playwright, pillow, numpy and Google Chrome (or CHROME=...): uv run --no-project --with playwright,pillow,numpy python check_window.py ...
Exit 1 when a slide is cut, shifted or squeezed, or shows something outside the stage."""
import argparse, asyncio, io, os, pathlib, sys
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright

REFERENCE = (1920, 1080)
WINDOWS = ((1440, 900), (1024, 768), (1720, 720))
CUT = .03      # share of the stage that may differ from the reference: scaled type differs by less, a cut stage by far more
OUTSIDE = .005      # share of the ground beside the stage; not asked of the first state, where an engine may show its keys until one is pressed


async def settled(page):
    """the picture once nothing moves any more (at most 5 s)"""
    old = await page.screenshot()
    for _ in range(25):
        await page.wait_for_timeout(200)
        new = await page.screenshot()
        if new == old:
            break
        old = new
    return Image.open(io.BytesIO(old)).convert('RGB')


def split(img):
    """the centred 16:9 part, small, and how much of the rest is not plain ground"""
    W, H = img.size; w = min(W, H * 16 / 9); h = w * 9 / 16; x, y = (W - w) / 2, (H - h) / 2
    stage = np.asarray(img.resize((480, 270), Image.BOX, (x, y, x + w, y + h))).astype(int)
    a = np.asarray(img).astype(int); rest = np.ones((H, W), bool); rest[max(0, int(y) - 2):int(y + h) + 3, max(0, int(x) - 2):int(x + w) + 3] = False
    out = a[rest]
    return stage, 0. if not len(out) else float((np.abs(out - np.median(out, 0)).max(1) > 12).mean())


async def walk(browser, url, size, most):
    page = await browser.new_page(viewport={'width': size[0], 'height': size[1]}); await page.goto(url); await page.wait_for_timeout(700)
    shots = [split(await settled(page))]; same = 0
    while len(shots) < most and same < 2:
        await page.keyboard.press('ArrowRight'); new = split(await settled(page))
        same = same + 1 if np.array_equal(new[0], shots[-1][0]) else 0; shots.append(new)
    await page.close()
    return shots[:len(shots) - same]


async def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('deck', type=pathlib.Path); ap.add_argument('--max', type=int, default=60, help='most key presses')
    a = ap.parse_args(); url = a.deck.resolve().as_uri()
    async with async_playwright() as p:
        browser = await (p.chromium.launch(executable_path=os.environ['CHROME']) if os.environ.get('CHROME') else p.chromium.launch(channel='chrome'))
        ref, *others = await asyncio.gather(*(walk(browser, url, s, a.max) for s in (REFERENCE, *WINDOWS))); await browser.close()
    bad = 0
    for size, shots in zip(WINDOWS, others):
        found = [] if len(shots) == len(ref) else [f'{len(shots)} states here, {len(ref)} at 1920x1080']; worst = 0
        for k, ((stage, out), (want, _)) in enumerate(zip(shots, ref), 1):
            off = float((np.abs(stage - want).max(2) > 48).mean()); worst = max(worst, off)
            if off > CUT: found.append(f'state {k}: {off:.0%} of the stage differs from 1920x1080 (cut, shifted or squeezed)')
            if k > 1 and out > OUTSIDE: found.append(f'state {k}: something shows outside the stage')
        bad += len(found); print(f'{size[0]}x{size[1]}: {len(shots)} states, largest difference {worst:.1%}'); [print('  ERROR', x) for x in found]
    print('errors', bad); return bad > 0


if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
