#!/usr/bin/env python3
"""Deterministic physical-geometry, live-text typography, font-embedding, and spec-consistency audit for nature-figure exports.

Standard library + optional Poppler (pdfinfo, pdffonts) only — zero PyMuPDF / CairoSVG / lxml dependency.
Usage:
  python3 check_figure_export.py --svg figure.svg [--pdf figure.pdf] [--png figure.png] [--spec figure-spec.json]
                                 [--min-pt 5.0] [--warn-pt 6.0] [--require-groups] [--font-family Inter] [--json report.json]
"""
from __future__ import annotations

import argparse
import base64
import json
import math
import pathlib
import re
import shutil
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET

SVG_NS = "{http://www.w3.org/2000/svg}"
XLINK_HREF = "{http://www.w3.org/1999/xlink}href"
UNIT_TO_PT = {"pt": 1.0, "px": 72.0 / 96.0, "in": 72.0, "mm": 72.0 / 25.4, "cm": 72.0 / 2.54, "": 1.0}


def _raster_dimensions_from_bytes(data: bytes) -> tuple[int, int] | None:
    """Extract (width_px, height_px) from PNG or JPEG header bytes using stdlib only."""
    if len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n":
        w_px, h_px = struct.unpack(">II", data[16:24])
        return int(w_px), int(h_px)
    if len(data) >= 4 and data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            while marker == 0xFF and i + 2 < len(data):
                i += 1
                marker = data[i + 1]
            if marker in (0xD8, 0xD9) or (0xD0 <= marker <= 0xD7):
                i += 2
                continue
            if i + 4 > len(data):
                break
            seg_len = struct.unpack(">H", data[i + 2:i + 4])[0]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                if i + 9 <= len(data):
                    h_px, w_px = struct.unpack(">HH", data[i + 5:i + 9])
                    return int(w_px), int(h_px)
                break
            i += 2 + seg_len
    return None


def _marker_cone_bounds(marker_el: ET.Element) -> dict | None:
    """Compute marker triangle bounding cone (x_back, x_tip, half_h) in marker coordinate units."""
    xs: list[float] = []
    ys: list[float] = []
    for ch in marker_el.iter():
        tag = ch.tag.replace(SVG_NS, "")
        if tag == "path":
            d = ch.attrib.get("d", "")
            toks = re.findall(r"[A-Za-z]|[-+]?(?:\d+\.?\d*|\.\d+)", d)
            cx, cy = 0.0, 0.0
            cmd = ""
            idx = 0
            while idx < len(toks):
                tk = toks[idx]
                if tk.isalpha():
                    cmd = tk
                    idx += 1
                    continue
                if cmd in ("M", "L"):
                    cx, cy = float(toks[idx]), float(toks[idx + 1])
                    xs.append(cx); ys.append(cy); idx += 2
                elif cmd in ("m", "l"):
                    cx += float(toks[idx]); cy += float(toks[idx + 1])
                    xs.append(cx); ys.append(cy); idx += 2
                elif cmd == "H":
                    cx = float(toks[idx]); xs.append(cx); ys.append(cy); idx += 1
                elif cmd == "V":
                    cy = float(toks[idx]); xs.append(cx); ys.append(cy); idx += 1
                else:
                    idx += 1
        elif tag in ("polygon", "polyline"):
            nums = [float(v) for v in re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)", ch.attrib.get("points", ""))]
            xs.extend(nums[0::2])
            ys.extend(nums[1::2])
    if len(xs) < 3 or max(xs) <= min(xs) or max(ys) <= min(ys):
        return None
    vb_raw = marker_el.attrib.get("viewBox", "")
    vb = [float(x) for x in re.split(r"[\s,]+", vb_raw.strip()) if x] if vb_raw else []
    mw = float(re.sub(r"[a-zA-Z%]+$", "", marker_el.attrib.get("markerWidth", "3")) or 3.0)
    mh = float(re.sub(r"[a-zA-Z%]+$", "", marker_el.attrib.get("markerHeight", "3")) or 3.0)
    sx = (mw / vb[2]) if (len(vb) == 4 and vb[2] > 0) else 1.0
    sy = (mh / vb[3]) if (len(vb) == 4 and vb[3] > 0) else 1.0
    ref_x = float(re.sub(r"[a-zA-Z%]+$", "", marker_el.attrib.get("refX", "0")) or 0.0)
    ref_y = float(re.sub(r"[a-zA-Z%]+$", "", marker_el.attrib.get("refY", str(0.5 * (min(ys) + max(ys))))) or 0.0)
    units = marker_el.attrib.get("markerUnits", "strokeWidth")
    half_h = max(abs(max(ys) - ref_y), abs(ref_y - min(ys))) * sy
    return {
        "x_back": min(xs) * sx,
        "x_tip": max(xs) * sx,
        "ref_x": ref_x * sx,
        "half_h": half_h,
        "units": units,
    }


