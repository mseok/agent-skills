#!/usr/bin/env python3
"""Deterministic project-wide pre-submission QA checks for LaTeX manuscripts.

Recursively expands multi-file LaTeX projects (\\input/\\include), parses referenced
BibTeX files, reuses paper-writing/scripts/check_prose.py without duplicating prose
regexes, and emits Ctrl+F searchable FAIL/WARN/INFO findings for either journal
(Nature-family and general journals) or ml-conference submissions.
"""

import argparse
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

IMAGE_EXTS = ("", ".pdf", ".png", ".jpg", ".jpeg", ".eps", ".svg")
SKIP_DIRS = {".git", "__pycache__", "build", "out", "_minted", ".texpadtmp"}

INPUT_CMD = re.compile(r"\\(?:input|include)\{([^}\n]+)\}")
GRAPHICSPATH_CMD = re.compile(r"\\graphicspath\{((?:\{[^{}]*\}\s*)+)\}")
INCLUDEGRAPHICS_CMD = re.compile(r"\\includegraphics(?:\s*\[[^\]]*\])?\s*\{([^}\n]+)\}")
LABEL_CMD = re.compile(r"\\label\{([^}\n]+)\}")
REF_CMD = re.compile(r"\\(?:eq|c|C|auto|page|name)?ref\*?\{([^}\n]+)\}")
BIB_CMD = re.compile(r"\\(?:bibliography|addbibresource)\{([^}\n]+)\}")
CITE_KEYS_CMD = re.compile(
    r"\\(?:[Cc]ite(?:p|t|alp|alt|author|year|num|online)?|autocite|parencite|textcite|nocite)\*?(?:\[[^\]]*\])*\{([^}\n]+)\}"
)
SENTENCE_START_CITEP = re.compile(r"(?:^|(?<=[.!?]\s))\\citep\*?(?:\[[^\]]*\])*\{[^}\n]+\}", re.M)
AUTHOR_COMMENT_ACTIVE = re.compile(r"\\commentstrue\b|\\(?:todo|fixme|td)\b(?:\[[^\]]*\])?\{|\b(?:TODO|TBD|XXX)\b|\?\?\?")
BLIND_URL = re.compile(r"https?://(?:www\.)?(?:github\.com|gitlab\.com|bitbucket\.org|huggingface\.co)/\S+", re.I)
BLIND_ACKS = re.compile(r"\\(?:section\*?\{Acknowledg(?:e)?ments?\}|acks\b)", re.I)
NUMBERED_JOURNAL_HINT = re.compile(r"\\documentclass(?:\[[^\]]*\])?\{sn-jnl\}|\\bibliographystyle\{(?:naturemag|sn-[^}]+)\}")
VERBOSE_ML_CONF = re.compile(
    r"\b(?:Computer Vision and Pattern Recognition|International Conference on Machine Learning|"
    r"Neural Information Processing Systems|International Conference on Learning Representations|"
    r"International Conference on Computer Vision|European Conference on Computer Vision|"
    r"Association for Computational Linguistics|Empirical Methods in Natural Language Processing|"
    r"AAAI Conference on Artificial Intelligence)\b",
    re.I,
)
JOURNAL_DECLARATIONS = (
    ("Data availability", re.compile(r"\bdata\s+availability\b", re.I)),
    ("Code availability", re.compile(r"\bcode\s+availability\b", re.I)),
    ("Author contributions", re.compile(r"\bauthor\s+contributions?\b", re.I)),
    ("Competing interests", re.compile(r"\b(?:competing|conflict\s+of)\s+interests?\b", re.I)),
)
EXTENDED_DATA_REF = re.compile(r"\bExtended Data\s+(?:Fig(?:ure)?s?\.?|Tables?)\s*~?\d+[a-z]?\b")
SI_REF = re.compile(r"\bSupplementary\s+(?:Fig(?:ure)?s?\.?|Tables?|Notes?|Information|Data|Videos?)\s*~?S?\d*[a-z]?\b")
UNREF_TRACKED_PREFIX = ("fig:", "tab:", "app:", "ed:", "supp:")
PROSE_HARD_FAIL_KEYS = (
    "report_register",
    "weak_signpost",
    "summary_label",
    "british_spelling",
    "contractions",
    "em_dash",
    "latin_abbrev",
    "non_english",
)


