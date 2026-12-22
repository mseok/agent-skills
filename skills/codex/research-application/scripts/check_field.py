"""Check the exact plain text intended for one application field."""
import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("field", type=Path, help="UTF-8 field text without review notes")
    parser.add_argument("--unit", choices=("words", "characters"), default="words")
    parser.add_argument("--maximum", type=int, help="hard maximum stated by the form")
    args = parser.parse_args()
    if args.maximum is not None and args.maximum < 0:
        parser.error("the maximum must be zero or greater")

    text = args.field.read_text(encoding="utf-8")
    words = len(text.split())
    characters = len(text)
    measured = words if args.unit == "words" else characters
    over = 0 if args.maximum is None else max(0, measured - args.maximum)
    print(json.dumps({
        "words": words,
        "characters": characters,
        "em_dashes": text.count(chr(0x2014)),
        "unit": args.unit,
        "maximum": args.maximum,
        "over_maximum": over,
    }))
    return int(over > 0)


if __name__ == "__main__":
    raise SystemExit(main())