def parse_length_pt(raw: str | None) -> tuple[float | None, str]:
    if not raw:
        return None, ""
    m = re.match(r"^\s*([+-]?(?:\d+\.?\d*|\.\d+))\s*([a-zA-Z%]*)\s*$", raw)
    if not m or m.group(2) not in UNIT_TO_PT:
        return None, (m.group(2) if m else raw)
    return float(m.group(1)) * UNIT_TO_PT[m.group(2)], m.group(2)


def transform_scale(attr: str | None) -> float:
    """Uniform/geometric scale factor contributed by an SVG transform attribute."""
    if not attr:
        return 1.0
    scale = 1.0
    for fn, args_s in re.findall(r"([a-zA-Z]+)\(([^)]*)\)", attr):
        nums = [float(x) for x in re.split(r"[\s,]+", args_s.strip()) if x]
        if fn == "scale" and nums:
            sx = abs(nums[0])
            sy = abs(nums[1]) if len(nums) > 1 else sx
            scale *= math.sqrt(sx * sy)
        elif fn == "matrix" and len(nums) >= 4:
            a, b, c, d = nums[:4]
            det = abs(a * d - b * c)
            if det > 0:
                scale *= math.sqrt(det)
    return scale


def style_map(el: ET.Element) -> dict[str, str]:
    out = {}
    raw = el.attrib.get("style", "")
    for part in raw.split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            out[k.strip().lower()] = v.strip()
    return out


def parse_font_size_user(val: str | None) -> float | None:
    if not val:
        return None
    m = re.match(r"^\s*([+-]?(?:\d+\.?\d*|\.\d+))\s*(pt|px|mm|cm|in|)?\s*$", val)
    if not m:
        return None
    num = float(m.group(1))
    unit = m.group(2) or ""
    # Inside SVG user coordinates (e.g. Matplotlib writes viewBox in pt and font-size: 7.5px meaning 7.5 user units):
    if unit in ("", "px", "pt"):
        return num
    return num * UNIT_TO_PT[unit]


