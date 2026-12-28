#!/usr/bin/env python3
"""Recompute a results table from the raw per-item files, as an approved spec says, and refuse a table that differs.

usage: check_results.py SPEC.json --approved SHA256      exit 0 only when every line of the spec was checked

The spec is the part a person reads and approves. Paths are relative to it and written plainly (no "..").
  population     {"file": one item id per line, "count": how many, "sha256": of the sorted ids joined by newlines}
  disjoint_from  files, one item id per line, whose ids must not occur in the population
  runs           raw file per run (.csv or .jsonl), with {method} and {seed} in its path
  methods, seeds which runs are used: every method with every seed
  excluded       {"METHOD/SEED": reason} for run files that exist and are not used
  row_key        columns that identify a row, the item column among them; repeated: "last" (a later row counts) or "error"
  item, value    column names. weight (optional) makes a run's score sum(value)/sum(weight), else it is the mean.
                 An item weighs the same in every run
  pick           (optional) {"highest": column, "ties": [columns, lowest first]}, all numeric: the one row scored per item
  missing        raw value of an item without a row, "weight" for its weight, or "error"
  success_below  (optional) turns every raw value, a missing item's too, into 1 when below this and 0 otherwise
  settings       {"file": JSON path per run, "require": {"dotted.key": value}}, or {}
  table          JSON file {method: number}, the mean over seeds; decimals: places it is rounded to
  better         "lower" or "higher"; claims: [{"winner", "loser", "by_more_than"}], 0 or more, relative to the loser's score
"""
import argparse, collections, csv, decimal, hashlib, io, json, math, os, pathlib, re, sys, unicodedata

FIELDS = set("population disjoint_from runs methods seeds excluded item value row_key repeated missing settings table decimals better claims".split())
OPTIONAL = {"weight", "success_below", "pick"}
ABSENT = object()
csv.field_size_limit(2**31 - 1)

class Bad(Exception): pass
def need(ok, why):
    if not ok: raise Bad(why)
def exactly(d, keys, where): need(isinstance(d, dict) and set(d) == set(keys), f"{where} must have exactly {sorted(keys)}")
def number(x, where):
    try: v = float(x)
    except (TypeError, ValueError): v = math.nan
    need(not isinstance(x, bool) and math.isfinite(v), f"{where}: {x!r} is not a number"); return v
def fold(x):
    """The same for two spellings of one id or number: "a " and "A", 1 and "1.0"."""
    t = unicodedata.normalize("NFC", str(x)).strip()
    if "_" in t: return t.casefold()                    # Decimal would drop the underscores
    try: d = decimal.Decimal(t); return d if d.is_finite() else t.casefold()
    except decimal.InvalidOperation: return t.casefold()
def once(pairs):
    need(len(dict(pairs)) == len(pairs), f"a JSON object repeats a key: {[k for k, _ in pairs]}"); return dict(pairs)
def read_json(text): return json.loads(text, object_pairs_hook=once)
def read(path): need(path.is_file(), f"no file {path.name}"); return path.read_bytes().decode("utf-8-sig")
def ids(path):
    out = [l.strip() for l in read(path).splitlines() if l.strip()]; need(out, f"{path.name} is empty"); return out

def rows(path):
    if path.suffix == ".jsonl": return [read_json(l) for l in read(path).split("\n") if l.strip()]
    try: lines = [r for r in csv.reader(io.StringIO(read(path), newline=""), strict=True) if r]
    except csv.Error as e: raise Bad(f"{path.name} is not well-formed: {e}")
    need(lines, f"{path.name} is empty"); head = lines[0]
    need(len(head) == len(set(head)), f"{path.name}: a column name is repeated")
    for r in lines: need(len(r) == len(head), f"{path.name}: a line has {len(r)} fields, the header {len(head)}: {r}")
    return [dict(zip(head, r)) for r in lines[1:]]

def check_settings(s, root, name, path):
    conf = read_json(read(root/path))
    for key, want in s["settings"]["require"].items():
        got = conf
        for part in key.split("."): got = got.get(part, ABSENT) if isinstance(got, dict) else ABSENT
        need(got is not ABSENT and got == want and isinstance(got, bool) == isinstance(want, bool), f"{name}: setting {key} is {'absent' if got is ABSENT else repr(got)}, the spec says {want!r}")

