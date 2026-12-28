#!/usr/bin/env python3
"""What check_auc.py must refuse and must let through, on tiny made-up projects.

Every case below either was a real hole an attack round found, or guards a rule added to close one.
"""
import hashlib, json, pathlib, tempfile, unittest
from check_auc import Bad, check
SCRIPT = 'rows = read_iptm(path)\nscores = read_dock(path)\n'
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def project(d, cohort, scores, table, **over):
    (d/"cohort.tsv").write_text(cohort); (d/"scores.tsv").write_text(scores); (d/"merge.py").write_text(over.pop("script", SCRIPT))
    (d/"table.json").write_text(table if isinstance(table, str) else json.dumps(table))
    col = lambda v, b, st, ev: {"values": v, "better": b, "stage": st, "evidence": ev, "least": [2, 2], "verified_against": None,
                                "measures": f"what was scored and what it was computed on, {b} is better"}
    s = {"cohort": {"file": "cohort.tsv", "sha256": sha(d/"cohort.tsv"), "target": "t", "item": "m", "role": "role",
                    "active": "active", "decoy": "decoy", "other_roles": over.pop("other_roles", []), "property": over.pop("property", None)},
         "scores": {"file": "scores.tsv", "sha256": sha(d/"scores.tsv"), "origin": "/p/generated/merged.tsv", "target": "t", "item": "m"},
         "stages": {"fold": {"folder": "/p/fold", "reader": "read_iptm"}, "dock": {"folder": "/p/dock", "reader": "read_dock"}},
         "merged_by": {"file": "merge.py", "sha256": sha(d/"merge.py"), "origin": "/p/talk/merge.py"},
         "columns": {"a": col("x", "higher", "fold", "rows = read_iptm(path)"), "b": col("y", "lower", "dock", "scores = read_dock(path)")},
         "removed": None, "targets": ["T1"], "targets_left_out": over.pop("targets_left_out", None), "min_active": 2, "min_decoy": 2, "claims": [],
         "table": {"file": "table.json", "sha256": sha(d/"table.json"), "decimals": 4, "extra_columns": over.pop("extra_columns", [])}}
    if "removed_rows" in over:
        (d/"removed.tsv").write_text(over.pop("removed_rows"))
        s["removed"] = {"file": "removed.tsv", "sha256": sha(d/"removed.tsv"),
                        "most": over.pop("most", 0.5), "reasons_allowed": over.pop("reasons_allowed", ["docking timed out"])}
    if "stage_rows" in over:
        from check_auc import files_under, hash_of
        st = d/"stage"; st.mkdir(exist_ok=True); (st/"summary.tsv").write_text(over.pop("stage_rows"))
        s["columns"]["a"]["verified_against"] = {"folder": "stage", "glob": "summary.tsv", "origin": over.pop("origin", "/p/fold/topk"),
                                                 "sha256": hash_of(st, files_under(st, "summary.tsv")), "target": "t", "item": "m",
                                                 "values": "x", "target_names": over.pop("target_names", {}), "allow_missing": over.pop("allow_missing", 0.0),
                                                 "where": over.pop("where", None), "pick": over.pop("pick", None),
                                                 "extra_fields": over.pop("extra_fields", 0), "short_rows": over.pop("short_rows", None)}
    tweak = over.pop("tweak", None); s.update(over)
    if tweak: tweak(s)
    (d/"spec.json").write_text(json.dumps(s)); return d/"spec.json"
C = "t\tm\trole\nT1\tm1\tactive\nT1\tm2\tactive\nT1\tm3\tdecoy\nT1\tm4\tdecoy\n"
S = "t\tm\tx\ty\nT1\tm1\t9\t1\nT1\tm2\t8\t2\nT1\tm3\t1\t9\nT1\tm4\t2\t8\n"
C6 = "t\tm\trole\tsize\nT1\tm1\tactive\t20\nT1\tm2\tactive\t22\nT1\tm3\tdecoy\t24\nT1\tm4\tdecoy\t26\nT1\tm5\tdecoy\t60\n"
S6 = S.replace("t\tm\tx\ty\n", "t\tm\tx\ty\n")
T = {"T1": {"a": 1.0, "b": 1.0}}
def build(**k):
    """a project in a directory that outlives the call, for cases that edit a file after approval."""
    d = pathlib.Path(tempfile.mkdtemp())
    return d, project(d, k.pop("cohort", C), k.pop("scores", S), k.pop("table", T), **k)
