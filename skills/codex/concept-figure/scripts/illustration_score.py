"""Compute a reader's paired illustration index. See references/illustration.md."""
import argparse
import json
from pathlib import Path

WEIGHTS = dict(message=20, mechanism=20, continuity=15, hierarchy=15,
               evidence=10, encoding=10, lettering=5, finish=5)
ART = dict.fromkeys(("composition", "character", "palette", "layers", "rhythm"), 20)
SCIENCE = dict.fromkeys(("conclusion", "coverage", "structure", "quantities", "uncertainty"), 20)
VERSION = "paired-illustration-v1"
FIELDS = ("task", "anchor", "candidate", "reader", "first_read", "next_edit")


def score(review, *, art=False, science=False):
    if art and science:
        raise ValueError("Assess art and science separately")
    weights = SCIENCE if science else ART if art else WEIGHTS
    for key in FIELDS:
        if not isinstance(review.get(key), str) or not review[key].strip():
            raise ValueError(f"missing {key}")
    if review.get("status") not in ("draft", "inspected"):
        raise ValueError("status must be draft or inspected")
    if review.get("blockers") != []:
        raise ValueError("Resolve or explicitly check blockers before scoring")
    ratings = review.get("ratings")
    if not isinstance(ratings, dict) or set(ratings) != set(weights):
        raise ValueError(f"expected ratings for {', '.join(weights)}")
    points = {}
    for key, weight in weights.items():
        item = ratings[key]
        if not isinstance(item, list) or len(item) != 2:
            raise ValueError(f"{key} requires [grade, observation]")
        grade, note = item
        if type(grade) is not int or not 0 <= grade <= 4 or not isinstance(note, str) or not note.strip():
            raise ValueError(f"{key} requires integer 0..4 and a concrete observation")
        points[key] = weight * grade / 4
    gaps = {key: weights[key] - pts for key, pts in points.items() if pts < weights[key]}
    return dict(review, version="science-v1" if science else "art-v1" if art else VERSION, index=sum(points.values()),
                losses=dict(sorted(gaps.items(), key=lambda pair: -pair[1])))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("review", type=Path, nargs="?")
    ap.add_argument("--ledger", type=Path)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--science", action="store_true", help="Rate fidelity to the scientific source")
    mode.add_argument("--art", action="store_true", help="Rate visual appeal separately from communication")
    args = ap.parse_args()
    weights = SCIENCE if args.science else ART if args.art else WEIGHTS
    if not args.review:
        print(json.dumps(dict(dict.fromkeys(FIELDS, ""), status="draft", blockers=["unverified"],
                              ratings={k: [None, ""] for k in weights}), indent=2))
        return
    try:
        result = score(json.loads(args.review.read_text(encoding="utf-8")), art=args.art, science=args.science)
    except (ValueError, AttributeError) as error:
        ap.error(str(error))
    print(f"{result['version']} {result['status']}  {result['candidate']}  {result['index']:g}  (anchor 100: {result['anchor']})")
    for key, loss in result["losses"].items():
        print(f"  -{loss:g} {key}: {result['ratings'][key][1]}")
    if args.ledger:
        with args.ledger.open("a", encoding="utf-8") as f:
            f.write(json.dumps(result, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