def check_svg(
    svg_path: pathlib.Path,
    min_pt: float = 5.0,
    require_groups: bool = False,
    font_family: str = "Arial",
    warn_pt: float = 6.0,
) -> dict:
    findings: list[dict] = []
    root = ET.parse(svg_path).getroot()
    w_pt, w_unit = parse_length_pt(root.attrib.get("width"))
    h_pt, h_unit = parse_length_pt(root.attrib.get("height"))
    vb_raw = root.attrib.get("viewBox", "")
    vb = [float(x) for x in re.split(r"[\s,]+", vb_raw.strip()) if x] if vb_raw else []
    if w_pt is None or h_pt is None or w_unit == "" or h_unit == "":
        findings.append({"level": "error", "code": "svg-physical-size", "msg": f"SVG width/height must carry explicit physical units (got width={root.attrib.get('width')!r}, height={root.attrib.get('height')!r})"})
    user_to_pt = (w_pt / vb[2]) if (w_pt and len(vb) == 4 and vb[2] > 0) else 1.0

    # Traverse tree tracking cumulative scale and inherited font-size / family
    text_nodes = 0
    tspan_nodes = 0
    use_glyphs = 0
    measured_pts: list[tuple[float, str, str]] = []
    families: set[str] = set()
    named_groups: list[str] = []
    embedded_dpis: list[tuple[float, str]] = []
    markers: dict[str, dict] = {}
    for m_el in root.iter(f"{SVG_NS}marker"):
        mid = m_el.attrib.get("id", "")
        cb = _marker_cone_bounds(m_el)
        if mid and cb:
            markers[mid] = cb
    protruding_markers: dict[str, str] = {}
    backing_overlaps: list[str] = []

    def _geom_sig(el: ET.Element) -> str | None:
        tag = el.tag.replace(SVG_NS, "")
        if tag == "line":
            return f"line:{el.attrib.get('x1')},{el.attrib.get('y1')}->{el.attrib.get('x2')},{el.attrib.get('y2')}"
        if tag == "path" and el.attrib.get("d"):
            return f"path:{el.attrib.get('d')}"
        return None

    def walk(el: ET.Element, cum_scale: float, inh_fs: float | None, inh_fam: str | None, inh_sw: float, inh_cap: str) -> None:
        nonlocal text_nodes, tspan_nodes, use_glyphs
        s = cum_scale * transform_scale(el.attrib.get("transform"))
        st = style_map(el)
        fs = parse_font_size_user(st.get("font-size") or el.attrib.get("font-size")) or inh_fs
        fam = (st.get("font-family") or el.attrib.get("font-family") or inh_fam or "").strip("'\" ")
        sw_raw = st.get("stroke-width") or el.attrib.get("stroke-width")
        sw = parse_font_size_user(sw_raw) if sw_raw else inh_sw
        if sw is None:
            sw = inh_sw
        cap = (st.get("stroke-linecap") or el.attrib.get("stroke-linecap") or inh_cap or "butt").strip()

        me_raw = st.get("marker-end") or el.attrib.get("marker-end") or ""
        stroke_col = (st.get("stroke") or el.attrib.get("stroke") or "").strip().lower()
        is_white_halo = stroke_col in ("#fff", "#ffffff", "white")
        m_ref = re.search(r"url\(#([^)]+)\)", me_raw)
        if m_ref and m_ref.group(1) in markers and sw > 0 and not is_white_halo:
            mid = m_ref.group(1)
            mk = markers[mid]
            scale_m = sw if mk["units"] != "userSpaceOnUse" else 1.0
            x_back = mk["x_back"] * scale_m
            x_tip = mk["x_tip"] * scale_m
            x_end = mk["ref_x"] * scale_m + (0.5 * sw if cap in ("round", "square") else 0.0)
            span = max(1e-6, x_tip - x_back)
            cone_half_w = mk["half_h"] * scale_m * max(0.0, (x_tip - x_end) / span)
            if x_end >= x_tip - 1e-4 or 0.5 * sw > cone_half_w + 0.04 * sw:
                protruding_markers.setdefault(
                    mid,
                    f"marker #{mid} refX places stroke half-width ({0.5*sw:.2f}) outside arrowhead cone ({cone_half_w:.2f})",
                )

        if el.tag == f"{SVG_NS}g":
            gid = el.attrib.get("id", "")
            if gid.startswith(("panel_", "label_", "legend_")):
                named_groups.append(gid)
        elif el.tag == f"{SVG_NS}image":
            href = el.attrib.get(XLINK_HREF) or el.attrib.get("href") or ""
            iw_u = parse_font_size_user(el.attrib.get("width"))
            ih_u = parse_font_size_user(el.attrib.get("height"))
            img_bytes: bytes | None = None
            if href.startswith("data:image/") and ";base64," in href:
                try:
                    img_bytes = base64.b64decode(href.split(";base64,", 1)[1])
                except Exception:
                    img_bytes = None
            elif href and not href.startswith(("http://", "https://", "data:")):
                cand = (svg_path.parent / href).resolve()
                if cand.is_file():
                    img_bytes = cand.read_bytes()
            dims = _raster_dimensions_from_bytes(img_bytes) if img_bytes else None
            if dims and iw_u and ih_u and iw_u > 0 and ih_u > 0:
                w_in = (iw_u * s * user_to_pt) / 72.0
                h_in = (ih_u * s * user_to_pt) / 72.0
                if w_in > 0 and h_in > 0:
                    eff = min(dims[0] / w_in, dims[1] / h_in)
                    embedded_dpis.append((round(eff, 1), el.attrib.get("id") or f"{dims[0]}x{dims[1]}"))
        elif el.tag == f"{SVG_NS}use":
            href = el.attrib.get(XLINK_HREF) or el.attrib.get("href") or ""
            if "DejaVu" in href or "Arial" in href or href.startswith("#glyph"):
                use_glyphs += 1
        elif el.tag in (f"{SVG_NS}text", f"{SVG_NS}tspan"):
            if el.tag == f"{SVG_NS}text":
                text_nodes += 1
            else:
                tspan_nodes += 1
            txt = (el.text or "").strip()
            if txt and fs is not None:
                pt = round(fs * s * user_to_pt, 3)
                measured_pts.append((pt, el.tag.replace(SVG_NS, ""), txt[:32]))
                if fam:
                    families.add(fam)
        prev_sig: str | None = None
        prev_has_marker = False
        for ch in el:
            sig = _geom_sig(ch)
            ch_st = style_map(ch)
            ch_me = ch_st.get("marker-end") or ch.attrib.get("marker-end") or ""
            has_mk = "url(#" in ch_me
            if sig and prev_sig == sig and has_mk and not prev_has_marker:
                backing_overlaps.append(sig[:48])
            prev_sig = sig
            prev_has_marker = has_mk
            walk(ch, s, fs, fam, sw, cap)

    walk(root, 1.0, None, None, 1.0, "butt")

    for mid, msg in sorted(protruding_markers.items()):
        findings.append({"level": "error", "code": "svg-marker-shaft-protrusion", "msg": msg})
    if backing_overlaps:
        findings.append({
            "level": "error",
            "code": "svg-arrow-backing-protrusion",
            "msg": f"{len(backing_overlaps)} un-retracted backing stroke(s) share exact endpoint with a marker-end arrow ({backing_overlaps[0]})",
        })
    low_emb = [(dpi, label) for dpi, label in embedded_dpis if dpi <= 300.0]
    if low_emb:
        worst_dpi, worst_lbl = min(low_emb, key=lambda r: r[0])
        findings.append({
            "level": "error",
            "code": "svg-embedded-image-low-dpi",
            "msg": f"{len(low_emb)} embedded raster(s) at or below 300 dpi at placed size (min {worst_dpi:.1f} dpi on {worst_lbl})",
        })

    if text_nodes == 0:
        findings.append({"level": "error", "code": "svg-outlined-text", "msg": f"0 live <text> elements found ({use_glyphs} glyph <use> refs); set svg.fonttype='none'"})
    elif use_glyphs > 0:
        findings.append({"level": "error", "code": "svg-outlined-glyphs", "msg": f"{use_glyphs} outlined glyph <use> refs found alongside <text>"})

    below_err = [(pt, tag, txt) for pt, tag, txt in measured_pts if pt < min_pt - 0.02]
    if below_err:
        worst = min(below_err, key=lambda r: r[0])
        samples = ", ".join(f"<{tag}> {txt!r} ({pt:.2f} pt)" for pt, tag, txt in below_err[:5])
        findings.append({"level": "error", "code": "min-text-pt", "msg": f"{len(below_err)} text/tspan run(s) below {min_pt:.1f} pt hard floor (min {worst[0]:.2f} pt): {samples}"})

    if warn_pt > min_pt:
        below_warn = [(pt, tag, txt) for pt, tag, txt in measured_pts if min_pt - 0.02 <= pt < warn_pt - 0.02]
        if below_warn:
            worst = min(below_warn, key=lambda r: r[0])
            samples = ", ".join(f"<{tag}> {txt!r} ({pt:.2f} pt)" for pt, tag, txt in below_warn[:5])
            findings.append({"level": "warn", "code": "min-text-pt-warn", "msg": f"{len(below_warn)} text/tspan run(s) between {min_pt:.1f} and {warn_pt:.1f} pt (min {worst[0]:.2f} pt): {samples}"})

    unexpected = [f for f in sorted(families)
                  if f.split(",")[0].strip("'\" ").casefold() != font_family.casefold()]
    if unexpected:
        findings.append({"level": "error", "code": "svg-font-family", "msg": f"Expected {font_family} first in SVG font-family, found {unexpected}"})

    if require_groups and not any(g.startswith("panel_") for g in named_groups):
        findings.append({"level": "warn", "code": "svg-named-groups", "msg": "No named panel_* groups found in SVG (Figma handoff expects named panel/label groups)"})

    return {
        "width_pt": round(w_pt, 3) if w_pt else None,
        "height_pt": round(h_pt, 3) if h_pt else None,
        "width_mm": round(w_pt * 25.4 / 72.0, 2) if w_pt else None,
        "height_mm": round(h_pt * 25.4 / 72.0, 2) if h_pt else None,
        "text_elements": text_nodes,
        "tspan_elements": tspan_nodes,
        "min_pt": min((r[0] for r in measured_pts), default=None),
        "max_pt": max((r[0] for r in measured_pts), default=None),
        "distinct_pts": sorted({round(r[0], 2) for r in measured_pts}),
        "families": sorted(families),
        "named_groups": named_groups,
        "embedded_image_min_dpi": min((r[0] for r in embedded_dpis), default=None),
        "findings": findings,
    }


