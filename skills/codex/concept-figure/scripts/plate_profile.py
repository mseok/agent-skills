"""Compare raster proofs at matched width. Requires Pillow, numpy. No aesthetic scoring."""
import argparse
import csv
from pathlib import Path
import sys
import numpy as np
from PIL import Image


def profile(image, width=1044):
    """Composite first, then normalize. Ignore filenames and metadata."""
    if width < 100:
        raise ValueError("use a width of at least 100 pixels")
    rgba = image.convert("RGBA")
    rgb = Image.new("RGB", image.size, "white")
    rgb.paste(rgba, mask=rgba.getchannel("A"))
    size = (width, max(1, round(rgb.height * width / rgb.width)))
    a = np.asarray(rgb.resize(size, Image.Resampling.LANCZOS))
    y = a.mean(2)
    chroma = a.max(2) - a.min(2)
    dark = y < 160
    # Equal-area cells. Low contrast cells may contain a solid field or white paper.
    step = max(2, round(width / 32))
    rows, cols = max(1, size[1] // step), width // step
    grid = y[:rows * step, :cols * step].reshape(rows, -1, cols, step)
    quiet = np.ptp(grid, axis=(1, 3)) < 24
    colorful_ink = ((chroma >= 20) & dark).sum()
    def pct(mask):
        return round(100 * float(mask.mean()), 2)
    return dict(width=width, height=size[1], white=pct(y > 250),
                light=pct((y <= 250) & (y > 222)), color=pct(chroma >= 48),
                dark=pct(dark), quiet=pct(quiet),
                colored_dark=round(100 * int(colorful_ink) / max(1, int(dark.sum())), 2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("proof", type=Path, nargs="+")
    parser.add_argument("--width", type=int, default=1044)
    args = parser.parse_args()
    for i, path in enumerate(args.proof):
        with Image.open(path) as im:
            row = dict(file=path, **profile(im, args.width))
        if not i:
            writer = csv.DictWriter(sys.stdout, fieldnames=list(row))
            writer.writeheader()
        writer.writerow(row)


if __name__ == "__main__":
    main()
