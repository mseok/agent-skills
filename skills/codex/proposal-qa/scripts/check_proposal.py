#!/usr/bin/env python3
"""Deterministic static, package and anchor QA checks for research proposals.

Supports .docx, .hwpx, .txt and .md proposals using Python stdlib only. Checks
leftover draft/review markers, premature final-submission naming, DOCX/HWPX
embedded media relationships, and (with --source) numeric/protected-phrase
anchor diffs and ZIP template-member changes.
"""

import argparse
import hashlib
import importlib.util
import json
import posixpath
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

DRAFT_MARKER_RE = re.compile(
    r"\b(?:TODO|TBD|XXX)\b|\(\?\)|\[(?:AUTHOR|CITE)(?::[^\]]*)?\]?|"
    r"확인\s*필요|작성\s*예정|기입\s*예정|추후\s*기입"
)
FINAL_NAME_RE = re.compile(r"제출본|최종본")
LAYOUT_MEMBERS = {
    "word/styles.xml",
    "word/settings.xml",
    "word/numbering.xml",
    "word/theme/theme1.xml",
    "Contents/header.xml",
}


def _load_check_anchors():
    anchors_path = Path(__file__).resolve().parents[2] / "proposal-writing" / "scripts" / "check_anchors.py"
    if not anchors_path.is_file():
        raise FileNotFoundError(f"Sibling proposal-writing anchor checker not found at {anchors_path}")
    spec = importlib.util.spec_from_file_location("proposal_writing_check_anchors", anchors_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load module spec from {anchors_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _local_name(tag):
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def _finding(severity, category, location, search, message):
    return {
        "severity": severity,
        "category": category,
        "location": location,
        "search": search.strip()[:120],
        "message": message,
    }


def _sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def _extract_docx_paragraphs(zf):
    paragraphs = []
    xml_names = [n for n in sorted(zf.namelist())
                 if n == "word/document.xml" or re.match(r"^word/(?:header|footer)\d*\.xml$", n)]
    for name in xml_names:
        root = ET.fromstring(zf.read(name))
        idx = 0
        for elem in root.iter():
            if _local_name(elem.tag) == "p":
                text = "".join(t.text or "" for t in elem.iter() if _local_name(t.tag) in ("t", "delText"))
                if text.strip():
                    idx += 1
                    paragraphs.append((f"{name}#p{idx}", text))
    return paragraphs


def _extract_hwpx_paragraphs(zf):
    paragraphs = []
    xml_names = [n for n in sorted(zf.namelist()) if re.match(r"^Contents/section\d+\.xml$", n)]
    for name in xml_names:
        root = ET.fromstring(zf.read(name))
        idx = 0
        for elem in root.iter():
            if _local_name(elem.tag) == "p":
                text = "".join(t.text or "" for t in elem.iter() if _local_name(t.tag) == "t")
                if text.strip():
                    idx += 1
                    paragraphs.append((f"{name}#p{idx}", text))
    return paragraphs


def extract_document(path):
    """Extract (format_name, paragraphs, package_info, findings) from a proposal file."""
    path = Path(path).resolve()
    suffix = path.suffix.lower()
    findings = []

    if suffix in (".txt", ".md"):
        text = path.read_text(encoding="utf-8", errors="replace")
        paragraphs = [(f"{path.name}:L{i}", line) for i, line in enumerate(text.splitlines(), 1) if line.strip()]
        return suffix.lstrip("."), paragraphs, {}, findings

    if suffix == ".hwp":
        raise ValueError(
            f"Binary .hwp ({path.name}) cannot be parsed by stdlib XML checks; "
            "convert/export to .hwpx or inspect via hwp-agent-edit."
        )

    if suffix not in (".docx", ".hwpx"):
        raise ValueError(f"Unsupported proposal format: {path.suffix} (supported: .docx, .hwpx, .txt, .md)")

    with zipfile.ZipFile(path, "r") as zf:
        names = set(zf.namelist())
        if suffix == ".docx":
            if "word/document.xml" not in names:
                raise ValueError(f"Invalid .docx package (missing word/document.xml): {path}")
            paragraphs = _extract_docx_paragraphs(zf)
            pkg = _inspect_docx_media(zf, names, findings)
            return "docx", paragraphs, pkg, findings

        sections = [n for n in names if re.match(r"^Contents/section\d+\.xml$", n)]
        if not sections:
            raise ValueError(f"Invalid .hwpx package (missing Contents/section*.xml): {path}")
        paragraphs = _extract_hwpx_paragraphs(zf)
        pkg = _inspect_hwpx_media(zf, names, sections, findings)
        return "hwpx", paragraphs, pkg, findings


def _inspect_docx_media(zf, names, findings):
    rels = {}
    rels_path = "word/_rels/document.xml.rels"
    if rels_path in names:
        rroot = ET.fromstring(zf.read(rels_path))
        for elem in rroot.iter():
            if _local_name(elem.tag) == "Relationship":
                rid = elem.attrib.get("Id")
                target = elem.attrib.get("Target")
                if rid and target:
                    rels[rid] = (target, elem.attrib.get("TargetMode", ""))

    doc_root = ET.fromstring(zf.read("word/document.xml"))
    placements = 0
    resolved_targets = []
    for elem in doc_root.iter():
        if _local_name(elem.tag) == "blip":
            rid = None
            for k, v in elem.attrib.items():
                if _local_name(k) in ("embed", "link"):
                    rid = v
                    break
            if not rid:
                continue
            placements += 1
            if rid not in rels:
                findings.append(_finding("FAIL", "broken_media_ref", "word/document.xml", rid,
                                         f"Image relationship ID '{rid}' missing from {rels_path}."))
                continue
            target, mode = rels[rid]
            if mode.lower() == "external":
                findings.append(_finding("WARN", "external_media_link", "word/document.xml", target,
                                         "Image uses an external link instead of being embedded offline."))
                continue
            member = posixpath.normpath(posixpath.join("word", target))
            if member not in names:
                findings.append(_finding("FAIL", "broken_media_ref", "word/document.xml", target,
                                         f"Referenced DOCX media target missing from archive: {member}"))
            elif member not in resolved_targets:
                resolved_targets.append(member)

    raw_media = sorted(n for n in names if n.startswith("word/media/") and not n.endswith("/"))
    return {
        "image_placements": placements,
        "distinct_referenced_media": len(resolved_targets),
        "raw_media_files": len(raw_media),
        "referenced_media": resolved_targets,
    }


def _inspect_hwpx_media(zf, names, sections, findings):
    manifest = {}
    if "Contents/content.hpf" in names:
        hroot = ET.fromstring(zf.read("Contents/content.hpf"))
        for elem in hroot.iter():
            if _local_name(elem.tag) == "item":
                item_id = elem.attrib.get("id")
                href = elem.attrib.get("href")
                if item_id and href:
                    manifest[item_id] = href

    raw_media = sorted(n for n in names if n.startswith("BinData/") and not n.endswith("/"))
    by_stem = {Path(n).stem: n for n in raw_media}
    placements = 0
    resolved = []

    for sec in sorted(sections):
        sroot = ET.fromstring(zf.read(sec))
        for elem in sroot.iter():
            ref = elem.attrib.get("binaryItemIDRef")
            if not ref:
                continue
            placements += 1
            target = manifest.get(ref)
            if target:
                cand = posixpath.normpath(target)
                if cand not in names:
                    cand = posixpath.normpath(posixpath.join("Contents", target))
            else:
                cand = by_stem.get(ref, f"BinData/{ref}")
            if cand not in names:
                findings.append(_finding("FAIL", "broken_media_ref", sec, ref,
                                         f"Referenced HWPX binary item '{ref}' missing from archive ({cand})."))
            elif cand not in resolved:
                resolved.append(cand)

    return {
        "image_placements": placements,
        "distinct_referenced_media": len(resolved),
        "raw_media_files": len(raw_media),
        "referenced_media": resolved,
    }


def _zip_member_hashes(path):
    with zipfile.ZipFile(path, "r") as zf:
        return {name: _sha256_bytes(zf.read(name)) for name in sorted(zf.namelist()) if not name.endswith("/")}


def check_proposal(candidate_path, source_path=None, protect_phrases=None):
    candidate_path = Path(candidate_path).resolve()
    fmt, paragraphs, pkg_info, findings = extract_document(candidate_path)
    full_text = "\n".join(text for _, text in paragraphs)

    marker_hits = 0
    for loc, text in paragraphs:
        for m in DRAFT_MARKER_RE.finditer(text):
            marker_hits += 1
            findings.append(_finding("FAIL", "draft_marker", loc, text,
                                     f"Open draft/review marker left in proposal: '{m.group(0)}'."))

    if marker_hits > 0 and FINAL_NAME_RE.search(candidate_path.name):
        findings.append(_finding("WARN", "premature_final_name", candidate_path.name, candidate_path.name,
                                 "Filename uses 제출본/최종본 while open draft markers remain."))

    anchor_summary = {}
    package_diff = {}
    if source_path is not None:
        source_path = Path(source_path).resolve()
        src_fmt, src_paragraphs, _, _ = extract_document(source_path)
        src_text = "\n".join(text for _, text in src_paragraphs)

        anchors_mod = _load_check_anchors()
        num_diffs, phrase_diffs, missing_phrases = anchors_mod.diff_anchors(src_text, full_text, protect_phrases)
        for item in num_diffs:
            findings.append(_finding("WARN", "anchor_number_diff", candidate_path.name, item["token"],
                                     f"Numeric count changed for '{item['token']}': {item['source']} -> {item['candidate']}."))
        for phrase in missing_phrases:
            findings.append(_finding("FAIL", "protect_not_in_source", source_path.name, phrase,
                                     f"Protected phrase '{phrase}' does not appear in source document."))
        for item in phrase_diffs:
            findings.append(_finding("WARN", "anchor_phrase_diff", candidate_path.name, item["phrase"],
                                     f"Protected phrase count changed for '{item['phrase']}': {item['source']} -> {item['candidate']}."))
        anchor_summary = {"numeric_diffs": num_diffs, "protected_phrase_diffs": phrase_diffs}

        if fmt in ("docx", "hwpx") and src_fmt == fmt:
            src_hashes = _zip_member_hashes(source_path)
            cand_hashes = _zip_member_hashes(candidate_path)
            added = sorted(cand_hashes.keys() - src_hashes.keys())
            removed = sorted(src_hashes.keys() - cand_hashes.keys())
            changed = sorted(k for k in (src_hashes.keys() & cand_hashes.keys()) if src_hashes[k] != cand_hashes[k])
            unchanged = len((src_hashes.keys() & cand_hashes.keys()) - set(changed))
            package_diff = {
                "changed_members": changed,
                "added_members": added,
                "removed_members": removed,
                "unchanged_member_count": unchanged,
            }
            for member in changed:
                if member in LAYOUT_MEMBERS:
                    findings.append(_finding("WARN", "template_layout_drift", member, member,
                                             f"Template style/layout member changed relative to source: {member}"))

    counts = {sev: sum(1 for f in findings if f["severity"] == sev) for sev in ("FAIL", "WARN", "INFO")}
    return {
        "candidate": str(candidate_path),
        "candidate_sha256": _sha256_bytes(candidate_path.read_bytes()),
        "format": fmt,
        "paragraph_count": len(paragraphs),
        "media": pkg_info,
        "anchors": anchor_summary,
        "package_diff": package_diff,
        "counts": counts,
        "findings": findings,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("candidate", type=Path, help="proposal file (.docx, .hwpx, .txt, .md)")
    ap.add_argument("--source", type=Path, help="governing source or PI revision for anchor and package comparison")
    ap.add_argument("--protect", action="append", default=[], metavar="PHRASE",
                    help="literal phrase whose count must match --source")
    ap.add_argument("--json", action="store_true", help="emit JSON report")
    args = ap.parse_args()

    try:
        report = check_proposal(args.candidate, source_path=args.source, protect_phrases=args.protect)
    except (OSError, UnicodeError, ValueError, zipfile.BadZipFile, ET.ParseError) as exc:
        ap.error(str(exc))

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=1))
    else:
        c = report["counts"]
        print(f"== {report['candidate']} ({report['format']}) ==")
        print(f"FAIL: {c['FAIL']} | WARN: {c['WARN']} | INFO: {c['INFO']}")
        print(f"Paragraphs: {report['paragraph_count']} | SHA256: {report['candidate_sha256'][:12]}")
        if report["media"]:
            m = report["media"]
            print(f"Media: placements={m['image_placements']} distinct={m['distinct_referenced_media']} raw={m['raw_media_files']}")
        for item in report["findings"]:
            print(f"[{item['severity']}] {item['category']} ({item['location']}): {item['message']}")
            print(f"  Search: \"{item['search']}\"")

    sys.exit(1 if report["counts"]["FAIL"] > 0 else 0)


if __name__ == "__main__":
    main()
