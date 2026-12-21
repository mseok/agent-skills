"""Report differences in numeric text and author-specified literal phrases."""

import argparse
import re
from collections import Counter
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("revision", type=Path)
    parser.add_argument("--protect", action="append", default=[], metavar="PHRASE")
    args = parser.parse_args()
    source, revision = (path.read_text(encoding="utf-8") for path in (args.source, args.revision))
    number = re.compile(r"[0-9]+(?:[.,][0-9]+)*")
    before, after = (Counter(number.findall(text)) for text in (source, revision))
    differences = []
    for token in sorted(before.keys() | after.keys()):
        if before[token] != after[token]:
            differences.append((token, before[token], after[token]))
    for phrase in dict.fromkeys(args.protect):
        if not phrase.strip() or phrase not in source:
            parser.error(f"protected phrase must occur in the source: {phrase!r}")
        old, new = source.count(phrase), revision.count(phrase)
        if old != new:
            differences.append((phrase, old, new))
    for value, old, new in differences:
        print(f"{value!r}: {old} -> {new}")
    if not differences:
        print("Numeric and protected phrase counts match.")
    return int(bool(differences))


if __name__ == "__main__":
    raise SystemExit(main())
