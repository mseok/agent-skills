#!/usr/bin/env python3
"""Recompute a per-target active/decoy AUC table from the raw per-molecule scores, and refuse one that differs.

usage: check_auc.py SPEC.json --approved SHA256      exit 0 only when every line of the spec held

This is the sister of check_results.py for a table of rank statistics, which is not a mean of per-item values.
The spec is the part a person reads and approves:
  cohort      {"file", "sha256", "target", "item", "role", "active", "decoy", "other_roles": the role values that
              are neither, which the cohort may hold and the table ignores, "property": a column of the cohort
              to compare between removed and kept molecules, or null}: the one population every column is
              computed on. A column may not quietly use a different set
  removed     {"file", "sha256", "most": the largest share of one target's cohort that may be removed,
              "reasons_allowed": the reasons a person approved} of a table with the cohort's target and item
              columns, a "reason" column and a "source" column naming where that reason is recorded, or null
              when nothing was removed. Every molecule of the cohort without scores must be listed here
  scores      {"file", "sha256", "origin": the absolute path it was produced at, "target", "item"}
  stages      {name: {"folder": the absolute folder that stage writes into, "reader": the identifier in the
              merging script that reads that stage}}
  merged_by   the script that built `scores` out of several stages, pinned the same way, or null when `scores`
              is itself a stage's output. One file holding columns of two stages may not go unexplained
  columns     {table column: {"values": a column of `scores`, "better": "higher"|"lower", "stage": a name in
              `stages`, "measures": one line a reader checks that says what was scored, what it was computed
              on and which direction is better, "evidence": a line quoted verbatim from `merged_by` whose
              running code uses the reader of the stage the column claims (null when merged_by is null),
              "least": the fewest actives and decoys needed}}
  targets     the targets the table has rows for; targets_left_out {target: why}: the cohort's other targets with a
              reason each, so a subset is reported on purpose and never by quietly dropping the ones that lose
  min_active, min_decoy: the rule for leaving a target out, applied to the population that is actually scored
  table       {"file", "sha256", "decimals", "extra_columns": non-AUC columns the table may also carry}
  claims      [{"winner", "loser", "over": targets or "all", "by_more_than"}] on the mean over targets
A "notes" key, and any key starting with "_", are carried through unchecked.
Not checked, and printed every time: that `measures` is true of the code that wrote the scores, that the raw
scores are real, and that the spec asks the right question.
"""
import argparse, csv, decimal, hashlib, json, math, pathlib, statistics, sys, tokenize

class Bad(Exception): pass
def need(ok, why):
    if not ok: raise Bad(why)
def exactly(d, keys, where): need(isinstance(d, dict) and set(d) == set(keys), f"{where} must have exactly {sorted(keys)}")
def number(x, where):
    try: v = float(x)
    except (TypeError, ValueError): v = math.nan
    need(not isinstance(x, bool) and math.isfinite(v), f"{where}: {x!r} is not a number"); return v
def pinned(root, e, what, extra):
    exactly(e, ["file", "sha256", *extra], what)
    rel = str(e["file"]); need(not pathlib.PurePath(rel).is_absolute(), f"{what}: {rel} must be a path relative to the spec, not absolute")
    p = root/rel; need(p.is_file(), f"{what}: no file {rel}")
    sha = hashlib.sha256(p.read_bytes()).hexdigest(); need(sha == e["sha256"], f"{what} {rel} is not the approved one (now {sha})"); return p
def no_repeats(raw, what):
    hook = lambda p: (_ := need(len(dict(p)) == len(p), f"{what} repeats a key: {[k for k, _ in p]}"), dict(p))[1]
    try: return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=hook)
    except json.JSONDecodeError as e: raise Bad(f"{what} is not valid json: {e}")
def rows(path, where):
    text = path.read_bytes().decode("utf-8-sig"); lines = [r for r in csv.reader(text.splitlines(), delimiter="\t") if r]
    need(lines, f"{where} is empty"); head = lines[0]; need(len(head) == len(set(head)), f"{where}: a column name is repeated")
    for r in lines: need(len(r) == len(head), f"{where}: a line has {len(r)} fields, the header {len(head)}")
    return [dict(zip(head, r)) for r in lines[1:]]