def score_rows(s, pop, name, path):
    """{item: (raw value, weight)} for the items that have a row."""
    members, near = set(pop), {fold(i): i for i in pop}; last, spelled = {}, {}
    for r in rows(path):
        for c in {s["item"], s["value"], *s["row_key"]}: need(c in r, f"{name}: a row has no column {c}")
        i = str(r[s["item"]])
        if i not in members: need(fold(i) not in near, f"{name}: item {i!r} is written {near.get(fold(i))!r} in the population"); continue
        rest = [r[c] for c in s["row_key"] if c != s["item"]]; k = (i, *map(fold, rest)); text = tuple(map(str, rest))
        need(spelled.setdefault(k, text) == text, f"{name}: the row {i} {text} is also written {spelled[k]}")
        need(s["repeated"] == "last" or k not in last, f"{name}: the row {i} {text} is repeated"); last[k] = r
    by = collections.defaultdict(list)
    for (i, *_), r in last.items(): by[i].append(r)
    out = {}
    for i, got in by.items():
        if "pick" in s:
            rank = lambda r: [-number(r.get(s["pick"]["highest"]), f"{name} {i}")] + [number(r.get(c), f"{name} {i}") for c in s["pick"]["ties"]]
            got = sorted(got, key=rank); need(len(got) == 1 or rank(got[0]) != rank(got[1]), f"{name}: item {i} has a tie the spec does not settle")
        else: need(len(got) == 1, f"{name}: item {i} has {len(got)} rows and the spec does not say which counts")
        w = number(got[0].get(s["weight"]), f"{name} {i}") if "weight" in s else 1.0; need(w >= 0, f"{name}: item {i} has a negative weight")
        out[i] = number(got[0][s["value"]], f"{name} {i}"), w
    return out

def files_under(root):
    """Relative paths, through linked folders too: a run must not go unseen because it is stored elsewhere."""
    out = set()
    for folder, inner, names in os.walk(root, followlinks=True):
        here = pathlib.Path(folder); up = {p.resolve() for p in (here, *here.parents)}
        inner[:] = [d for d in inner if (here/d).resolve() not in up]; out |= {(here/n).relative_to(root).as_posix() for n in names}
    return out

def find_runs(s, root):
    """{(method, seed): path}, after making sure that no other run file is there unmentioned."""
    for t in [s["runs"], *([s["settings"]["file"]] if s["settings"] else [])]:
        need(pathlib.PurePosixPath(t).as_posix() == t and ".." not in t.split("/") and not t.startswith("/") and not re.search(r"[{}]", re.sub(r"\{(method|seed)\}", "", t)), f"write the path {t} plainly, with {{method}} and {{seed}} only")
    need("{method}" in s["runs"] and "{seed}" in s["runs"], "the runs path must contain {method} and {seed}, or runs of other seeds go unseen")
    path = lambda m, x: s["runs"].format(method=m, seed=x); used = {(m, x): path(m, x) for m in s["methods"] for x in s["seeds"]}
    need(len(set(used.values())) == len(s["methods"]) * len(s["seeds"]), "two runs would read the same file")
    for k, why in s["excluded"].items(): need("/" in k and isinstance(why, str) and why.strip(), f"excluded run {k} needs a reason")
    skip = {path(*k.rsplit("/", 1)) for k in s["excluded"]}; need(not skip & set(used.values()), "a run is both used and excluded")
    files = files_under(root); like = re.compile(re.sub(r"\\\{(method|seed)\\\}", ".+", re.escape(s["runs"])))
    seen = {f for f in files if like.fullmatch(f)}; lost = sorted(set(used.values()) - seen); more = sorted(seen - set(used.values()) - skip)
    need(not lost, f"no run file {lost}"); need(not more, f"run files {more} exist, are not used, and the spec gives no reason")
    need(len({(root/f).resolve() for f in used.values()}) == len(used), "two runs are links to the same file")
    folders = {f.rpartition("/")[0] for f in seen}; return used, sorted(f for f in files - seen if f.rpartition("/")[0] in folders)

