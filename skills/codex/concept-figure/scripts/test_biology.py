"""Offline tests of the biology tools. Run from concept-figure/scripts:
uv run --no-project --with moderngl,scipy,scikit-image,gemmi,numpy python test_biology.py"""
import contextlib, io, pathlib, subprocess, sys, tempfile, unittest
import numpy as np
from ink import rot, svg
from inline_svg import inline
from protein import Scene

HERE = pathlib.Path(__file__).parent


def ball(centre, n=900, r=14, seed=0):
    """an uneven ball of atoms, flattened and with a knob so that a mirror image differs from a rotation"""
    g = np.random.default_rng(seed); q = g.normal(size=(n, 3)); q *= (r * g.random(n) ** (1 / 3) / np.linalg.norm(q, axis=1))[:, None]
    q *= (1, .8, .6); q[:80] = q[:80] * .3 + (r, 5, 4); return q + centre


def pair():
    """two bodies whose closest atoms are 2.6 A apart, as in a deposited hydrogen bond"""
    a, b = ball((0, 0, 0)), ball((0, 60, 0), seed=1); s = Scene(); s.add('b', 'b', b, '#c98b5e'); s.add('a', 'a', a, '#8fb3c9')
    s.dock('b', 'a', (0, -1, 0), gap=2.6); placed = s.xyz('b').copy()
    t = Scene(); t.add('a', 'a', a, '#8fb3c9'); t.add('b', 'b', placed, '#c98b5e'); return t


def report(s, **k):
    with contextlib.redirect_stdout(io.StringIO()): return s.report(**k)


class SceneChecks(unittest.TestCase):
    def test_deposited_contact_is_not_a_clash(self):
        s = pair(); self.assertEqual(report(s), [])
        for b in s.body: s.move(b, rot(30, 40, 10), (5, -9, 3), about=(0, 0, 0))
        self.assertEqual(report(s), [])

    def test_same_distance_after_a_move_is_a_clash(self):
        s = pair(); s.move('b', t=(0, 80, 0)); s.dock('b', 'a', (.05, -1, 0), gap=2.6)
        self.assertTrue(any('clash' in x for x in report(s)))

    def test_overlap_without_any_move_is_a_clash(self):
        s = Scene(); s.add('a', 'a', ball((0, 0, 0)), '#8fb3c9'); s.add('b', 'b', ball((0, 0, 0), seed=1), '#c98b5e')
        self.assertTrue(any('clash' in x for x in report(s)))

    def test_mirror_image(self):
        s = pair()
        for b in s.body: s.move(b, np.diag([1, 1, -1.]), about=(0, 0, 0))
        self.assertEqual(sum('mirror' in x for x in report(s)), 2)

    def test_missing_contact(self):
        s = pair(); s.move('b', t=(0, 30, 0)); self.assertTrue(any('should touch' in x for x in report(s, contacts=[('a', 'b')])))


class Drawing(unittest.TestCase):
    def test_draw_passes_svg_check_allows_cutout_image_and_rejects_foreign_object(self):
        s = pair(); s.add('c', 'c', ball((40, 0, 0), seed=2), '#7aa89a'); s.add('d', 'd', ball((-45, 0, 0), seed=3), '#b9a7c9')
        body, px = s.draw(size=(800, 500)); x, y = px([(0, 0, 0)])[0]; self.assertTrue(0 < x < 800 and 0 < y < 500)
        with tempfile.TemporaryDirectory() as d:
            cases = (
                ('good', '', 0),
                ('cutout', '<image href="data:image/png;base64,AA=="/>', 0),
                ('bad', '<foreignObject width="10" height="10"/>', 1),
            )
            for name, extra, code in cases:
                f = pathlib.Path(d, name + '.svg'); f.write_text(svg(body + extra, 800, 500, bg='none'))
                r = subprocess.run([sys.executable, str(HERE / 'check_svg.py'), str(f)], capture_output=True, text=True); self.assertEqual(r.returncode, code, r.stdout + r.stderr)


    def test_two_drawings_share_one_page(self):
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d, 'a.svg'); f.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 100"><rect id="paper" width="200" height="100" fill="#FBFCFC"/><clipPath id="c"><path d="M0 0H9V9z"/></clipPath><g id="cell" clip-path="url(#c)"><path d="M0 0H5"/></g></svg>')
            one, two = inline(f, 'one', (10, 20, 100, 100)), inline(f, 'two')
        self.assertNotIn('paper', one); self.assertIn('url(#one-c)', one); self.assertIn('id="two-cell"', two); self.assertIn('translate(10.00 45.00) scale(0.50000)', one)


if __name__ == '__main__':
    unittest.main()