def pdf_family_matches(name: str, family: str) -> bool:
    """Match a PDF subset or PostScript name, allowing common weight and style suffixes."""
    face = re.sub(r"^[A-Z]{6}\+", "", name)
    compact = lambda s: re.sub(r"[\s_-]", "", s).casefold()
    suffix = r"(?:thin|extralight|light|regular|medium|semibold|bold|extrabold|black|roman)?(?:italic|oblique)?(?:mt)?"
    return bool(re.fullmatch(re.escape(compact(family)) + suffix, compact(face)))


def check_pdf(pdf_path: pathlib.Path, font_family: str | None = None) -> dict:
    findings: list[dict] = []
    info: dict = {}
    if shutil.which("pdfinfo"):
        out = subprocess.run(
            ["pdfinfo", str(pdf_path)], capture_output=True, text=True, encoding="utf-8", errors="replace", check=True
        ).stdout
        for line in out.splitlines():
            if line.startswith("Page size:"):
                parts = line.split()
                info["page_pt"] = [float(parts[2]), float(parts[4])]
                info["page_mm"] = [round(float(parts[2]) * 25.4 / 72.0, 2), round(float(parts[4]) * 25.4 / 72.0, 2)]
    if shutil.which("pdffonts"):
        rows = subprocess.run(
            ["pdffonts", str(pdf_path)], capture_output=True, text=True, encoding="utf-8", errors="replace", check=True
        ).stdout.splitlines()[2:]
        fonts = []
        for r in rows:
            if not r.strip():
                continue
            toks = r.split()
            emb = toks[-5] == "yes"
            t3 = "Type 3" in r
            name = toks[0]
            fonts.append({"name": name, "embedded": emb, "type3": t3})
            if not emb:
                findings.append({"level": "error", "code": "pdf-font-unembedded", "msg": f"PDF font {name} is not embedded"})
            if t3:
                findings.append({"level": "error", "code": "pdf-type3-font", "msg": f"PDF font {name} is Type 3 (set pdf.fonttype=42)"})
            unexpected = (not pdf_family_matches(name, font_family) if font_family
                          else "DejaVu" in name or "Liberation" in name)
            if unexpected:
                findings.append({"level": "error", "code": "pdf-font-fallback", "msg": f"Unexpected PDF face {name}, expected {font_family or 'Arial'}"})
        info["fonts"] = fonts
    info["findings"] = findings
    return info