def run(**k):
    with tempfile.TemporaryDirectory() as t:
        spec = project(pathlib.Path(t), k.pop("cohort", C), k.pop("scores", S), k.pop("table", T), **k)
        try: check(spec, sha(spec)); return None
        except Bad as e: return str(e)

# the fp01 shape: the stage's reader as a bare substring of a longer name
IPTM_SCRIPT = 'entry[r["molecule_id"]]["kfold_iptm"] = float(r["pignet2_smina_pose"])\nscores = read_dock(path)\n'
def reader_is_iptm(s):
    s["stages"]["fold"]["reader"] = "iptm"
    s["columns"]["a"]["evidence"] = 'entry[r["molecule_id"]]["kfold_iptm"] = float(r["pignet2_smina_pose"])'
# the fp02 shape: the only line naming the reader is commented out
COMMENT_SCRIPT = '# the co-folding reader is switched off: rows = read_iptm(path)\nscores = read_dock(path)\n'
def evidence_is_a_comment(s): s["columns"]["a"]["evidence"] = "# the co-folding reader is switched off: rows = read_iptm(path)"

class Tests(unittest.TestCase):
    def test_a_sound_project_passes(self): self.assertIsNone(run())

    def test_refusals(self):
        def stage_swap(s): s["columns"]["b"]["stage"] = "fold"
        def absolute_path(s): s["cohort"]["file"] = "/etc/hosts"
        def no_direction(s): s["columns"]["a"]["measures"] = "what was scored and what it was computed on"
        def claim_repeats(s): s["claims"] = [{"winner": "a", "loser": "b", "over": ["T1", "T1"], "by_more_than": 0.0}]
        def evidence_without_a_script(s):
            s["merged_by"] = None; s["columns"]["b"] = dict(s["columns"]["a"]); s["scores"]["origin"] = "/p/fold/merged.tsv"
        cases = {
          # found by the attack round, most serious first
          "the reader token hiding inside a longer name": dict(script=IPTM_SCRIPT, tweak=reader_is_iptm),
          "evidence that is a commented-out line": dict(script=COMMENT_SCRIPT, tweak=evidence_is_a_comment),
          "evidence echoed although there is no merge script": dict(tweak=evidence_without_a_script),
          "removals that prop up min_active": dict(cohort=C6, scores=S.replace("T1\tm2\t8\t2\n", "") + "T1\tm5\t0\t0\n",
                                                   removed_rows="t\tm\treason\tsource\nT1\tm2\tdocking timed out\tlog\n", min_active=2, min_decoy=2),
          "a direction the measures line does not state": dict(tweak=no_direction),
          "removals past the share a person approved": dict(cohort=C6, scores=S.replace("T1\tm4\t2\t8\n", ""),
                                                            removed_rows="t\tm\treason\tsource\nT1\tm4\tdocking timed out\tlog\nT1\tm5\tdocking timed out\tlog\n", most=0.1),
          "a role the spec names nowhere": dict(cohort=C.replace("T1\tm2\tactive\n", "T1\tm2\tActive\n")),
          "a cohort target the spec leaves out of targets": dict(cohort=C + "T9\tm7\tactive\nT9\tm8\tdecoy\n", scores=S + "T9\tm7\t9\t1\nT9\tm8\t1\t9\n"),
          "a target left out with no reason": dict(cohort=C + "T9\tm7\tactive\nT9\tm8\tdecoy\n", scores=S + "T9\tm7\t9\t1\nT9\tm8\t1\t9\n", targets_left_out={"T9": "  "}),
          "a target both reported and left out": dict(targets_left_out={"T1": "too few actives"}),
          "a table rounded to fewer than two places": dict(table={"T1": {"a": 1.0, "b": 1.0}}, tweak=lambda s: s["table"].__setitem__("decimals", 0)),
          "a table that repeats a target": dict(table='{"T1": {"a": 0.52, "b": 0.48}, "T1": {"a": 1.0, "b": 1.0}}'),
          "a table swapped after approval": dict(swap_table=True),
          "a claim that lists a target twice": dict(tweak=claim_repeats),
          "a file given as an absolute path": dict(tweak=absolute_path),
          "values that differ from the stage's own output": dict(stage_rows="t\tm\tx\nT1\tm1\t9\nT1\tm2\t8\nT1\tm3\t1\nT1\tm4\t2\n".replace("T1\tm1\t9", "T1\tm1\t3")),
          "a stage folder that is not the approved one": dict(stage_rows="t\tm\tx\nT1\tm1\t9\nT1\tm2\t8\nT1\tm3\t1\nT1\tm4\t2\n", tweak=lambda s: s["columns"]["a"]["verified_against"].__setitem__("sha256", "0" * 64)),
          "reading a folder outside the stage it claims": dict(stage_rows="t\tm\tx\nT1\tm1\t9\nT1\tm2\t8\nT1\tm3\t1\nT1\tm4\t2\n", origin="/p/dock/topk"),
          "target_names naming something that is not a target": dict(stage_rows="t\tm\tx\nT1\tm1\t9\nT1\tm2\t8\nT1\tm3\t1\nT1\tm4\t2\n", target_names={"T9": "T9_long"}),
          "a stage output missing molecules it may not miss": dict(stage_rows="t\tm\tx\nT1\tm1\t9\nT1\tm2\t8\n"),
          "a removal reason the spec does not allow": dict(scores=S.replace("T1\tm4\t2\t8\n", ""),
                                                           removed_rows="t\tm\treason\tsource\nT1\tm4\t-\tlog\n"),
          # the original round
          "a column claiming the wrong stage": dict(tweak=stage_swap),
          "a cohort molecule without scores": dict(scores=S.replace("T1\tm4\t2\t8\n", "")),
          "a scored molecule outside the cohort": dict(scores=S + "T1\tm9\t5\t5\n"),
          "the same molecule twice in the cohort": dict(cohort=C + "T1\tm4\tdecoy\n"),
          "a table number the scores do not give": dict(table={"T1": {"a": 0.5, "b": 1.0}}),
          "a table number not rounded as declared": dict(table={"T1": {"a": 1.00004, "b": 1.0}}),
          "a target the rule leaves out, still in the table": dict(cohort=C.replace("T1\tm2\tactive\n", ""), scores=S.replace("T1\tm2\t8\t2\n", ""), table={"T1": {"a": 1.0, "b": 1.0}}),
          "a column missing from the table": dict(table={"T1": {"a": 1.0}}),
          "a table column the spec does not declare": dict(table={"T1": {"a": 1.0, "b": 1.0, "n_active": 2}}),
          "evidence that is not in the script": dict(script="nothing here\n"),
          "a claim that does not hold": dict(claims=[{"winner": "a", "loser": "b", "over": "all", "by_more_than": 0.0}]),
          "a claim over a target that is not there": dict(claims=[{"winner": "a", "loser": "b", "over": ["T9"], "by_more_than": 0.0}]),
          "a value that is not a number": dict(scores=S.replace("\t9\t1", "\tnan\t1")),
          "a repeated key in the spec's json": dict(_dup=True),
          "columns of two stages with no merge script": dict(merged_by=None),
          "a removed molecule that still has scores": dict(removed_rows="t\tm\treason\tsource\nT1\tm4\tdocking timed out\tlog.txt\n"),
          "a removal with no reason": dict(scores=S.replace("T1\tm4\t2\t8\n", ""), removed_rows="t\tm\treason\tsource\nT1\tm4\t\tlog.txt\n"),
          "a removal with no source": dict(scores=S.replace("T1\tm4\t2\t8\n", ""), removed_rows="t\tm\treason\tsource\nT1\tm4\tdocking timed out\t\n"),
          "a removed molecule that is not in the cohort": dict(scores=S.replace("T1\tm4\t2\t8\n", ""), removed_rows="t\tm\treason\tsource\nT1\tm4\tdocking timed out\tlog\nT1\tm9\tdocking timed out\tlog\n"),
          "the same removal declared twice": dict(scores=S.replace("T1\tm4\t2\t8\n", ""), removed_rows="t\tm\treason\tsource\nT1\tm4\tdocking timed out\tlog\nT1\tm4\tdocking timed out\tlog\n"),
          "a removed list missing the reason column": dict(scores=S.replace("T1\tm4\t2\t8\n", ""), removed_rows="t\tm\tsource\nT1\tm4\tlog.txt\n"),
          "a property the cohort does not have": dict(property="weight"),
        }
        for name, k in cases.items():
            with self.subTest(name):
                if k.pop("_dup", False):
                    d, spec = build(); spec.write_text(spec.read_text()[:-1] + ', "targets": ["T1"]}')
                    with self.assertRaises(Bad) as cm: check(spec, sha(spec))
                    e = str(cm.exception)
                elif k.pop("swap_table", False):
                    d, spec = build(); (d/"table.json").write_text(json.dumps({"T1": {"a": 0.9, "b": 0.9}}))
                    with self.assertRaises(Bad) as cm: check(spec, sha(spec))
                    e = str(cm.exception)
                else: e = run(**k)
                self.assertTrue(e, name); print(f"  {name}: {e[:120]}")

    def test_honest_projects_pass(self):
        """Each of these was refused for no good reason before."""
        def inside_a_stage(s): s["scores"]["origin"] = "/p/dock/merged.tsv"
        oks = {
          "removals declared with a reason and a source": dict(cohort=C6, property="size",
                                                               removed_rows="t\tm\treason\tsource\nT1\tm5\tdocking timed out\tresults/smina.tsv\n"),
          "a table that also reports its sample sizes": dict(table={"T1": {"a": 1.0, "b": 1.0, "n_active": 2, "n_decoy": 2}}, extra_columns=["n_active", "n_decoy"]),
          "a merge script writing next to one of its stages": dict(tweak=inside_a_stage),
          "a property that is a category, not a number": dict(cohort=C6.replace("\tsize\n", "\tlibrary\n").replace("\t20\n", "\tZINC\n").replace("\t22\n", "\tZINC\n").replace("\t24\n", "\tEnamine\n").replace("\t26\n", "\tEnamine\n").replace("\t60\n", "\tZINC\n"),
                                                               property="library", removed_rows="t\tm\treason\tsource\nT1\tm5\tdocking timed out\tlog\n"),
          "a column read back from its stage's own output": dict(stage_rows="t\tm\tx\nT1\tm1\t9\nT1\tm2\t8\nT1\tm3\t1\nT1\tm4\t2\n"),
          "a stage output that renames the target": dict(stage_rows="t\tm\tx\nT1\tm1\t9\nT1\tm2\t8\nT1\tm3\t1\nT1\tm4\t2\n".replace("T1\t", "T1_long\t"), target_names={"T1": "T1_long"}),
          "a stage output allowed to be short of a few molecules": dict(stage_rows="t\tm\tx\nT1\tm1\t9\nT1\tm2\t8\nT1\tm3\t1\n", allow_missing=0.3),
          "a subset of targets, each omission given a reason": dict(cohort=C + "T9\tm7\tactive\nT9\tm8\tdecoy\n", scores=S + "T9\tm7\t9\t1\nT9\tm8\t1\t9\n", targets_left_out={"T9": "its assay was run on a different batch, reported separately"}),
          "a spec that records who approved it": dict(notes="approved by the PI on 2026-12-24, supersedes the 11-17 table"),
        }
        for name, k in oks.items():
            with self.subTest(name):
                e = run(**k); self.assertIsNone(e, f"{name}: {e}"); print(f"  ok: {name}")

    def test_only_the_approved_spec(self):
        with tempfile.TemporaryDirectory() as t:
            self.assertRaises(Bad, check, project(pathlib.Path(t), C, S, T), "0" * 64)
if __name__ == "__main__": unittest.main()
