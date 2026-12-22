"""Compare the apparent count of isolated repeated features in rendered crops.

Example (from the skill folder)
    uv run --with pillow --with numpy --with scipy python scripts/repeat_visibility.py \
        front.png side.png --expected 4 --width 180 --dark-below 135 --axis y

Inputs show the same selection in user preference order. Width is the width of
the crop in the reduced proof, in pixels. Use --axis y for rows or x for columns
only if all copies should cross the central part of the crop. A matching count
still needs identity and visual checks. Returns 1 if no candidate matches.
"""

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageColor
from scipy.ndimage import label


def inspect(
    path,
    *,
    width,
    expected,
    dark_below=None,
    color=None,
    tolerance=35,
    background="white",
    min_area=3,
    axis=None,
):
    """Count isolated ink regions in one crop after compositing and reduction."""
    if min(width, expected, min_area) < 1 or (dark_below is None) == (color is None):
        raise ValueError("Set positive sizes and count, and exactly one ink selection")
    if axis not in (None, "x", "y") or not 0 <= tolerance <= 255:
        raise ValueError("Use axis x or y and a tolerance from 0 to 255")
    if dark_below is not None and not 1 <= dark_below <= 255:
        raise ValueError("Use a brightness threshold from 1 to 255")
    with Image.open(path) as raw:
        if width > raw.width:
            raise ValueError(f"{path} is narrower than the intended proof crop")
        img = Image.new("RGB", raw.size, ImageColor.getcolor(background, "RGB"))
        rgba = raw.convert("RGBA")
        img.paste(rgba, mask=rgba.getchannel("A"))
        img = img.resize(
            (width, max(1, round(width * img.height / img.width))), Image.Resampling.LANCZOS
        )
    if color is None:
        mask = np.asarray(img.convert("L")) < dark_below
    else:
        rgb = ImageColor.getcolor(color, "RGB")
        mask = np.max(np.abs(np.asarray(img, dtype=np.int16) - rgb), axis=2) <= tolerance
    components, _ = label(mask, structure=np.ones((3, 3), dtype=int))
    areas = np.bincount(components.ravel())
    keep = areas >= min_area
    keep[0] = False
    count = int(keep.sum())
    ink = keep[components]
    scans = []
    if axis:
        if axis == "x":
            ink = ink.T
        for pos in (0.4, 0.5, 0.6):
            col = ink[:, int(pos * ink.shape[1])]
            scans.append(int(np.count_nonzero(np.diff(col.astype(int), prepend=0) == 1)))
    return {
        "file": str(path),
        "size": img.size,
        "patches": count,
        "largest_areas": sorted(areas[1:].tolist(), reverse=True)[:20],
        "scans": scans,
        "matches": count == expected and all(n == expected for n in scans),
    }


def compare(paths, **options):
    views = [inspect(p, **options) for p in paths]
    candidate = next((v["file"] for v in views if v["matches"]), None)
    return {"settings": options, "views": views, "candidate": candidate}


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("paths", type=Path, nargs="+")
    parser.add_argument("--expected", type=int, required=True, help="Visible copies in this selection")
    parser.add_argument(
        "--width", type=int, required=True, help="Width of the crop in the proof in pixels"
    )
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--dark-below", type=int, help="Luminance less than this 8-bit value")
    source.add_argument("--color", help="Foreground colour, e.g. '#354b7b'")
    parser.add_argument("--tolerance", type=int, default=35, help="Max deviation per RGB channel")
    parser.add_argument(
        "--background", default="white", help="Composite transparent pixels on this colour"
    )
    parser.add_argument("--min-area", type=int, default=3, help="Minimum pixels at proof size per patch")
    parser.add_argument("--axis", choices=["x", "y"])
    args = vars(parser.parse_args())
    paths = args.pop("paths")
    try:
        result = compare(paths, **args)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    return 0 if result["candidate"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