def check_png(png_path: pathlib.Path, width_mm: float | None, height_mm: float | None) -> dict:
    findings: list[dict] = []
    data = png_path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return {"findings": [{"level": "error", "code": "png-invalid", "msg": "Not a valid PNG file"}]}
    w_px, h_px = struct.unpack(">II", data[16:24])
    phys_dpi = None
    pos = 8
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        if ctype == b"pHYs" and length == 9:
            px_u, py_u, unit = struct.unpack(">IIB", data[pos + 8:pos + 17])
            if unit == 1:
                phys_dpi = [round(px_u * 0.0254, 2), round(py_u * 0.0254, 2)]
            break
        if ctype == b"IEND":
            break
        pos += 12 + length
    eff_dpi = None
    if width_mm and height_mm:
        eff_dpi = [round(w_px / (width_mm / 25.4), 2), round(h_px / (height_mm / 25.4), 2)]
        if min(eff_dpi) <= 300.0:
            findings.append({"level": "error", "code": "png-low-dpi", "msg": f"Effective PNG DPI {eff_dpi} is not strictly above 300 dpi"})
    return {"pixels": [w_px, h_px], "phys_dpi": phys_dpi, "effective_dpi": eff_dpi, "findings": findings}


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--svg", type=pathlib.Path, required=True)
    ap.add_argument("--pdf", type=pathlib.Path)
    ap.add_argument("--png", type=pathlib.Path)
    ap.add_argument("--spec", type=pathlib.Path)
    ap.add_argument("--min-pt", type=float, default=5.0)
    ap.add_argument("--warn-pt", type=float, default=6.0)
    ap.add_argument("--require-groups", action="store_true")
    ap.add_argument("--font-family", help="Check the first declared SVG family and every embedded PDF face against this family")
    ap.add_argument("--json", type=pathlib.Path)
    args = ap.parse_args(argv)

    svg_res = check_svg(args.svg, args.min_pt, args.require_groups, args.font_family or "Arial", args.warn_pt)
    all_findings = list(svg_res["findings"])
    report: dict = {"svg": svg_res}

    if args.pdf and args.pdf.exists():
        pdf_res = check_pdf(args.pdf, args.font_family)
        report["pdf"] = pdf_res
        all_findings.extend(pdf_res["findings"])

    if args.png and args.png.exists():
        png_res = check_png(args.png, svg_res.get("width_mm"), svg_res.get("height_mm"))
        report["png"] = png_res
        all_findings.extend(png_res["findings"])

    if args.spec and args.spec.exists():
        spec = json.loads(args.spec.read_text(encoding="utf-8"))
        # Cross-check pixel dimensions if declared in spec
        spec_px = None
        for key in ("png_pixels", "pixels", "proof_pixels"):
            if isinstance(spec.get(key), list):
                spec_px = spec[key]
        if spec_px is None and isinstance(spec.get("exports"), dict):
            png_exp = spec["exports"].get("png") or spec["exports"].get("figure.png")
            if isinstance(png_exp, dict):
                spec_px = png_exp.get("pixels") or (
                    [png_exp["width_px"], png_exp["height_px"]] if "width_px" in png_exp and "height_px" in png_exp else None
                )
        if spec_px is None and isinstance(spec.get("qa_checks"), dict):
            qpx = spec["qa_checks"].get("png_dimensions_px")
            if isinstance(qpx, list):
                spec_px = qpx
        if spec_px and "png" in report and spec_px != report["png"].get("pixels"):
            all_findings.append({
                "level": "error",
                "code": "spec-png-mismatch",
                "msg": f"figure-spec.json lists PNG pixels {spec_px}, but rendered PNG is {report['png'].get('pixels')}",
            })

    errors = [f for f in all_findings if f["level"] == "error"]
    warns = [f for f in all_findings if f["level"] == "warn"]
    report["summary"] = {"errors": len(errors), "warnings": len(warns), "findings": all_findings}
    if args.json:
        args.json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{args.svg}: {svg_res['width_mm']} x {svg_res['height_mm']} mm | min_pt={svg_res['min_pt']} | distinct={svg_res['distinct_pts']} | errors={len(errors)} warnings={len(warns)}")
    for f in all_findings:
        print(f"  {f['level'].upper():5s} {f['code']}: {f['msg']}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
