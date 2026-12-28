#!/usr/bin/env python3
"""Ways past earlier versions of check_results.py, found by two independent reviewers, and honest projects they refused."""
import hashlib, json, pathlib, tempfile, unittest
from check_results import Bad, check
def pinned(f, ids):
    """How the spec pins a list of ids: the file, how many, and the hash of the sorted lines."""
    return {"file": f, "count": len(ids), "sha256": hashlib.sha256("\n".join(sorted(ids)).encode()).hexdigest()}

def E(*v): return [{"item": i, "err": e} for i, e in zip("ab", v)]
def K(i, sample, conf, err): return {"item": i, "sample": sample, "conf": conf, "err": err}
def W(*v): return [{"item": i, "err": e, "w": w} for i, (e, w) in zip("ab", v)]
OK = {("base", 1): E(2, 2), ("ours", 1): E(1, 1)}; T = {"base": 2, "ours": 1}
PICK = {"pick": {"highest": "conf", "ties": ["sample"]}, "row_key": ["item", "sample"]}
def run(runs=OK, table=T, after=None, pop="a\nb", ext="csv", conf=None, append="", **spec):
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t); s = {"population": pinned("pop.txt", [x.strip() for x in pop.lstrip("\ufeff").split("\n")]), "disjoint_from": [], "runs": "runs/{method}_s{seed}." + ext, "methods": list(table) if isinstance(table, dict) else ["base", "ours"], "seeds": [1], "excluded": {},
            "item": "item", "value": "err", "row_key": ["item"], "repeated": "error", "missing": "error", "settings": {}, "table": "table.json", "decimals": 4, "better": "lower", "claims": [], **spec}
        layout = s["runs"] if s["runs"].startswith("runs/") and ":" not in s["runs"] else "runs/{method}_s{seed}." + ext
        for (m, x), rows in runs.items():
            f = d/layout.format(method=m, seed=x); f.parent.mkdir(parents=True, exist_ok=True); cols = list(rows[0])
            f.write_text("\n".join(map(json.dumps, rows)) if ext == "jsonl" else "\n".join([",".join(cols)] + [",".join(str(r[c]) for c in cols) for r in rows]))
        (d/"pop.txt").write_text(pop); (d/"conf.json").write_text(json.dumps(conf or {})); (d/"table.json").write_text(table if isinstance(table, str) else json.dumps(table)); (d/"spec.json").write_text(json.dumps(s)[:-1] + append + "}")
        if after: after(d)
        try: check(d/"spec.json", hashlib.sha256((d/"spec.json").read_bytes()).hexdigest()); return None
        except Bad as e: return str(e)
def put(name, text): return lambda d: (d/name).write_text(text)
WIN = [{"winner": "ours", "loser": "base", "by_more_than": 0}]; X4 = {**OK, ("ours", 4): E(99, 99)}
def link(d): (d/"runs").rename(d/"real"); (d/"runs").symlink_to("real", target_is_directory=True)

