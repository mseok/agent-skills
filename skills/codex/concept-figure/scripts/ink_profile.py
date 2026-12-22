"""Describe final artwork, including embedded SVG and raster. Requires Pillow.
For the optional report corpus also install Poppler. No downloads or file edits.
"""
import argparse
import csv
import hashlib
import io
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

from PIL import Image, ImageChops

PAGES = [3, 4, 6, 8, 10, 11, 12, 14, 15, 17, 18, 19]
REFERENCE = "ad7b55944eccfd0de47677cbe176916e5111f77004244eac7989ed9d0b3cee56"


def profile(image, mm):
    rgba = image.convert("RGBA")
    rgb = Image.new("RGB", image.size, "white")
    rgb.paste(rgba, mask=rgba.getchannel("A"))
    height = mm * rgb.height / rgb.width
    scale = 144 / 25.4
    rgb = rgb.resize((round(mm * scale), round(height * scale)), Image.Resampling.LANCZOS)
    gray = rgb.convert("L")
    r, g, b = rgb.split()
    chroma = ImageChops.subtract(ImageChops.lighter(ImageChops.lighter(r, g), b),
                                 ImageChops.darker(ImageChops.darker(r, g), b))
    n = rgb.width * rgb.height
    dark = sum(gray.histogram()[:160]) / n
    color = sum(chroma.histogram()[48:]) / n
    edges = 0
    for dx, dy in [(1, 0), (0, 1)]:
        a = gray.crop((dx, dy, gray.width, gray.height))
        b = gray.crop((0, 0, gray.width - dx, gray.height - dy))
        edges += sum(ImageChops.difference(a, b).histogram()[32:]) / (a.width * a.height)
    return [round(x, 2) for x in (mm, height, dark*100, color*100, edges*50)]


def corpus(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != REFERENCE:
        raise ValueError("Use the October 2026 report listed in references/illustration.md")
    xml = subprocess.check_output(["pdftotext", "-q", "-bbox", str(path), "-"])
    pages = ET.fromstring(xml).findall(".//{*}page")
    for number, page in enumerate(PAGES, 1):
        words = pages[page-1].findall(".//{*}word")
        caption = next(float(w.get("yMin")) for w in words
                       if w.text == "Figure" and float(w.get("xMin")) < 60)
        # Margins and header rule fixed in this edition. Leave a small caption gutter.
        bottom = round(2 * (caption - 4))
        data = subprocess.check_output(["pdftoppm", "-q", "-f", str(page), "-singlefile",
                                        "-r", "144", "-png", str(path)])
        crop = Image.open(io.BytesIO(data)).crop((92, 100, 1132, bottom))
        yield [number, page, *profile(crop, 520*25.4/72)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--width-mm", type=float, help="Final physical width of figure-only image")
    group.add_argument("--corpus", action="store_true", help="Measure 12 main figures from PDF")
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["figure", "page", "width_mm", "height_mm", "dark_pct", "chroma_pct", "edge_pct"])
    if args.corpus:
        writer.writerows(corpus(args.file))
    else:
        if not 0 < args.width_mm <= 1000:
            parser.error("expected print width in (0, 1000] mm")
        writer.writerow([args.file.stem, "", *profile(Image.open(args.file), args.width_mm)])


if __name__ == "__main__":
    main()