def files_under(folder, pattern):
    """every file of the folder matching the pattern, following linked folders, in a fixed order."""
    out = []
    for p in sorted(folder.rglob(pattern)):
        if p.is_file(): out.append(p)
    return out
def hash_of(folder, files):
    """one hash over the set: each file's path relative to the folder, then its bytes."""
    h = hashlib.sha256()
    for p in files: h.update(str(p.relative_to(folder)).encode()); h.update(b"\0"); h.update(p.read_bytes()); h.update(b"\0")
    return h.hexdigest()
def wide_rows(path, where, extra, short):
    """Rows of a stage file whose header may be short of the data by `extra` unnamed trailing fields,
    and where a row of exactly `short` fields means that stage produced nothing for that item."""
    text = path.read_bytes().decode("utf-8-sig"); lines = [r for r in csv.reader(text.splitlines(), delimiter="\t") if r]
    need(lines, f"{where} is empty"); head = lines[0]; need(len(head) == len(set(head)), f"{where}: a column name is repeated")
    out, skipped = [], 0
    for r in lines[1:]:
        if short is not None and len(r) == short: skipped += 1; continue
        need(len(r) == len(head) + extra,
             f"{where}: a line has {len(r)} fields, the header {len(head)} and the spec allows {extra} unnamed one(s) more")
        out.append(dict(zip(head, r)))
    return out, skipped
def auc(good, bad):
    """P(a random active beats a random decoy), a tie counting a half."""
    return math.fsum((x > y) + .5 * (x == y) for x in good for y in bad) / (len(good) * len(bad))
def running_names(path):
    """{line number: the identifiers that line really runs} — comments and string literals left out."""
    out = {}
    try:
        with tokenize.open(path) as f:
            for tok in tokenize.generate_tokens(f.readline):
                if tok.type == tokenize.NAME: out.setdefault(tok.start[0], set()).add(tok.string)
    except (tokenize.TokenError, IndentationError, SyntaxError, UnicodeDecodeError) as e:
        raise Bad(f"{path.name} could not be read as python, so its lines cannot be told from its comments: {e}")
    return out
def quote_spans(text, quote):
    """the 1-based line ranges where this quote appears verbatim."""
    spans, i = [], text.find(quote)
    while i >= 0:
        a = text.count("\n", 0, i) + 1; spans.append((a, a + quote.count("\n"))); i = text.find(quote, i + 1)
    return spans
def roundings(v, d):
    """the value rounded to d places, under either convention a producer might have used."""
    q, x = decimal.Decimal(10) ** -d, decimal.Decimal(repr(v))
    return {float(x.quantize(q, rounding=r)) for r in (decimal.ROUND_HALF_EVEN, decimal.ROUND_HALF_UP)}