STOP = {"id with a space or other case": dict(runs={**OK, ("ours", 1): [{"item": "a ", "err": 9}, {"item": "B", "err": 9}]}, table={"base": 2, "ours": 0}, missing=0),
 "id 1.0 for 1": dict(runs={("base", 1): [{"item": 1, "err": 2}], ("ours", 1): [{"item": 1.0, "err": 9}]}, table={"base": 2, "ours": 0}, missing=0, pop="1", ext="jsonl"),
 **{f"row key {t!r} for 1": dict(runs={("ours", 1): [K("a", "1", .9, 0), K("a", t, .5, 9), K("b", 1, .5, 1)]}, table={"ours": .5}, repeated="last", **PICK) for t in ("1.0", "01", " 1")},
 "unsettled tie": dict(runs={("ours", 1): [K("a", 1, .5, 0), K("a", 2, .5, 9), K("b", 1, .5, 1)]}, table={"ours": .5}, pick={"highest": "conf", "ties": []}, row_key=["item", "sample"]),
 "row_key without the item": dict(runs={("ours", 1): [K("a", 1, .5, 9), K("b", 1, .5, 0)]}, table={"ours": 0}, repeated="last", missing=0, pick=PICK["pick"], row_key=["sample"]),
 "unlisted run": dict(runs=X4), **{f"unlisted run, runs = {r}": dict(runs=X4, runs_=r) for r in ("./runs/{method}_s{seed}.csv", "runs//{method}_s{seed}.csv", "runs/{method}_s{seed:02d}.csv", "runs/../runs/{method}_s{seed}.csv")},
 "unlisted run behind a link": dict(runs=X4, after=link), **{f"excluded for {v!r}": dict(runs=X4, excluded={"ours/4": v}) for v in (None, False, [], " ")}, "one file as two seeds": dict(seeds=[1, "1"]),
 "claims given twice": dict(runs={**OK, ("ours", 1): E(3, 3)}, table={"base": 2, "ours": 3}, claims=WIN, append=', "claims": []'), "table key twice": dict(table='{"ours": 0.1, "base": 2, "ours": 1}'), "row key twice": dict(ext="jsonl", after=put("runs/ours_s1.jsonl", '{"item":"a","err":9,"err":1}\n{"item":"b","err":1}')),
 "exact tie as a win": dict(runs={(m, i+1): E(v, v) for m, q in (("base", [.2]*3), ("ours", [.1, .2, .3])) for i, v in enumerate(q)}, table={"base": .2, "ours": .2}, seeds=[1, 2, 3], claims=WIN),
 "claim field that is not checked": dict(claims=[{**WIN[0], "p_below": .05}]), "pick field that is not checked": dict(runs={("ours", 1): [K("a", 1, 1, 1), K("b", 1, 1, 1)]}, table={"ours": 1}, pick={"highest": "conf", "ties": [], "among": "converged"}), "settings field that is not checked": dict(settings={"file": "conf.json", "require": {}, "forbid": {"debug": True}}),
 "required null, key absent": dict(settings={"file": "conf.json", "require": {"decode.max": None}}, conf={"decode": {}}), "missing item above a success rate of 1": dict(runs={("ours", 1): E(1)}, table={"ours": 5}, missing=9, success_below=5),
 "population edited": dict(runs={("base", 1): E(2, 2), ("ours", 1): E(99, 99)}, table={"base": 2, "ours": 99}, after=put("pop.txt", "b")), "training id in other case": dict(disjoint_from=["train.txt"], after=put("train.txt", "A")), "comma inside a number": dict(after=put("runs/ours_s1.csv", "item,err\na,1,000\nb,1")), "column twice": dict(after=put("runs/ours_s1.csv", "item,err,err\na,9,1\nb,9,1")),
 "negative weight": dict(runs={("ours", 1): W((1, 10), (1, -6))}, table={"ours": .5}, weight="w"), "nan": dict(runs={("ours", 1): E("nan", 1)}, table={"ours": 1}), "nan table": dict(table='{"base": 2, "ours": NaN}'), "nan margin": dict(claims=[{**WIN[0], "by_more_than": float("nan")}]), "last digit": dict(table={"base": 2, "ours": 1.0001})}
def bad_link(d): (d/"store").mkdir(); (d/"store/ours_s4.csv").write_text("item,err\na,99\nb,99"); (d/"runs/old").symlink_to(d/"store", target_is_directory=True)
def twin(d): (d/"runs/ours_s2.csv").unlink(); (d/"runs/ours_s2.csv").symlink_to("ours_s1.csv")
TWO = {(m, x): E(v, v) for m, v in (("base", 2), ("ours", 1)) for x in (1, 2)}
STOP |= {"training list is a csv": dict(disjoint_from=["train.csv"], after=put("train.csv", "id,label\na,1")), "training list is jsonl": dict(disjoint_from=["t.jsonl"], after=put("t.jsonl", '{"item":"a"}')), "bad run in a linked folder": dict(runs_="runs/{method}_s{seed}.csv", after=bad_link), "two seeds, one linked file": dict(runs=TWO, seeds=[1, 2], after=twin),
 "path without the seed": dict(runs_="runs/{method}.csv"), "unclosed quote": dict(repeated="last", after=put("runs/ours_s1.csv", 'item,err,note\na,1,\nb,1,"first try\na,99,rerun\nb,99,rerun\n')), "accent written another way": dict(runs={("ours", 1): [{"item": "cafe\u0301", "err": 9}, {"item": "b", "err": 1}]}, table={"ours": 2}, missing=3, pop="caf\u00e9\nb"),
 "difference made by rounding": dict(runs={("base", 1): E(2, 2), ("ours", 1): E(2, 2)}, table={"base": 2.49, "ours": 1.51}, decimals=0), "negative decimals": dict(decimals=-1), "claim with a minus sign": dict(claims=[{**WIN[0], "by_more_than": -.1}])}
