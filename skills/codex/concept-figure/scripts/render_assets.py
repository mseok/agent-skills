"""Inventory native PDF images or local renders and place selected ones in SVG. Page and occurrence start at 1.

uv run --with pymupdf python render_assets.py source.pdf --page 2
uv run --with pymupdf python render_assets.py source.pdf --page 2 --take 1 3 --out selected
uv run --with pillow python render_assets.py render.png --width-mm 65
The source page can also have overlaid text, masks, clipping and other vector marks.
Verify the composition against the page before using a native asset.
"""

import argparse
import base64
import hashlib
import json
import math
from pathlib import Path


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def inventory(page):
    """Return occurrences in page order with normalized PDF raster -> visible page transforms."""
    import pymupdf as fitz

    for index, image in enumerate(page.get_image_info(xrefs=True), 1):
        matrix = fitz.Matrix(*image["transform"]) * page.rotation_matrix
        bbox = fitz.Rect(0, 0, 1, 1) * matrix
        axes = (math.hypot(matrix.a, matrix.b), math.hypot(matrix.c, matrix.d))
        size = (image["width"], image["height"])
        yield dict(
            index=index,
            xref=image["xref"],
            pixels=size,
            bbox_pt=list(bbox),
            matrix=list(matrix),
            color=image["cs-name"],
            mask=image.get("has-mask"),
            dpi=[round(p * 72 / length, 2) if length else None for p, length in zip(size, axes)],
        )


def native_png(doc, item):
    import pymupdf as fitz

    ref = item["xref"]
    if not ref:
        raise ValueError("Inline or unidentified image. Use the original source file.")
    im = doc.extract_image(ref)
    if not im or not im["colorspace"]:
        raise ValueError("Unsupported image or stencil. Inspect the page before use.")
    smask = im.get("smask", 0)
    if not smask and (item["mask"] or doc.xref_get_key(ref, "Mask")[0] != "null"):
        raise ValueError("Unsupported mask. Obtain the composited source image.")
    if im["ext"] == "png" and not smask and im["colorspace"] in (1, 3):
        return im["image"]
    pix = fitz.Pixmap(doc, ref)
    if pix.colorspace.n not in (1, 3):
        pix = fitz.Pixmap(fitz.csRGB, pix)
    if smask:
        pix = fitz.Pixmap(fitz.Pixmap(pix, 0), fitz.Pixmap(doc, smask))
    return pix.tobytes("png")


def extract(pdf, page_number, take=None, out=None):
    import pymupdf as fitz

    pdf = Path(pdf)
    with fitz.open(pdf) as doc:
        if not 1 <= page_number <= len(doc):
            raise ValueError("Page outside document")
        page = doc[page_number - 1]
        items = list(inventory(page))
        result = dict(
            source=pdf.name,
            sha256=digest(pdf.read_bytes()),
            page=page_number,
            rotation=page.rotation,
            images=items,
        )
        if take is None and out is None:
            return result
        if not take or not out or not set(take) <= set(range(1, len(items) + 1)):
            raise ValueError("Specify --out and valid 1-based occurrence numbers in --take.")
        result["images"] = chosen = [i for i in items if i["index"] in take]
        directory = Path(out)
        files = {}
        for item in chosen:
            blob = native_png(doc, item)
            item.update(file=f"render{item['index']}.png", sha256=digest(blob))
            files[directory / item["file"]] = blob
        files[directory / "renders.json"] = (json.dumps(result, indent=2) + "\n").encode()
        directory.mkdir(exist_ok=True, parents=True)
        for name, blob in files.items():
            if name.exists() and name.read_bytes() != blob:
                raise FileExistsError(f"{name} differs. Choose another directory.")
        for name, blob in files.items():
            if not name.exists():
                name.write_bytes(blob)
        return result


def local_image(path):
    """Read an upright uncropped renderer output. Keep original bytes and alpha."""
    from PIL import Image

    path = Path(path)
    with Image.open(path) as img:
        if img.format not in ("PNG", "JPEG") or getattr(img, "is_animated", False):
            raise ValueError("Use a single PNG or JPEG renderer output.")
        if img.getexif().get(274, 1) != 1:
            raise ValueError("Resolve EXIF orientation in the source before placing.")
        w, h = img.size
        mime = Image.MIME[img.format]
        img.load()
    return dict(
        file=path.name,
        sha256=digest(path.read_bytes()),
        mime=mime,
        pixels=[w, h],
        bbox_px=[0, 0, w, h],
        matrix=[w, 0, 0, h, 0, 0],
    )


def placement(item, x, y, width):
    """Map normalized image coordinates to SVG units, including page rotation."""
    if width <= 0:
        raise ValueError("Width must be positive")
    x0, y0, x1, y1 = item.get("bbox_pt") or item["bbox_px"]
    a, b, c, d, e, f = item["matrix"]
    if x1 <= x0 or y1 <= y0 or a * d == b * c:
        raise ValueError("Invalid image transform")
    scale = width / (x1 - x0)
    matrix = [a * scale, b * scale, c * scale, d * scale, x + (e - x0) * scale, y + (f - y0) * scale]
    return matrix, (y1 - y0) * scale


def effective_ppi(item, width_mm):
    """Report resolution along both image axes, after final placement."""
    (a, b, c, d, _, _), _h = placement(item, 0, 0, width_mm)
    return [
        round(n * 25.4 / length, 2) for n, length in zip(item["pixels"], (math.hypot(a, b), math.hypot(c, d)))
    ]


def svg_image(directory, item, x, y, width):
    """Place a native image at its visible top left. Return the SVG tag and height."""
    blob = (Path(directory) / item["file"]).read_bytes()
    if digest(blob) != item["sha256"]:
        raise ValueError("Image digest differs from manifest")
    matrix, height = placement(item, x, y, width)
    transform = " ".join(f"{v:.8f}" for v in matrix)
    mime = item.get("mime", "image/png")
    if mime not in ("image/png", "image/jpeg"):
        raise ValueError("Unsupported MIME type")
    data = base64.b64encode(blob).decode("ascii")
    return (
        f'<image width="1" height="1" preserveAspectRatio="none" transform="matrix({transform})" '
        f'xlink:href="data:{mime};base64,{data}"/>',
        height,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--page", type=int)
    parser.add_argument("--take", type=int, nargs="+")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--width-mm", type=float, help="Placed width of each visible image")
    args = parser.parse_args()
    if args.page is not None:
        result = extract(args.source, args.page, args.take, args.out)
    elif args.take or args.out or args.source.suffix.lower() == ".pdf":
        parser.error("For PDF inspection or extraction include --page.")
    else:
        result = dict(images=[local_image(args.source)])
    if args.width_mm is not None:
        for item in result["images"]:
            item["placed_ppi"] = effective_ppi(item, args.width_mm)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