def check(spec_path, approved):
    raw = spec_path.read_bytes(); sha = hashlib.sha256(raw).hexdigest()
    need(approved == sha, f"the spec is not the approved one (now {sha})")
    s = no_repeats(raw, "the spec")
    need(isinstance(s, dict), "the spec must be an object")
    carried = {k: s[k] for k in s if k == "notes" or str(k).startswith("_")}
    exactly({k: v for k, v in s.items() if k not in carried},
            ["cohort", "removed", "scores", "stages", "merged_by", "columns", "targets", "targets_left_out", "min_active", "min_decoy", "table", "claims"], "the spec")
    root = spec_path.resolve().parent
    cohort_path = pinned(root, s["cohort"], "cohort", ["target", "item", "role", "active", "decoy", "other_roles", "property"])
    scores_path = pinned(root, s["scores"], "scores", ["origin", "target", "item"])
    exactly(s["table"], ["file", "sha256", "decimals", "extra_columns"], "table")
    d = s["table"]["decimals"]; need(type(d) is int and d >= 2, "decimals must be 2 or more; a rank statistic reported to fewer places hides a wide tolerance")
    need(isinstance(s["table"]["extra_columns"], list), "table: extra_columns must be a list")
    need(s["targets"] and len(set(s["targets"])) == len(s["targets"]), "targets must be a list without repeats")
    for k in ("min_active", "min_decoy"): need(type(s[k]) is int and s[k] >= 1, f"{k} must be a whole number of 1 or more")

    # which molecules each target is scored on, read once and used by every column
    c = s["cohort"]; need(isinstance(c["other_roles"], list), "cohort: other_roles must be a list of the role values the table ignores")
    roles, prop, skipped, cohort_targets = {}, {}, {}, set()
    for r in rows(cohort_path, "the cohort"):
        for col in (c["target"], c["item"], c["role"]): need(col in r, f"the cohort has no column {col}")
        if c["property"]: need(c["property"] in r, f"the cohort has no column {c['property']}")
        role = r[c["role"]]
        if role != c["active"] and role != c["decoy"]:
            need(role in c["other_roles"], f"the cohort has the role {role!r}, which the spec names neither as active, decoy, nor in other_roles")
            skipped[role] = skipped.get(role, 0) + 1; continue
        cohort_targets.add(r[c["target"]].strip())
        k = (r[c["target"]].strip(), r[c["item"]].strip()); need(k not in roles, f"the cohort lists {k} twice")
        roles[k] = role == c["active"]
        if c["property"]: prop[k] = r[c["property"]]
    aside = s["targets_left_out"] or {}
    need(isinstance(aside, dict) and all(str(w).strip() for w in aside.values()),
         "targets_left_out must give a reason for every target of the cohort the table does not report")
    need(not (set(aside) & set(s["targets"])), f"targets_left_out repeats a reported target: {sorted(set(aside) & set(s['targets']))}")
    need(cohort_targets == set(s["targets"]) | set(aside),
         f"every target the cohort holds must be reported or left out with a reason; the cohort also has "
         f"{sorted(cohort_targets - set(s['targets']) - set(aside))} and the spec also names {sorted((set(s['targets']) | set(aside)) - cohort_targets)}")
    before = {t: sum(1 for (tt, _) in roles if tt == t) for t in s["targets"]}

    # the scores, on exactly that population
    sc = s["scores"]; vals = {}
    for r in rows(scores_path, "the scores"):
        k = (r[sc["target"]].strip(), r[sc["item"]].strip())
        if k not in roles: raise Bad(f"the scores have {k}, which the cohort does not; the two were built differently")
        need(k not in vals, f"the scores list {k} twice"); vals[k] = r
    missing = sorted(k for k in roles if k not in vals)
    gone = {}
    if s["removed"] is not None:
        allowed = s["removed"]["reasons_allowed"]; most = number(s["removed"]["most"], "removed: most")
        need(isinstance(allowed, list) and allowed and all(str(x).strip() for x in allowed), "removed: reasons_allowed must be the non-empty reasons a person approved")
        need(0 <= most <= 1, "removed: most must be a share between 0 and 1")
        for r in rows(pinned(root, s["removed"], "removed", ["most", "reasons_allowed"]), "the removed list"):
            for col in (c["target"], c["item"], "reason", "source"): need(col in r, f"the removed list has no column {col}")
            k = (r[c["target"]].strip(), r[c["item"]].strip()); need(k in roles, f"the removed list has {k}, which is not in the cohort")
            need(k not in gone, f"the removed list has {k} twice"); need(r["reason"].strip() and r["source"].strip(), f"the removed molecule {k} needs both a reason and a source")
            need(r["reason"].strip() in allowed, f"the removed molecule {k} gives the reason {r['reason'].strip()!r}, which the spec does not allow")
            gone[k] = (r["reason"].strip(), r["source"].strip())
        for t in s["targets"]:
            out_t = sum(1 for k in gone if k[0] == t)
            need(not before[t] or out_t <= most * before[t],
                 f"{t} has {out_t} of its {before[t]} cohort molecules removed, more than the {most:.0%} the spec allows")
    silent = [k for k in missing if k not in gone]
    need(not silent, f"{len(silent)} molecules of the cohort have no scores and are not in the removed list, e.g. {silent[:2]}")
    still = sorted(k for k in gone if k in vals)
    need(not still, f"the removed list names {len(still)} molecules that do have scores, e.g. {still[:2]}")
    prop_removed = {}
    for k in gone:
        roles.pop(k, None)
        if k in prop: prop_removed[k] = prop.pop(k)
    # the rule for leaving a target out is applied to what is actually scored, after the removals
    pop = {t: [sum(v for (tt, _), v in roles.items() if tt == t), sum(not v for (tt, _), v in roles.items() if tt == t)] for t in s["targets"]}
    for t in s["targets"]: need(before[t], f"target {t} is not in the cohort")

    # what each column was computed on must be stated, and a file that mixes stages must name the script that mixed them
    for name, col in s["columns"].items():
        exactly(col, ["values", "better", "stage", "measures", "evidence", "least", "verified_against"], f"column {name}")
        need(col["better"] in ("higher", "lower"), f"column {name}: better must be higher or lower")
        need(col["stage"] in s["stages"], f"column {name}: no stage named {col['stage']!r}")
        need(len(str(col["measures"]).split()) >= 5, f"column {name}: measures must say in words what was scored and what it was computed on")
        said = f"{col['better']} is better"
        need(said in str(col["measures"]).lower(), f"column {name}: measures must say {said!r}, so the declared direction is one a reader can disagree with")
    for name, st in s["stages"].items(): exactly(st, ["folder", "reader"], f"stage {name}"); need(str(st["reader"]).strip(), f"stage {name}: reader must be the identifier that reads it")
    claimed = {col["stage"] for col in s["columns"].values()}
    inside = [n for n, st in s["stages"].items() if sc["origin"].startswith(st["folder"].rstrip("/") + "/")]
    if s["merged_by"] is None:
        need(len(claimed) == 1, f"the columns claim the stages {sorted(claimed)} but no merged_by says which script put them in one file")
        need(inside == list(claimed), f"the only claimed stage is {sorted(claimed)}, but the scores are read from {sc['origin']}")
        for name, col in s["columns"].items():
            need(col["evidence"] is None, f"column {name}: with merged_by null there is no script to quote, so evidence must be null")
        merged, quoted = None, {}
    else:
        merged_path = pinned(root, s["merged_by"], "merged_by", ["origin"])
        text = merged_path.read_bytes().decode("utf-8", "replace"); merged = merged_path.name; live = running_names(merged_path)
        quoted, whole = {}, {l.strip() for l in text.splitlines() if l.strip()}
        for name, col in s["columns"].items():
            quote = str(col["evidence"]); need(quote.strip(), f"column {name}: evidence must quote the line that reads its values")
            spans = quote_spans(text, quote); need(spans, f"column {name}: its evidence is not in {merged} as written: {quote!r}")
            need(quote.strip() in whole, f"column {name}: evidence must be a whole line of {merged}, not a fragment of one: {quote!r}")
            same = [o for o, q in quoted.items() if q.strip() == quote.strip()]
            # one line may produce two columns, but then it has to name both of them
            if same and str(col["values"]) not in quote:
                raise Bad(f"column {name} quotes the same line as column {same[0]} without naming its own values {col['values']!r}; "
                          f"one line is the evidence for two columns only when it names both: {quote!r}")
            reader = s["stages"][col["stage"]]["reader"]
            ok = any(any(reader in live.get(n, ()) for n in range(a, b + 1)) for a, b in spans)
            need(ok, f"column {name} claims the {col['stage']} stage, whose reader is {reader!r}, but the running code of its evidence from {merged} does not use that identifier: {quote!r}")
            quoted[name] = quote

    # the strongest check there is: read each column's values out of the stage's own output and compare.
    # a column labelled with a stage it did not come from fails here on the numbers, whatever the spec quotes.
    from_stage = {}
    for name, col in s["columns"].items():
        v = col["verified_against"]
        if v is None: continue
        exactly(v, ["folder", "origin", "glob", "sha256", "target", "item", "values", "target_names", "where", "pick", "extra_fields", "short_rows", "allow_missing"], f"column {name}: verified_against")
        need(type(v["extra_fields"]) is int and v["extra_fields"] >= 0, f"column {name}: extra_fields must say how many unnamed trailing fields the stage output carries")
        need(v["short_rows"] is None or (type(v["short_rows"]) is int and v["short_rows"] > 0),
             f"column {name}: short_rows must be null, or the width of a row that means the stage produced nothing")
        where = v["where"] or {}
        need(isinstance(where, dict) and all(isinstance(w, list) and w for w in where.values()),
             f"column {name}: where must say, per column, the values a row must have to count")
        pick = v["pick"]
        if pick is not None:
            exactly(pick, ["by", "take"], f"column {name}: pick")
            need(pick["take"] in ("smallest", "largest"), f"column {name}: pick take must be smallest or largest")
        named = v["target_names"] or {}
        need(isinstance(named, dict), f"column {name}: target_names must say which name the stage output uses for each target")
        need(set(named) <= set(s["targets"]), f"column {name}: target_names has {sorted(set(named) - set(s['targets']))}, which is not a target")
        as_cohort = {str(w): k for k, w in named.items()}
        need(len(as_cohort) == len(named), f"column {name}: target_names gives two targets the same name in the stage output")
        st = s["stages"][col["stage"]]
        need(v["origin"].startswith(st["folder"].rstrip("/")),
             f"column {name}: verified_against reads {v['origin']}, which is not under the {col['stage']} stage folder {st['folder']}")
        rel = str(v["folder"]); need(not pathlib.PurePath(rel).is_absolute(), f"column {name}: verified_against folder must be relative to the spec")
        folder = root/rel; need(folder.is_dir(), f"column {name}: no folder {rel}")
        files = files_under(folder, v["glob"]); need(files, f"column {name}: {rel} holds no file matching {v['glob']}")
        from_path = isinstance(v["target"], dict)
        if from_path:
            exactly(v["target"], ["from_path"], f"column {name}: target")
            need(type(v["target"]["from_path"]) is int and v["target"]["from_path"] >= 0, f"column {name}: target from_path must be which folder under {rel} names the target")
        got_sha = hash_of(folder, files)
        need(got_sha == v["sha256"], f"column {name}: the {len(files)} files of {rel} are not the approved ones (now {got_sha})")
        share = number(v["allow_missing"], f"column {name}: allow_missing"); need(0 <= share <= 1, f"column {name}: allow_missing must be a share between 0 and 1")
        cand, ignored, left_by_where, short_seen = {}, 0, 0, 0
        for f in files:
            got_rows, short_n = wide_rows(f, f"{rel}/{f.relative_to(folder)}", v["extra_fields"], v["short_rows"])
            short_seen += short_n
            for r in got_rows:
                for cname in ([v["target"]] if v["target"] and not from_path else []) + [v["item"], v["values"]] + list(where) + ([pick["by"]] if pick else []):
                    need(cname in r, f"column {name}: {f.name} has no column {cname}")
                raw = (r[v["values"]] or "").strip()
                if v["target"]:
                    if from_path:
                        parts = f.relative_to(folder).parts; i = v["target"]["from_path"]
                        need(i < len(parts) - 1, f"column {name}: {f.relative_to(folder)} has no folder {i} to read the target from")
                        was = parts[i]
                    else: was = r[v["target"]].strip()
                    tt = as_cohort.get(was, was)
                    if tt not in s["targets"]: ignored += 1; continue
                    k = (tt, r[v["item"]].strip())
                else: k = r[v["item"]].strip()
                if any((r[c] or "").strip() not in w for c, w in where.items()): left_by_where += 1; continue
                if not raw: continue
                x = number(raw, f"column {name}: {f.name} {k} {v['values']}")
                by = number(r[pick["by"]], f"column {name}: {f.name} {k} {pick['by']}") if pick else None
                cand.setdefault(k, []).append((by, x))
        stage_vals = {}
        for k, got_k in cand.items():
            if pick is None:
                first = got_k[0][1]
                need(all(abs(y - first) < 1e-12 for _, y in got_k),
                     f"column {name}: {rel} gives {k} {len({round(y, 12) for _, y in got_k})} different values and the spec says nothing about which row to take")
                stage_vals[k] = first
            else:
                stage_vals[k] = (min if pick["take"] == "smallest" else max)(got_k, key=lambda z: z[0])[1]
        same, off, absent = 0, [], []
        for (tt, m) in roles:
            k = (tt, m) if v["target"] else m
            if k not in stage_vals: absent.append((tt, m)); continue
            mine = number(vals[tt, m].get(col["values"]), f"{tt} {m} {col['values']}")
            if abs(mine - stage_vals[k]) <= 1e-9 * max(1.0, abs(stage_vals[k])): same += 1
            else: off.append((tt, m, mine, stage_vals[k]))
        need(not off, f"column {name} says it comes from the {col['stage']} stage, but {len(off)} of its values differ from that stage's own output, e.g. {off[:2]}")
        need(len(absent) <= share * len(roles),
             f"column {name}: the {col['stage']} stage's output has no value for {len(absent)} of the {len(roles)} scored molecules, more than the {share:.0%} the spec allows")
        from_stage[name] = {"stage": col["stage"], "files": len(files), "matched": same, "not_in_the_stage_output": len(absent),
                            "rows_of_other_targets_ignored": ignored, "rows_left_out_by_where": left_by_where, "rows_the_stage_produced_nothing_for": short_seen,
                            "rows_per_molecule_picked_by": (f"{pick['take']} {pick['by']}" if pick else "one row only")}

    table_path = pinned(root, {"file": s["table"]["file"], "sha256": s["table"]["sha256"]}, "table", [])
    table = no_repeats(table_path.read_bytes(), "the table")
    need(isinstance(table, dict), "the table must be an object of targets")
    used = [t for t in s["targets"] if pop[t][0] >= s["min_active"] and pop[t][1] >= s["min_decoy"]]
    left_out = {t: f"{pop[t][0]} actives and {pop[t][1]} decoys are scored, the spec asks for {s['min_active']} and {s['min_decoy']}" for t in s["targets"] if t not in used}
    need(set(table) == set(used), f"the table must have exactly the targets that the rule keeps: {used}")

    got, worst, seen = {}, 0.0, {}
    for t in used:
        need(set(s["columns"]) <= set(table[t]), f"the table's row for {t} is missing {sorted(set(s['columns']) - set(table[t]))}")
        extra = set(table[t]) - set(s["columns"])
        need(extra <= set(s["table"]["extra_columns"]), f"the table's row for {t} also has {sorted(extra - set(s['table']['extra_columns']))}, which the spec does not declare")
        got[t] = {}
        for name, col in s["columns"].items():
            A, B = [], []
            for (tt, m), active in roles.items():
                if tt != t: continue
                v = number(vals[tt, m].get(col["values"]), f"{t} {m} {col['values']}")
                (A if active else B).append(-v if col["better"] == "lower" else v)
            need(len(A) >= col["least"][0] and len(B) >= col["least"][1], f"{t} {name}: {len(A)}/{len(B)} is below the least the spec asks for")
            got[t][name] = auc(A, B)
            raw = [-v if col["better"] == "lower" else v for v in (A + B)]
            seen.setdefault(name, []).extend(raw)
            want = number(table[t][name], f"the table {t} {name}")
            need(abs(round(want, d) - want) < 1e-12, f"the table says {t} {name} = {table[t][name]}, which is not rounded to {d} places")
            need(want in roundings(got[t][name], d), f"the table says {t} {name} = {table[t][name]}, the raw scores give {got[t][name]:.6f}")
            worst = max(worst, abs(want - got[t][name]))

    def summarise(xs):
        xs = list(xs)
        try: nums = sorted(number(x, "the cohort's property") for x in xs)
        except Bad: return {str(v): xs.count(v) for v in sorted(set(xs))}
        return None if not nums else (nums[len(nums)//2] if len(nums) % 2 else (nums[len(nums)//2 - 1] + nums[len(nums)//2]) / 2)
    shrunk = {}
    for t in used:
        out_t = [k for k in gone if k[0] == t]
        if out_t:
            shrunk[t] = {"removed": len(out_t), "still_scored": pop[t][0] + pop[t][1], "of_the_cohort": f"{len(out_t) / before[t]:.1%}",
                         "reasons": sorted({gone[k][0] for k in out_t}), "sources": sorted({gone[k][1] for k in out_t})}
            if c["property"]:
                shrunk[t][c["property"]] = {"removed": summarise(prop_removed[k] for k in out_t), "still_scored": summarise(prop[k] for k in prop if k[0] == t)}
    means = {name: statistics.fmean(got[t][name] for t in used) for name in s["columns"]}
    # a quantity labelled as something it is not shows up in its own numbers, and a flipped
    # direction shows up as a column that is worse than random on average
    spread = {name: {"values": s["columns"][name]["values"], "smallest": min(v), "largest": max(v), "middle": statistics.median(v)}
              for name, v in ((k, sorted(vs)) for k, vs in seen.items())}
    below_random = {name: round(m, 4) for name, m in means.items() if m < .5}
    checked_claims = []
    for cl in s["claims"]:
        exactly(cl, ["winner", "loser", "over", "by_more_than"], "a claim"); need({cl["winner"], cl["loser"]} <= set(s["columns"]), "a claim names a column the table does not have")
        if cl["over"] == "all": over = used
        else:
            over = cl["over"]; need(isinstance(over, list) and len(set(over)) == len(over), f"a claim lists a target twice, which reweights its mean: {over}")
        need(set(over) <= set(used), f"a claim is over targets the table does not have: {sorted(set(over) - set(used))}")
        a, b = (statistics.fmean(got[t][k] for t in over) for k in (cl["winner"], cl["loser"]))
        need(a - b > number(cl["by_more_than"], "by_more_than") + 1e-12, f"claim fails: over {len(over)} targets {cl['winner']} beats {cl['loser']} by {a - b:+.4f}, not by more than {cl['by_more_than']}")
        checked_claims.append(f"over {len(over)} targets {cl['winner']} beats {cl['loser']} by {a - b:+.4f}, asked for more than {cl['by_more_than']}")
    trusted = [f"which stage the columns {sorted(set(s['columns']) - set(from_stage))} came from; only {sorted(from_stage)} were read back from a stage's own output" if set(from_stage) != set(s["columns"]) else None,
               "that each column's \"measures\" is true of the code that wrote the scores", "the raw scores and the roles in the cohort",
               "that the spec asks the right question", f"the declared direction of each column: {({k: v['better'] for k, v in s['columns'].items()})}"]
    unbound = sorted(set(s["columns"]) - set(from_stage))
    trusted.insert(0, (f"that the quoted lines of {merged} are the ones that really produced {unbound}; for those columns the tool only checks that each quote is in that file and that its running code uses the stage's reader" if unbound
                       else f"nothing about which stage each column came from: every column was read back from its stage's own output")
                   if merged else f"that {scores_path.name} really is the {sorted(claimed)[0]} stage's own output; with merged_by null there is no script to quote, so nothing ties a column to its stage")
    if below_random: trusted.append(f"why {sorted(below_random)} is below 0.5 on average; a column declared with the wrong \"better\" direction looks exactly like this")
    if s["removed"] is not None: trusted.append(f"that every removal is honest; the tool only holds them to the reasons and the {number(s['removed']['most'], 'most'):.0%} share a person approved")
    return {"status": "ok", "spec_sha256": sha, "notes": carried or None, "targets_used": used, "left_out": left_out, "targets_left_out_on_purpose": aside or None,
            "population_per_target": {t: pop[t] for t in used}, "cohort_rows_ignored_by_role": skipped or None, "removed_from_the_cohort": shrunk,
            "largest_gap_between_table_and_raw": round(worst, 10), "what_the_raw_values_look_like": spread,
            "worse_than_random_on_average": below_random or None,
            "means_over_targets": {k: round(v, 4) for k, v in means.items()},
            "what_each_column_measures": {k: f"[{v['stage']} stage, {v['better']} is better] {v['measures']}" for k, v in s["columns"].items()},
            "merged_by": merged, "evidence_checked_against_the_merging_script": quoted or None,
            "recomputed_from_the_stage_output": from_stage or None, "claims_checked": checked_claims,
            "trusted_not_checked": [x for x in trusted if x]}

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("spec", type=pathlib.Path); p.add_argument("--approved", required=True, help="the sha256 of the spec a person approved"); a = p.parse_args()
    try: out = check(a.spec, a.approved)
    except Bad as e: out = {"status": "fail", "error": str(e)}
    except Exception as e: out = {"status": "fail", "error": f"could not check: {type(e).__name__}: {e}"}
    print(json.dumps(out, ensure_ascii=False, indent=2)); return out["status"] != "ok"
if __name__ == "__main__": sys.exit(main())
