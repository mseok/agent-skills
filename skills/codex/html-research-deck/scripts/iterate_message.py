#!/usr/bin/env python3
"""One message-goal iteration: (builder →) rebuild + checks + shots → design score with a fresh design judge → copy dump →
independent message judge → message score → storyline snapshot → iter-msg-<n>.json. Pass = message ≥ target AND design ≥ target.

usage: iterate_message.py /abs/deck-folder --n 1 [--builder] [--model claude-opus-5-5] [--effort max] [--note "..."]
                          [--reuse-design-judge /abs/deck/qa/judge-<ts>.json] [--skip-judges] [--design-target 90]
                          [--judge-model claude-opus-5-5] [--judge-effort max] [--judges 3]
  deck-folder holds work/build.py, work/storyline.json, work/storyline-v1.json, paper/context-for-judge.txt,
  deck/index.html, deck/qa/ (rubric-frozen.json, rubric-message-frozen.json, score.json, score-message.json, judge*.json)
  --reuse-design-judge : accept an existing design judge file only if its frozen PNG folder is byte-identical to the current shots-full
  --model picks the builder's backend through agent_cli.py (claude-* → claude -p, gpt-* → codex exec); both judges stay on --judge-model.
  Storyline slides with owner: user are listed to the builder as untouchable.
"""
import argparse
import datetime
import filecmp
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
PY = sys.executable
sys.path.insert(0, str(HERE))
import agent_cli  # noqa: E402  (skill script, trusted)


def sh(cmd, cwd=None, timeout=3600):
    # stdin=DEVNULL: `claude -p` otherwise re-reads the launcher's inherited stdin (a heredoc) and appends it to its prompt
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)


def latest(qa, pattern):
    files = [p for p in sorted(qa.glob(pattern)) if p.is_file()]
    return files[-1] if files else None


def same_pngs(a, b):
    pa = sorted(p.name for p in Path(a).glob('slide-*.png')); pb = sorted(p.name for p in Path(b).glob('slide-*.png'))
    return bool(pa) and pa == pb and all(filecmp.cmp(Path(a) / x, Path(b) / x, shallow=False) for x in pa)