def _load_check_prose():
    prose_path = Path(__file__).resolve().parents[2] / "paper-writing" / "scripts" / "check_prose.py"
    if not prose_path.is_file():
        raise FileNotFoundError(f"Sibling paper-writing checker not found at {prose_path}")
    spec = importlib.util.spec_from_file_location("paper_writing_check_prose", prose_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load module spec from {prose_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _strip_tex_comment(line):
    return re.sub(r"(?<!\\)%.*", "", line)


def _rel(path, root_dir):
    try:
        return str(path.resolve().relative_to(root_dir.resolve()))
    except ValueError:
        return str(path)


def _finding(severity, category, file_label, line, search, message):
    return {
        "severity": severity,
        "category": category,
        "file": file_label,
        "line": line,
        "search": search.strip()[:120],
        "message": message,
    }


def _resolve_tex_target(raw_target, root_dir, current_dir):
    target = raw_target.strip()
    candidates = []
    for base in (root_dir, current_dir):
        p = base / target
        candidates.append(p)
        if p.suffix == "":
            candidates.append(p.with_suffix(".tex"))
    for cand in candidates:
        if cand.is_file():
            return cand.resolve()
    return None


def expand_tex_tree(root_tex):
    """Recursively expand \\input/\\include from root_tex, guarding cycles."""
    root_tex = root_tex.resolve()
    root_dir = root_tex.parent
    files = []
    file_texts = {}
    expanded_lines = []
    missing_inputs = []
    visited = set()

    def walk(path):
        if path in visited:
            return
        visited.add(path)
        text = path.read_text(encoding="utf-8", errors="replace")
        files.append(path)
        file_texts[path] = text
        for lineno, raw_line in enumerate(text.splitlines(), 1):
            clean = _strip_tex_comment(raw_line)
            expanded_lines.append((path, lineno, raw_line, clean))
            for m in INPUT_CMD.finditer(clean):
                target = m.group(1).strip()
                resolved = _resolve_tex_target(target, root_dir, path.parent)
                if resolved is None:
                    missing_inputs.append((path, lineno, m.group(0), target))
                else:
                    walk(resolved)

    walk(root_tex)
    return files, file_texts, expanded_lines, missing_inputs


def parse_bibtex(text, file_label):
    """Parse BibTeX entries using brace-depth scanning (stdlib only)."""
    entries = []
    i = 0
    n = len(text)
    while i < n:
        at = text.find("@", i)
        if at == -1:
            break
        m = re.match(r"@([A-Za-z]+)\s*([{(])", text[at:])
        if not m:
            i = at + 1
            continue
        etype = m.group(1).lower()
        open_ch = m.group(2)
        close_ch = "}" if open_ch == "{" else ")"
        start_body = at + m.end()
        depth = 1
        j = start_body
        while j < n and depth > 0:
            ch = text[j]
            if ch == open_ch:
                depth += 1
            elif ch == close_ch:
                depth -= 1
            j += 1
        body = text[start_body: j - 1]
        lineno = text.count("\n", 0, at) + 1
        i = j
        if etype in ("comment", "preamble", "string"):
            continue
        comma = body.find(",")
        if comma == -1:
            continue
        key = body[:comma].strip()
        fields = _parse_bib_fields(body[comma + 1:])
        entries.append({
            "type": etype,
            "key": key,
            "fields": fields,
            "file": file_label,
            "line": lineno,
            "search": f"@{m.group(1)}{{{key},",
        })
    return entries


def _parse_bib_fields(body):
    fields = {}
    i = 0
    n = len(body)
    while i < n:
        m = re.match(r"\s*,?\s*([A-Za-z][A-Za-z0-9_-]*)\s*=\s*", body[i:])
        if not m:
            nxt = body.find(",", i)
            if nxt == -1:
                break
            i = nxt + 1
            continue
        name = m.group(1).lower()
        i += m.end()
        if i >= n:
            break
        if body[i] == "{":
            depth = 1
            j = i + 1
            while j < n and depth > 0:
                if body[j] == "{":
                    depth += 1
                elif body[j] == "}":
                    depth -= 1
                j += 1
            val = body[i + 1: j - 1]
            i = j
        elif body[i] == '"':
            j = i + 1
            while j < n:
                if body[j] == '"' and body[j - 1] != "\\":
                    break
                j += 1
            val = body[i + 1: j]
            i = j + 1
        else:
            j = i
            while j < n and body[j] not in ",\r\n":
                j += 1
            val = body[i:j]
            i = j
        fields[name] = " ".join(val.split())
    return fields


def _normalize_title(title):
    return re.sub(r"[^a-z0-9]+", "", title.lower())


def _discover_bib_files(expanded_lines, root_dir, explicit_bibs):
    bib_paths = []
    missing_bibs = []
    if explicit_bibs:
        for raw in explicit_bibs:
            p = Path(raw).resolve()
            if p.is_file():
                bib_paths.append(p)
            else:
                missing_bibs.append((str(p), 1, str(p)))
        return bib_paths, missing_bibs

    seen = set()
    for path, lineno, _, clean in expanded_lines:
        for m in BIB_CMD.finditer(clean):
            for part in m.group(1).split(","):
                name = part.strip()
                if not name:
                    continue
                cand = root_dir / name
                if cand.suffix != ".bib":
                    cand = cand.with_suffix(".bib")
                if cand.is_file():
                    rp = cand.resolve()
                    if rp not in seen:
                        seen.add(rp)
                        bib_paths.append(rp)
                else:
                    missing_bibs.append((_rel(path, root_dir), lineno, m.group(0)))
    return bib_paths, missing_bibs


def _inspect_pdf(pdf_path, blind, findings):
    info = {"path": str(pdf_path), "available": pdf_path.is_file()}
    if not pdf_path.is_file():
        findings.append(_finding("FAIL", "pdf_missing", str(pdf_path), 1, str(pdf_path),
                                 "Supplied --pdf file does not exist."))
        return info
    pdfinfo_bin = shutil.which("pdfinfo")
    if not pdfinfo_bin:
        info["note"] = "pdfinfo not installed; page count and metadata not inspected"
        return info
    proc = subprocess.run([pdfinfo_bin, str(pdf_path)], capture_output=True, text=True, encoding="utf-8", check=False)
    if proc.returncode != 0:
        findings.append(_finding("WARN", "pdf_info_error", str(pdf_path), 1, pdf_path.name,
                                 f"pdfinfo failed: {(proc.stderr or proc.stdout).strip()[:120]}"))
        return info
    meta = {}
    for line in proc.stdout.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    info["pages"] = int(meta["Pages"]) if meta.get("Pages", "").isdigit() else None
    info["page_size"] = meta.get("Page size")
    info["author"] = meta.get("Author", "")
    info["title"] = meta.get("Title", "")
    if blind and info["author"] and not re.match(r"^(?:anonymous(?:\s+authors?)?|none)$", info["author"], re.I):
        findings.append(_finding("FAIL", "blind_pdf_metadata", pdf_path.name, 1, f"Author: {info['author']}",
                                 "PDF Author metadata is non-anonymous under --blind."))
    return info


def check_project(root_tex, venue, pdf_path=None, explicit_bibs=None, spelling="us", blind=False):
    prose_mod = _load_check_prose()
    root_tex = Path(root_tex).resolve()
    root_dir = root_tex.parent
    files, file_texts, expanded_lines, missing_inputs = expand_tex_tree(root_tex)
    findings = []

    for path, lineno, cmd, target in missing_inputs:
        findings.append(_finding("FAIL", "missing_input", _rel(path, root_dir), lineno, cmd,
                                 f"Included TeX file not found: {target}"))

    # Graphics search dirs
    graphics_dirs = [root_dir]
    for _, _, _, clean in expanded_lines:
        for m in GRAPHICSPATH_CMD.finditer(clean):
            for d in re.findall(r"\{([^{}]*)\}", m.group(1)):
                graphics_dirs.append((root_dir / d).resolve())

    # Cross-references, labels, figures, citations, source hygiene
    labels = {}
    refs = []
    figures = []
    cited_keys = {}
    comment_lines = 0

    for path, lineno, raw_line, clean in expanded_lines:
        flabel = _rel(path, root_dir)
        stripped_raw = raw_line.strip()
        if stripped_raw.startswith("%") and re.search(r"[A-Za-z0-9]", stripped_raw.lstrip("%")):
            comment_lines += 1

        for m in LABEL_CMD.finditer(clean):
            key = m.group(1).strip()
            if key in labels:
                findings.append(_finding("FAIL", "duplicate_label", flabel, lineno, m.group(0),
                                         f"Duplicate \\label{{{key}}} (first defined in {labels[key][0]}:{labels[key][1]})."))
            else:
                labels[key] = (flabel, lineno, m.group(0))

        for m in REF_CMD.finditer(clean):
            for part in m.group(1).split(","):
                key = part.strip()
                if key:
                    refs.append((key, flabel, lineno, m.group(0)))

        for m in INCLUDEGRAPHICS_CMD.finditer(clean):
            raw_fig = m.group(1).strip()
            if "#" in raw_fig:
                continue
            found_fig = None
            for gdir in graphics_dirs:
                for ext in IMAGE_EXTS:
                    cand = gdir / (raw_fig + ext if ext and not raw_fig.endswith(ext) else raw_fig)
                    if cand.is_file():
                        found_fig = cand.resolve()
                        break
                if found_fig is not None:
                    break
            if found_fig is None:
                findings.append(_finding("FAIL", "missing_figure", flabel, lineno, m.group(0),
                                         f"Figure file not found: {raw_fig}"))
            elif str(found_fig) not in figures:
                figures.append(str(found_fig))

        for m in CITE_KEYS_CMD.finditer(clean):
            for key in m.group(1).split(","):
                k = key.strip()
                if k and k != "*" and k not in cited_keys:
                    cited_keys[k] = (flabel, lineno, m.group(0))

        for m in AUTHOR_COMMENT_ACTIVE.finditer(clean):
            findings.append(_finding("FAIL", "source_hygiene", flabel, lineno, raw_line,
                                     f"Active draft/author marker left in source: {m.group(0)}"))

        if blind:
            for m in BLIND_URL.finditer(clean):
                if "anonymous.4open.science" not in m.group(0).lower():
                    findings.append(_finding("FAIL", "blind_leak", flabel, lineno, m.group(0),
                                             "Non-anonymous repository URL under --blind."))
            for m in BLIND_ACKS.finditer(clean):
                findings.append(_finding("WARN", "blind_leak", flabel, lineno, raw_line,
                                         "Active Acknowledgments block under --blind; verify anonymization."))

    referenced_keys = set()
    for key, flabel, lineno, cmd in refs:
        referenced_keys.add(key)
        if key not in labels:
            findings.append(_finding("FAIL", "undefined_ref", flabel, lineno, cmd,
                                     f"Undefined reference \\ref{{{key}}} (no matching \\label in project)."))

    for key, (flabel, lineno, cmd) in labels.items():
        if key not in referenced_keys and key.lower().startswith(UNREF_TRACKED_PREFIX):
            findings.append(_finding("WARN", "unreferenced_label", flabel, lineno, cmd,
                                     f"Label \\label{{{key}}} is never referenced in the manuscript."))

    if comment_lines > 0:
        findings.append(_finding("INFO", "tex_comments", _rel(root_tex, root_dir), 1, "%",
                                 f"{comment_lines} non-empty TeX comment line(s) across project; strip before public arXiv upload."))

    # Unused .tex files in project tree
    visited_set = set(files)
    for cand in sorted(root_dir.rglob("*.tex")):
        if any(part in SKIP_DIRS or part.startswith(".") for part in cand.relative_to(root_dir).parts):
            continue
        if cand.resolve() not in visited_set:
            findings.append(_finding("WARN", "unused_tex", _rel(cand, root_dir), 1, cand.name,
                                     "Unused .tex file in project folder (not reached from root TeX)."))

    # Reuse check_prose.py per file (mask preamble before \begin{document} while preserving line numbers)
    prose_venue = "ml-conference" if venue == "ml-conference" else "nature-family"
    for path in files:
        flabel = _rel(path, root_dir)
        text = file_texts[path]
        lines = text.splitlines()
        prose_text = text
        if doc_m := re.search(r"\\begin\{document\}", text):
            preamble_newlines = text[:doc_m.end()].count("\n")
            prose_text = ("\n" * preamble_newlines) + text[doc_m.end():]
        rep = prose_mod.check(prose_text, spelling=spelling, venue=prose_venue)
        for key in PROSE_HARD_FAIL_KEYS:
            for hit in rep[key]:
                ln = hit["line"]
                snippet = lines[ln - 1] if 1 <= ln <= len(lines) else hit.get("match", "")
                findings.append(_finding("FAIL", f"prose_{key}", flabel, ln, snippet,
                                         f"{key}: {hit.get('match') or hit.get('text')}"))
        for hit in rep["review_in_context"]:
            ln = hit["line"]
            snippet = lines[ln - 1] if 1 <= ln <= len(lines) else hit["match"]
            findings.append(_finding("WARN", "prose_context", flabel, ln, snippet, hit["match"]))
        for hit in rep["review_layout"]:
            if venue == "ml-conference" and (
                hit["match"].startswith("lone \\subsection") or "\\subsubsection" in hit["match"]
            ):
                continue
            ln = hit["line"]
            snippet = lines[ln - 1] if 1 <= ln <= len(lines) else hit["match"]
            findings.append(_finding("WARN", "prose_layout", flabel, ln, snippet, hit["match"]))

    # Cross-file ML section hierarchy + venue-specific text diagnostics
    full_clean_lines = [clean for _, _, _, clean in expanded_lines]
    full_clean_text = "\n".join(full_clean_lines)
    if venue == "ml-conference":
        for hit in prose_mod.ml_section_hierarchy_issues(full_clean_text):
            idx = hit["line"] - 1
            if 0 <= idx < len(expanded_lines):
                p, ln, raw_line, _ = expanded_lines[idx]
                findings.append(_finding("WARN", "ml_section_hierarchy", _rel(p, root_dir), ln, raw_line, hit["match"]))
        for p, ln, raw_line, clean in expanded_lines:
            for m in SENTENCE_START_CITEP.finditer(clean):
                findings.append(_finding("WARN", "citet_candidate", _rel(p, root_dir), ln, raw_line,
                                         f"Sentence-start {m.group(0)}; verify whether \\citet is required."))

    # BibTeX audit
    bib_paths, missing_bibs = _discover_bib_files(expanded_lines, root_dir, explicit_bibs)
    for flabel, lineno, cmd in missing_bibs:
        findings.append(_finding("FAIL", "missing_bib", flabel, lineno, cmd, "Referenced .bib file not found."))

    bib_entries = []
    bib_by_key = {}
    bib_by_title = {}
    arxiv_count = 0
    for bpath in bib_paths:
        blabel = _rel(bpath, root_dir)
        btext = bpath.read_text(encoding="utf-8", errors="replace")
        for entry in parse_bibtex(btext, blabel):
            bib_entries.append(entry)
            key = entry["key"]
            if key in bib_by_key:
                findings.append(_finding("FAIL", "bib_duplicate_key", blabel, entry["line"], entry["search"],
                                         f"Duplicate BibTeX key '{key}' (first in {bib_by_key[key]['file']}:{bib_by_key[key]['line']})."))
            else:
                bib_by_key[key] = entry
            title = entry["fields"].get("title", "")
            norm = _normalize_title(title)
            if norm:
                if norm in bib_by_title and bib_by_title[norm]["key"] != key:
                    prev = bib_by_title[norm]
                    findings.append(_finding("FAIL", "bib_duplicate_title", blabel, entry["line"], title or entry["search"],
                                             f"Duplicate BibTeX title with key '{prev['key']}' ({prev['file']}:{prev['line']})."))
                else:
                    bib_by_title[norm] = entry

            journal = entry["fields"].get("journal", "")
            booktitle = entry["fields"].get("booktitle", "")
            eprint = entry["fields"].get("eprint", "")
            archive = entry["fields"].get("archiveprefix", "")
            is_arxiv = bool(
                re.search(r"\barxiv\b", f"{journal} {booktitle} {archive}", re.I)
                or (eprint and not booktitle and (not journal or "arxiv" in journal.lower()))
            )
            if is_arxiv:
                arxiv_count += 1
                if key in cited_keys:
                    findings.append(_finding("WARN", "bib_arxiv_preprint", blabel, entry["line"], entry["search"],
                                             f"Cited arXiv entry '{key}'; verify in reference-verification whether a published version exists."))
            if venue == "ml-conference":
                if VERBOSE_ML_CONF.search(booktitle or journal):
                    findings.append(_finding("WARN", "bib_conference_abbr", blabel, entry["line"], booktitle or journal,
                                             f"Entry '{key}' uses full conference name; prefer consistent 4-letter ML conference abbreviation."))
                if entry["type"] == "inproceedings" and ("pages" in entry["fields"] or "volume" in entry["fields"]):
                    findings.append(_finding("INFO", "bib_noise_fields", blabel, entry["line"], entry["search"],
                                             f"Entry '{key}' includes pages/volume; drop if matching clean ML conference BibTeX style."))
            else:
                if entry["type"] == "article" and not is_arxiv and (
                    "volume" not in entry["fields"] or ("pages" not in entry["fields"] and "doi" not in entry["fields"])
                ):
                    findings.append(_finding("WARN", "bib_journal_fields", blabel, entry["line"], entry["search"],
                                             f"Journal @article '{key}' is missing volume or pages/DOI."))

    if bib_paths:
        for key, (flabel, lineno, cmd) in cited_keys.items():
            if key not in bib_by_key:
                findings.append(_finding("FAIL", "missing_bib_key", flabel, lineno, cmd,
                                         f"Cited key '{key}' not found in referenced .bib files."))

    # Journal diagnostics
    journal_stats = {}
    if venue == "journal":
        missing_decls = [name for name, pat in JOURNAL_DECLARATIONS if not pat.search(full_clean_text)]
        for name in missing_decls:
            findings.append(_finding("WARN", "journal_declaration", _rel(root_tex, root_dir), 1, root_tex.name,
                                     f"No '{name}' statement detected; verify whether the target journal requires it."))
        if NUMBERED_JOURNAL_HINT.search(full_clean_text):
            for p, ln, raw_line, clean in expanded_lines:
                if m := re.search(r"\\cite[pt]\*?(?:\[[^\]]*\])*\{[^}\n]+\}", clean):
                    findings.append(_finding("WARN", "journal_citation_style", _rel(p, root_dir), ln, raw_line,
                                             f"Author-year command {m.group(0)} in numbered-citation journal template."))
        main_cut = re.split(r"\\(?:section\*?\{Methods\}|appendix\b|bibliography\{)", full_clean_text, maxsplit=1)[0]
        plain_main = re.sub(r"\\[A-Za-z]+\*?(?:\[[^\]]*\])?(?:\{[^{}]*\})?", " ", main_cut)
        journal_stats = {
            "estimated_main_words": len(re.findall(r"\b[A-Za-z][A-Za-z0-9'-]*\b", plain_main)),
            "unique_cited_keys": len(cited_keys),
            "extended_data_refs": sorted(set(EXTENDED_DATA_REF.findall(full_clean_text))),
            "supplementary_refs": sorted(set(SI_REF.findall(full_clean_text))),
        }

    pdf_info = _inspect_pdf(Path(pdf_path), blind, findings) if pdf_path else {"available": False}

    counts = {sev: sum(1 for f in findings if f["severity"] == sev) for sev in ("FAIL", "WARN", "INFO")}
    return {
        "root_tex": str(root_tex),
        "venue": venue,
        "blind": blind,
        "tex_files": [_rel(p, root_dir) for p in files],
        "bib_files": [_rel(p, root_dir) for p in bib_paths],
        "figures": figures,
        "stats": {
            "tex_file_count": len(files),
            "bib_entry_count": len(bib_entries),
            "unique_cited_keys": len(cited_keys),
            "arxiv_entries": arxiv_count,
            "comment_lines": comment_lines,
            **journal_stats,
        },
        "pdf": pdf_info,
        "counts": counts,
        "findings": findings,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root_tex", type=Path, help="main .tex file containing \\begin{document}")
    ap.add_argument("--venue", choices=("journal", "ml-conference"), required=True)
    ap.add_argument("--pdf", type=Path, help="compiled PDF for page-count and metadata checks")
    ap.add_argument("--bib", action="append", help="explicit .bib file(s); overrides auto-discovery")
    ap.add_argument("--spelling", choices=("us", "uk"), default="us")
    ap.add_argument("--blind", action="store_true", help="enable double-blind anonymization checks")
    ap.add_argument("--json", action="store_true", help="emit JSON report")
    args = ap.parse_args()

    try:
        report = check_project(
            args.root_tex,
            venue=args.venue,
            pdf_path=args.pdf,
            explicit_bibs=args.bib,
            spelling=args.spelling,
            blind=args.blind,
        )
    except (OSError, UnicodeError, FileNotFoundError, ImportError) as exc:
        ap.error(str(exc))

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=1))
    else:
        c = report["counts"]
        print(f"== {report['root_tex']} ({report['venue']}) ==")
        print(f"FAIL: {c['FAIL']} | WARN: {c['WARN']} | INFO: {c['INFO']}")
        print(f"TeX files: {len(report['tex_files'])} | Bib entries: {report['stats']['bib_entry_count']} | Figures: {len(report['figures'])}")
        for item in report["findings"]:
            print(f"[{item['severity']}] {item['category']} ({item['file']}:{item['line']}): {item['message']}")
            print(f"  Search: \"{item['search']}\"")

    sys.exit(1 if report["counts"]["FAIL"] > 0 else 0)


if __name__ == "__main__":
    main()