def check(spec_path, approved):
    raw = spec_path.read_bytes(); sha = hashlib.sha256(raw).hexdigest(); need(approved == sha, f"the spec is not the approved one (now {sha})")
    s = read_json(raw); root = spec_path.resolve().parent
    need(FIELDS <= set(s) <= FIELDS | OPTIONAL, f"spec fields missing {sorted(FIELDS - set(s))}, unknown {sorted(set(s) - FIELDS - OPTIONAL)}")
    exactly(s["population"], ["file", "count", "sha256"], "population")
    if s["settings"]: exactly(s["settings"], ["file", "require"], "settings")
    if "pick" in s: exactly(s["pick"], ["highest", "ties"], "pick")
    for c in s["claims"]: exactly(c, ["winner", "loser", "by_more_than"], "a claim"); need({c["winner"], c["loser"]} <= set(s["methods"]), "a claim names a method that is not in the table")
    need(s["methods"] and s["seeds"] and s["better"] in ("lower", "higher") and s["repeated"] in ("last", "error") and s["item"] in s["row_key"], "methods, seeds, better, repeated or row_key is not as documented")
    need(s["missing"] != "weight" or "weight" in s, "missing is \"weight\" and there is no weight column")

    # every declared path is read relative to the spec and may not climb out of its folder
    def here(path, what):
        text = str(path)
        need(pathlib.PurePosixPath(text).as_posix() == text and not text.startswith("/") and ".." not in text.split("/"),
             f"write {what} as a path beside the spec, plainly and without \"..\": {text!r}")
        return root/text
    for nm, pth in [("the population", s["population"]["file"]), ("the table", s["table"])] + [(f"disjoint_from {o!r}", o) for o in s["disjoint_from"]]:
        here(pth, nm)
    pop = ids(here(s["population"]["file"], "the population")); need(len(pop) == len(set(pop)), "the population lists an item twice")
    print_ = hashlib.sha256("\n".join(sorted(pop)).encode()).hexdigest()
    need((len(pop), print_) == (s["population"]["count"], s["population"]["sha256"]), f"the population is not the approved one: now {len(pop)} items, sha256 {print_}")
    need(type(s["decimals"]) is int and s["decimals"] >= 0, "decimals must be 0 or more")
    for other in s["disjoint_from"]:
        theirs = ids(here(other, f"disjoint_from {other!r}")); table_like = lambda x: any(re.search(r"[,\t{]", i) for i in x); need(table_like(pop) or not table_like(theirs), f"{other} is not a list with one id per line")
        both = {fold(i) for i in pop} & {fold(i) for i in theirs}; need(not both, f"{len(both)} items of the population are also in {other}, e.g. {next(iter(both), '')}")

    used, beside = find_runs(s, root); runs = {}
    for (m, x), path in used.items():
        if s["settings"]: check_settings(s, root, f"{m}/{x}", s["settings"]["file"].format(method=m, seed=x))
        runs[m, x] = score_rows(s, pop, f"{m}/{x}", root/path)
    weight = {}
    for (m, x), got in runs.items():
        for i, (_, w) in got.items(): need(weight.setdefault(i, w) == w, f"{m}/{x}: item {i} weighs {w}, in another run {weight[i]}")

    score, gaps = {}, {}
    for m in s["methods"]:
        per = []
        for x in s["seeds"]:
            got = runs[m, x]; lost = [i for i in pop if i not in got]; values = [v for v, _ in got.values()]
            need(not lost or s["missing"] != "error", f"{m}/{x}: {len(lost)} items have no row, e.g. {lost[:1]}")
            for i in lost:
                need("weight" not in s or i in weight, f"item {i} has no row in any run, so its weight is unknown")
                values.append(weight[i] if s["missing"] == "weight" else number(s["missing"], "missing"))
            if lost: gaps[f"{m}/{x}"] = len(lost)
            if "success_below" in s: values = [float(v < number(s["success_below"], "success_below")) for v in values]
            total = math.fsum(weight.get(i, 1.0) for i in pop); need(total > 0, "the weights add up to nothing"); per.append(math.fsum(values) / total)
        score[m] = math.fsum(per) / len(per)

    table = read_json(read(here(s["table"], "the table"))); exactly(table, s["methods"], "the table")
    for m in s["methods"]:
        t = number(table[m], f"table {m}"); need(abs(round(t, s["decimals"]) - t) < 1e-12, f"the table says {m} = {table[m]}, which is not rounded to {s['decimals']} places")
        need(abs(number(table[m], f"table {m}") - score[m]) <= .5 * 10 ** -s["decimals"] + 1e-12, f"the table says {m} = {table[m]}, the raw files give {score[m]:.6f}")
    for c in s["claims"]:
        need(number(c["by_more_than"], "by_more_than") >= 0, "by_more_than must be 0 or more")
        a, b = score[c["winner"]], score[c["loser"]]; d = b - a if s["better"] == "lower" else a - b; d = 0.0 if abs(d) < 1e-12 else d
        gain = d / abs(b) if b else math.copysign(math.inf, d) if d else 0.0
        need(gain > number(c["by_more_than"], "by_more_than") + 1e-12, f"claim fails: {c['winner']} is better than {c['loser']} by {gain:.1%}, not by more than {c['by_more_than']:.1%}")
    same = collections.defaultdict(list)
    for (m, x), f in used.items(): same[hashlib.sha256((root/f).read_bytes()).digest()].append(f"{m}/{x}")
    return {"status": "ok", "spec_sha256": sha, "items": len(pop), "scores": score, "missing_items": gaps, "excluded": s["excluded"], "other_files_beside_the_runs": beside, "runs_with_identical_files": [v for v in same.values() if len(v) > 1],
            "trusted_not_checked": ["the values in the raw files and the evaluator that wrote them", "that the settings files describe what was run", "that the spec asks the right question"]}

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("spec", type=pathlib.Path); p.add_argument("--approved", required=True, help="the sha256 of the spec a person approved"); a = p.parse_args()
    try: out = check(a.spec, a.approved)
    except Bad as e: out = {"status": "fail", "error": str(e)}
    except Exception as e: out = {"status": "fail", "error": f"could not check: {type(e).__name__}: {e}"}
    print(json.dumps(out, ensure_ascii=False, indent=2)); return out["status"] != "ok"
if __name__ == "__main__": sys.exit(main())
