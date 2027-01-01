"""Report differences in numeric text and author-specified literal phrases."""

import argparse
import re
from collections import Counter
from pathlib import Path

NUMBER_RE = re.compile(r"[0-9]+(?:[.,][0-9]+)*")


def diff_anchors(source_text, candidate_text, protect_phrases=None):
    """Return (numeric_diffs, phrase_diffs, missing_in_source) between two texts."""
    before = Counter(NUMBER_RE.findall(source_text))
    after = Counter(NUMBER_RE.findall(candidate_text))
    num_diffs = [
        {"token": token, "source": before[token], "candidate": after[token]}
        for token in sorted(before.keys() | after.keys())
        if before[token] != after[token]
    ]
    phrase_diffs = []
    missing_in_source = []
    for phrase in dict.fromkeys(protect_phrases or []):
        if not phrase.strip():
            continue
        old = source_text.count(phrase)
        new = candidate_text.count(phrase)
        if old == 0:
            missing_in_source.append(phrase)
        elif old != new:
            phrase_diffs.append({"phrase": phrase, "source": old, "candidate": new})
    return num_diffs, phrase_diffs, missing_in_source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("revision", type=Path)
    parser.add_argument("--protect", action="append", default=[], metavar="PHRASE")
    args = parser.parse_args()
    source, revision = (path.read_text(encoding="utf-8") for path in (args.source, args.revision))
    for phrase in dict.fromkeys(args.protect):
        if not phrase.strip():
            parser.error(f"protected phrase must occur in the source: {phrase!r}")
    num_diffs, phrase_diffs, missing = diff_anchors(source, revision, args.protect)
    if missing:
        parser.error(f"protected phrase must occur in the source: {missing[0]!r}")
    differences = [(d["token"], d["source"], d["candidate"]) for d in num_diffs] + [
        (d["phrase"], d["source"], d["candidate"]) for d in phrase_diffs
    ]
    for value, old, new in differences:
        print(f"{value!r}: {old} -> {new}")
    if not differences:
        print("Numeric and protected phrase counts match.")
    return int(bool(differences))


if __name__ == "__main__":
    raise SystemExit(main())