def snapshot_storyline(deck, n_iter):
    """Copy the deck's current titles and closing lines into work/storyline.json (ids/roles/evidence untouched)."""
    sys.path.insert(0, str(HERE))
    from deck_copy import dump  # noqa: E402
    st_p = deck / 'work' / 'storyline.json'
    st = json.loads(st_p.read_text(encoding='utf-8'))
    doc = dump(str(deck / 'deck' / 'index.html'))
    changed = 0
    for s, d in zip(st.get('slides', []), doc['slides']):
        title = d['h2'] or d['h1'] or d['title']
        if s.get('title') != title or s.get('closing') != (d['closing'] or s.get('closing')):
            changed += 1
        s['title'] = title
        if d['closing']:
            s['closing'] = d['closing']
    st['status'] = 'revised'
    st['revision'] = {'basis': "Titles and closing lines resnapshotted from the current deck. Slide IDs, roles and evidence remain in work/storyline-v1.json.",
                      'iteration': n_iter, 'at': datetime.datetime.now().astimezone().isoformat(timespec='seconds'), 'slides_changed': changed, 'user_review': 'pending'}
    st_p.write_text(json.dumps(st, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    return changed


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('deck'); ap.add_argument('--n', type=int, required=True); ap.add_argument('--builder', action='store_true')
    ap.add_argument('--model', default='claude-opus-5-5'); ap.add_argument('--effort', default='max'); ap.add_argument('--note', default='')
    ap.add_argument('--reuse-design-judge'); ap.add_argument('--skip-judges', action='store_true'); ap.add_argument('--design-target', type=float, default=90)
    ap.add_argument('--judges', type=int, default=1, help='message-judge runs on the same copy dump; >1 scores the per-item median (judge_median.py)')
    ap.add_argument('--judge-model', default='claude-opus-5-5'); ap.add_argument('--judge-effort', default='max')
    a = ap.parse_args()
    deck = Path(a.deck).resolve(); qa = deck / 'deck' / 'qa'; index = deck / 'deck' / 'index.html'; work = deck / 'work'
    rec = {'n': a.n, 'kind': 'message', 'started': datetime.datetime.now().astimezone().isoformat(timespec='seconds'), 'model': a.model, 'effort': a.effort,
           'judge_model': a.judge_model, 'judge_effort': a.judge_effort, 'costs_usd': {}}
    if a.builder:
        shutil.copy(work / 'build.py', qa / f'build.before-msg-{a.n}.py')
        jm = latest(qa, 'judge-msg-*.json'); jd = latest(qa, 'judge-2*.json')
        brief = (SKILL / 'references' / 'builder-brief-message.md').read_text(encoding='utf-8')
        sm = json.loads((qa / 'score-message.json').read_text(encoding='utf-8')) if (qa / 'score-message.json').exists() else {}
        sd = json.loads((qa / 'score.json').read_text(encoding='utf-8')) if (qa / 'score.json').exists() else {}
        owned = agent_cli.user_owned(work)
        prompt = (brief + f"\n\n---\nMessage iteration {a.n}. Work folder: {deck} (skill: {SKILL}).\n"
                  f"Current message score: measured {sm.get('measured_total')}/50, judged {sm.get('judged_total')}/50, total {sm.get('total')}/100 (detail in deck/qa/score-message.json, judge evidence: {jm.name if jm else '(none)'}).\n"
                  f"Current design score: {sd.get('total')}/100 (judge evidence: {jd.name if jd else '(none)'}) Maintain a design score of at least 90.\n" + a.note +
                  (("\nPresenter-owned slides (owner: user): " + ', '.join(owned) + ". Preserve their titles, text, figures and notes.\n") if owned else '') +
                  "\nReport changed slides and wording, before/after titles and closing lines, the measured score line and the check_deck/check_layout results. The coordinator obtains independent judgments and computes the final scores.")
        try:
            env = agent_cli.run(prompt, a.model, a.effort, cwd=str(deck), role='builder', timeout=5400, add_dirs=[SKILL])
        except subprocess.TimeoutExpired:
            env = {'result': 'builder run exceeded 5400 s', 'is_error': True, 'error_text': 'timeout', 'backend': agent_cli.backend_of(a.model)}
        (qa / f'builder-msg-{a.n}.json').write_text(json.dumps(env, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        rec['costs_usd']['builder'] = env.get('total_cost_usd'); rec['builder_turns'] = env.get('num_turns'); rec['builder_report'] = (env.get('result') or '')[-3000:]
        rec['builder_backend'] = env.get('backend'); rec['builder_usage'] = env.get('usage'); rec['builder_duration_ms'] = env.get('duration_ms'); rec['user_owned'] = owned
    # rebuild from the builder script (idempotent when nothing changed) and refresh every QA artefact the judges read
    b = sh([PY, '-I', str(work / 'build.py')], cwd=str(deck)); rec['build_stdout'] = b.stdout.strip()[-200:] + b.stderr.strip()[-300:]
    cd = sh([PY, '-I', str(HERE / 'check_deck.py'), str(index)]); rec['check_deck'] = cd.stdout.strip().splitlines()[-1:] 
    cl = sh([PY, '-I', str(HERE / 'check_layout.py'), str(index), '--quiet']); rec['check_layout'] = [l for l in cl.stdout.splitlines() if 'slides ·' in l][-1:]
    sh(['sh', str(HERE / 'shots.sh'), str(index), str(qa / 'shots-full'), '1'], timeout=1200)
    sh(['sh', str(HERE / 'shots.sh'), str(index), str(qa / 'shots'), '0.5'], timeout=1200)
    sh(['sh', str(HERE / 'contact_sheet.sh'), str(qa / 'shots'), str(qa / 'contact.png'), '5'], timeout=600)
    if (work / 'fact_check.py').exists():
        sh([PY, '-I', str(work / 'fact_check.py')], cwd=str(deck))
    # design score with a fresh (or verified-reusable) design judge
    jd = None
    if a.reuse_design_judge:
        cand = Path(a.reuse_design_judge)
        meta = json.loads(cand.read_text(encoding='utf-8')) if cand.exists() else {}
        if meta.get('shots') and same_pngs(meta['shots'], qa / 'shots-full'):
            jd = cand; rec['design_judge_reused'] = str(cand)
        else:
            rec['design_judge_reused'] = f'refused: {cand.name} PNGs differ from current shots-full'
    if jd is None and not a.skip_judges:
        frozen = qa / f'judge-shots-msg-{a.n}'
        shutil.rmtree(frozen, ignore_errors=True); shutil.copytree(qa / 'shots-full', frozen)
        ts = datetime.datetime.now().strftime('%Y%m%dT%H%M%S'); jd = qa / f'judge-{ts}.json'
        j = sh([PY, '-I', str(HERE / 'judge_deck.py'), str(frozen), '--out', str(jd), '--model', a.judge_model, '--effort', a.judge_effort, '--timeout', '2400'], timeout=2700)
        rec['design_judge_stdout'] = j.stdout.strip()[-300:]
        if jd.exists():
            m = json.loads(jd.read_text(encoding='utf-8')); rec['costs_usd']['design_judge'] = m.get('cost_usd'); rec['design_judge_parse_error'] = m.get('parse_error')
    args = [PY, '-I', str(HERE / 'score_deck.py'), str(index), '--out', str(qa / 'score.json'), '--storyline', str(work / 'storyline.json'), '--frozen', str(qa / 'rubric-frozen.json')]
    if jd and Path(jd).exists():
        args += ['--judge', str(jd)]
    s = sh(args); rec['design_score_stdout'] = s.stdout.strip().splitlines()[-3:]
    sd = json.loads((qa / 'score.json').read_text(encoding='utf-8'))
    # message score with a fresh message judge
    sh([PY, '-I', str(HERE / 'deck_copy.py'), str(index), '--json', str(qa / 'copy.json'), '--text', str(qa / 'copy.txt'), '--notes', '500'])
    try:  # advisory rule self-check (builder brief section I): summary line into the record, full report into qa/copy-lint.txt
        lint = sh([PY, '-I', str(HERE / 'copy_lint.py'), '--json', str(qa / 'copy.json')], timeout=120)
        (qa / 'copy-lint.txt').write_text(lint.stdout, encoding='utf-8')
        rec['copy_lint'] = [l for l in lint.stdout.splitlines() if l.startswith('요약')][-1:]
    except (OSError, subprocess.SubprocessError) as e:
        rec['copy_lint'] = [f'copy_lint failed: {e}']
    jm = None
    if not a.skip_judges:
        ts = datetime.datetime.now().strftime('%Y%m%dT%H%M%S'); jm = qa / f'judge-msg-{ts}.json'
        n = json.loads((qa / 'copy.json').read_text(encoding='utf-8'))['n']
        judge_cmd = [PY, '-I', str(HERE / 'judge_message.py'), '--copy', str(qa / 'copy.txt'), '--context', str(deck / 'paper' / 'context-for-judge.txt'), '--contact', str(qa / 'contact.png'),
                     '--slides', str(n), '--model', a.judge_model, '--effort', a.judge_effort, '--timeout', '2400']
        if a.judges <= 1:
            j = sh(judge_cmd + ['--out', str(jm)], timeout=2700)
            rec['message_judge_stdout'] = j.stdout.strip()[-300:]
        else:
            # several independent draws on the same dump, run concurrently, then the per-item median (judge_median.py)
            run_files = [qa / f'judge-msg-{ts}-r{k + 1}.json' for k in range(a.judges)]
            procs = [subprocess.Popen(judge_cmd + ['--out', str(f)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True) for f in run_files]
            outs = []
            for p in procs:
                try:
                    outs.append(p.communicate(timeout=2700)[0].strip()[-200:])
                except subprocess.TimeoutExpired:
                    p.kill(); outs.append('timeout')
            good = [f for f in run_files if f.exists() and not json.loads(f.read_text(encoding='utf-8')).get('parse_error')]
            rec['message_judge_runs'] = {str(f.name): o for f, o in zip(run_files, outs)}
            if len(good) >= 2:
                m = sh([PY, '-I', str(HERE / 'judge_median.py'), '--out', str(jm)] + [str(f) for f in good], timeout=120)
                rec['message_judge_stdout'] = m.stdout.strip()[-300:]
            elif good:
                shutil.copy(good[0], jm); rec['message_judge_stdout'] = f'only one usable judge run ({good[0].name}); used as is'
        if jm.exists():
            m = json.loads(jm.read_text(encoding='utf-8')); rec['costs_usd']['message_judge'] = m.get('cost_usd'); rec['message_judge_parse_error'] = m.get('parse_error')
    else:
        jm = latest(qa, 'judge-msg-*.json')
    args = [PY, '-I', str(HERE / 'score_message.py'), str(index), '--out', str(qa / 'score-message.json'), '--storyline-v1', str(work / 'storyline-v1.json'),
            '--design-frozen', str(qa / 'rubric-frozen.json'), '--frozen', str(qa / 'rubric-message-frozen.json')]
    if jm and Path(jm).exists():
        args += ['--judge', str(jm)]
    s = sh(args); rec['message_score_stdout'] = s.stdout.strip().splitlines()[-3:]
    sm = json.loads((qa / 'score-message.json').read_text(encoding='utf-8'))
    rec['storyline_slides_changed'] = snapshot_storyline(deck, a.n)
    rec.update({'message_total': sm['total'], 'message_valid': sm['valid'], 'message_invalid_reason': sm['invalid_reason'], 'message_measured': sm['measured_total'], 'message_judged': sm['judged_total'],
                'design_total': sd['total'], 'design_valid': sd['valid'], 'design_invalid_reason': sd['invalid_reason'], 'design_target': a.design_target,
                'total': sm['total'], 'valid': bool(sm['valid'] and sd['valid'] and sd['total'] >= a.design_target),
                'judge_file': str(jm) if jm else None, 'design_judge_file': str(jd) if jd else None,
                'finished': datetime.datetime.now().astimezone().isoformat(timespec='seconds')})
    (qa / f'iter-msg-{a.n}.json').write_text(json.dumps(rec, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print('\n'.join(rec['message_score_stdout']))
    print(f"message iteration {a.n}: message {sm['total']}/100 (valid={sm['valid']}) · design {sd['total']}/100 (valid={sd['valid']}) · pass={rec['valid']} · costs {rec['costs_usd']}")


if __name__ == '__main__':
    main()