def odd_text(d): (d/"runs/ours_s1.jsonl").write_text('{"item":"a","err":1,"t":"x\u2028y\u0085z"}\n{"item":"b","err":1}\n', encoding="utf-8")
GO = {"plain": dict(claims=WIN), "runs folder is a link": dict(after=link), "line separators in model text": dict(ext="jsonl", after=odd_text), "underscored numbers differ": dict(runs={("ours", 1): [K("a", "1_11", 1, 1), K("a", "11_1", .5, 9), K("b", "1_11", 1, 1)]}, table={"ours": 1}, pick={"highest": "conf", "ties": []}, row_key=["item", "sample"]), "threshold after filling": dict(runs={("ours", 1): E(1)}, table={"ours": .5}, missing=9, success_below=5), "method twice in the path": dict(runs_="runs/{method}/{method}_s{seed}.csv"), "separator in a seed": dict(runs={("ours", "big_1"): E(1, 1)}, table={"ours": 1}, seeds=["big_1"], runs_="runs/{method}_{seed}.csv"),
 "methods sharing a prefix": dict(runs={**OK, ("ours_s1", 1): E(1, 1)}, table={**T, "ours_s1": 1}), "item missing everywhere": dict(runs={("ours", 1): E(1)}, table={"ours": 5}, missing=9), "training list repeats an id": dict(disjoint_from=["train.txt"], after=put("train.txt", "t1\nt1")),
 "loser scores 0": dict(runs={("base", 1): E(0, 0), ("ours", 1): E(1, 1)}, table={"base": 0, "ours": 1}, better="higher", claims=WIN), "negative scores": dict(runs={("base", 1): E(-2, -2), ("ours", 1): E(-3, -3)}, table={"base": -2, "ours": -3}, claims=[{**WIN[0], "by_more_than": .4}]), "zero weight": dict(runs={("ours", 1): W((1, 10), (0, 0))}, table={"ours": .1}, weight="w"),
 "byte order mark": dict(pop="\ufeffa\nb", after=put("runs/ours_s1.csv", "\ufeffitem,err\na,1\nb,1")), "8 and 8.0": dict(settings={"file": "conf.json", "require": {"beam": 8}}, conf={"beam": 8.0}), "number ids": dict(runs={("ours", 1): [{"item": 1, "err": 1}, {"item": 2, "err": 1}]}, table={"ours": 1}, ext="jsonl", pop="1\n2"), "spaces and CRLF": dict(pop="a \r\n b\r"), "excluded with a reason": dict(runs=X4, excluded={"ours/4": "beam 32"})}
def go(k):
    k = dict(k); path = k.pop("runs_", None); runs = k.pop("runs", OK); k.setdefault("ext", "csv")
    if path is None: return run(runs, **k)
    return run_with_path(runs, path, **k)
def run_with_path(runs, path, **k):
    after = k.pop("after", None)
    def edit(d):
        s = json.loads((d/"spec.json").read_text())
        if path.startswith("runs/") and ":" not in path and "//" not in path and ".." not in path:
            for (m, x) in runs: f = d/path.format(method=m, seed=x); f.parent.mkdir(exist_ok=True); (d/f"runs/{m}_s{x}.csv").rename(f)
        s["runs"] = path; (d/"spec.json").write_text(json.dumps(s)); after and after(d)
    return run(runs, after=edit, **k)
class Tests(unittest.TestCase):
    def test_stops(self):
        for n, k in STOP.items():
            with self.subTest(n): e = go(k); self.assertTrue(e); print(f"  {n}: {e[:120]}")
    def test_passes(self):
        for n, k in GO.items():
            with self.subTest(n): self.assertIsNone(go(k))
    def test_only_the_approved_spec(self):
        self.assertRaises(Bad, check, pathlib.Path(__file__), "0")
if __name__ == "__main__": print(len(STOP), "to stop,", len(GO), "to pass"); unittest.main()
