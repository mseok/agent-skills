#!/usr/bin/env python3
"""check_storyline.py accepts a brief-driven approval (basis = "brief") without an invented timestamp, and still rejects a missing reference."""
import json, subprocess, sys, tempfile, unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / 'check_storyline.py'


def run(snapshot):
    with tempfile.TemporaryDirectory() as td:
        p = Path(td, 's.json')
        p.write_text(json.dumps(snapshot))
        digest = subprocess.run([sys.executable, str(SCRIPT), str(p), '--digest'], capture_output=True, text=True).stdout.strip().split()[-1]
        snapshot['approval']['flow_sha256'] = digest
        p.write_text(json.dumps(snapshot))
        return subprocess.run([sys.executable, str(SCRIPT), str(p)], capture_output=True, text=True)


def base(approval):
    return {'presentation_id': 'x', 'status': 'approved', 'brief': {'language': 'English'}, 'approval': approval,
            'slides': [{'id': 's1', 'role': 'setup', 'title': 'T', 'message': 'm', 'evidence': [], 'visual': 'v'}]}


class BriefApprovalTests(unittest.TestCase):
    def test_brief_basis_without_date_passes(self):
        r = run(base({'user_reference': 'brief.json', 'basis': 'brief'}))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_missing_reference_fails(self):
        r = run(base({'basis': 'brief'}))
        self.assertNotEqual(r.returncode, 0)


class PictureTests(unittest.TestCase):
    def snap(self, brief, *slides):
        s = base({'user_reference': 'brief.json', 'basis': 'brief'})
        s['brief'].update(layout='picture', **brief)
        s['slides'] = [dict(s['slides'][0], id=f's{i}', **x) for i, x in enumerate(slides)]
        return run(s)

    def test_picture_with_stops_and_one_plain_slide_passes(self):
        r = self.snap({'picture': 'a row of blocks'}, {'stop': 'whole row', 'change': 'start'}, {'stop': 'third block', 'change': 'it is gone'}, {'plain': True})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_missing_picture_stop_or_too_many_plain_slides_fail(self):
        stop = {'stop': 'a', 'change': 'b'}
        for brief, slides in (({}, [stop]), ({'picture': 'p'}, [stop, {'stop': 'a'}]), ({'picture': 'p'}, [stop, {'plain': True}, {'plain': True}])):
            self.assertNotEqual(self.snap(brief, *slides).returncode, 0)


if __name__ == '__main__':
    unittest.main()
