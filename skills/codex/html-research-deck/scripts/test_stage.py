#!/usr/bin/env python3
"""A tiny carrying-picture deck, built and photographed: the reported defects of the first trial must not come back. Needs Chrome and uv; about 30 s."""
import os, re, shutil, subprocess, sys, tempfile, unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
UV = ['uv', 'run', '--no-project', '--with', 'pillow,numpy', 'python']
CHROME = next((c for c in (os.environ.get('CHROME'), '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', *map(shutil.which, ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser'))) if c and os.access(c, os.X_OK)), None)
WORLD = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080"><g id="row"><path d="M-900 500H2800V760H-900Z" fill="#A9C3C4"/></g>
<g id="thing" data-on="1 3"><path d="M700 300H1000V600H700Z" fill="#F2693B"/></g><g id="late" data-on="2" data-from="0 -200"><path d="M1200 300H1500V600H1200Z" fill="#0F7D8C"/></g></svg>'''
BUILD = '''from stage import *
d = Deck({folder!r}, 'talk', 'Test', lang='en', motion={motion}); d.level('world', 'art/world.svg')
s = d.slide('A row of things', 'All of it', view=('world', 960, 540, 1920)); s.label('thing', part=(850, 330), at=(1200, 260)); s.add('<rect x="900" y="900" width="60" height="60" fill="#000000"/>', '<rect x="0" y="1000" width="1920" height="80" fill="#FFFFFF"/>'); s.cite('Schematic.')
s = d.slide('One is gone', 'It turns up later', view=('world', 1200, 540, 1100)); s.cite('Schematic.')
s = d.slide('It is put back', 'Before the design', view=('world', 960, 540, 1920)); s.cite('Schematic.')
{extra}
d.save()
'''
# the first arrow stands 30 px from both squares, the second leaves from empty space
ARROWS = """s.add('<rect x="200" y="640" width="60" height="60" fill="#0F7D8C"/><rect x="560" y="640" width="60" height="60" fill="#0F7D8C"/>', arrow(290, 670, 530, 670))
s.add('<rect x="1200" y="900" width="60" height="60" fill="#0F7D8C"/>', arrow(960, 930, 1170, 930))"""
BALLS = 'for i in range(4): s.add(ln(300, 800 + 50 * i, 700 + 60 * i, 800 + 50 * i, OBJ, 4), dot(700 + 60 * i, 800 + 50 * i, OBJ, 12))'


LETTERS = ''.join(f'<text x="{40 + 180 * (i % 10)}" y="{60 + 60 * (i // 10)}" font-size="{14 + i % 17}" font-weight="{430 + 30 * (i % 11)}">세포 cell {i}</text>' for i in range(160))      # many sizes and weights, as on real slides


def make(root, extra='', motion=True, world=WORLD):
    subprocess.run([sys.executable, HERE / 'new_stage.py', root, '--name', 'talk', '--title', 'Test', '--lang', 'en'], check=True, capture_output=True)
    (root / 'art/world.svg').write_text(world); (root / 'src/build.py').write_text(BUILD.format(folder=str(root), extra=extra, motion=motion))
    subprocess.run([sys.executable, '-c', f"import sys,runpy; sys.path.insert(0,{str(root / 'kit')!r}); runpy.run_path({str(root / 'src/build.py')!r})"], check=True, capture_output=True)


def pixels(png, *points):
    code = 'import sys;from PIL import Image;a=Image.open(sys.argv[1]).convert("RGB");print(*["%02x%02x%02x"%a.getpixel(tuple(map(int,p.split(",")))) for p in sys.argv[2:]])'
    return subprocess.run(UV + ['-c', code, png, *points], check=True, capture_output=True, text=True).stdout.split()


@unittest.skipUnless(CHROME and shutil.which('uv'), 'needs Chrome and uv')
class StageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp()).resolve(); cls.good, cls.bad, cls.calm = cls.tmp / 'good', cls.tmp / 'bad', cls.tmp / 'calm'; make(cls.good); make(cls.bad, BALLS + '\n' + ARROWS); make(cls.calm, motion=False)

        def check(root):
            subprocess.run([root / 'kit/stage_shot.sh', root, 'talk', '1', '2', '3', *(['1.2', '1.5'] if root == cls.good else [])], check=True, capture_output=True)
            return subprocess.run(UV + [root / 'kit/stage_check.py', root, 'talk'], capture_output=True, text=True)

        def shot(name, page, size, ms):
            subprocess.run([CHROME, '--headless=new', '--no-first-run', '--hide-scrollbars', f'--user-data-dir={cls.tmp}/u-{name}', f'--window-size={size}', f'--virtual-time-budget={ms}', f'--screenshot={cls.tmp}/{name}.png', f'file://{page}'], capture_output=True, timeout=60)

        def pressed(root, name):      # the page a moment after a real key press
            page = root / 'pressed.html'; page.write_text((root / 'talk.html').read_text() + "<script>setTimeout(()=>dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight'})),300)</script>"); shot(name, page, '1920,1080', 400)
        with ThreadPoolExecutor(2) as pool:
            jobs = [pool.submit(check, cls.good), pool.submit(shot, 'tall', f'{cls.good}/talk.html#2', '1000,1200', 3000), pool.submit(pressed, cls.good, 'moving'), pool.submit(pressed, cls.calm, 'calm')]; cls.r_good = [j.result() for j in jobs][0]
        cls.r_bad = check(cls.bad)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_clean_deck_passes(self):
        self.assertEqual(self.r_good.returncode, 0, self.r_good.stdout + self.r_good.stderr)

    def test_ball_and_stick_plot_is_an_error(self):
        self.assertIn('ball-and-stick', self.r_bad.stdout); self.assertNotEqual(self.r_bad.returncode, 0)

    def test_an_arrow_from_empty_space_is_reported_and_an_even_one_is_not(self):
        self.assertIn('arrow from (960,930)', self.r_bad.stdout); self.assertNotIn('arrow from (290,670)', self.r_bad.stdout)

    def test_elements_follow_their_slides(self):
        for k, thing in ((1, 'f2693b'), (2, 'ffffff')):
            self.assertEqual(pixels(self.good / f'out/talk-{k}.png', '850,480' if k == 1 else '250,170')[0], thing)

    def test_nothing_shows_outside_the_stage_in_a_tall_window(self):
        a, b, inside = pixels(self.tmp / 'tall.png', '500,60', '500,1140', '20,620')      # the row of the drawing runs far past the stage
        self.assertEqual((a, b), ('e9edee', 'e9edee')); self.assertEqual(inside, 'a9c3c4')

    def test_words_ride_with_the_picture_and_are_gone_halfway(self):
        early, = pixels(self.good / 'out/talk-1.2.png', '894,935')      # left of the square's own place, where the zoom has carried it
        self.assertNotEqual(early, 'ffffff'); self.assertEqual(pixels(self.good / 'out/talk-1.5.png', '894,935', '930,935'), ['ffffff'] * 2)

    def test_source_line_stays_above_a_calm_area_drawn_by_hand(self):
        code = 'import sys;from PIL import Image;print(min(Image.open(sys.argv[1]).convert("L").crop((105,1030,300,1056)).getextrema()))'
        self.assertLess(int(subprocess.run(UV + ['-c', code, self.good / 'out/talk-1.png'], check=True, capture_output=True, text=True).stdout), 200)

    def test_lettering_in_the_picture_does_not_slow_a_move(self):      # a new font for every size and weight on every frame took 15 to 20 ms, and the talk stuttered
        root = self.tmp / 'letters'; make(root, world=WORLD.replace('</svg>', LETTERS + '</svg>')); r = subprocess.run(['uv', 'run', '--no-project', '--with', 'playwright', 'python', HERE / 'stage_smooth.py', root, 'talk'], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_without_motion_the_next_slide_is_there_at_once(self):
        self.assertEqual(pixels(self.tmp / 'calm.png', '850,480', '930,935'), ['a9c3c4', 'ffffff']); self.assertEqual(pixels(self.tmp / 'moving.png', '850,480'), ['f2693b'])


if __name__ == '__main__':
    unittest.main()
