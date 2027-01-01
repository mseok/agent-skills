#!/usr/bin/env python3
"""check_window.py must see a stage that a narrow window cuts, and pass the same deck when the stage is scaled to fit. Needs Chrome and uv; about 10 s."""
import subprocess, tempfile, unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGE = '''<!doctype html><meta charset="utf-8"><style>html,body{margin:0;height:100%%;overflow:hidden;background:#fff}
#v{position:fixed;inset:0;%s}#s{width:1920px;height:1080px;overflow:hidden;position:%s}section{position:absolute;inset:0;display:none}section.on{display:block}
i{position:absolute;width:420px;height:260px;background:#0F7D8C}</style><div id="v"><div id="s"><section class="on"><i style="left:60px;top:60px"></i><i style="right:60px;bottom:60px"></i></section>
<section><i style="right:60px;top:60px"></i></section></div></div>%s<script>const S=[...document.querySelectorAll('section')],s=document.getElementById('s');let k=0;
function fit(){const z=Math.min(innerWidth/1920,innerHeight/1080);s.style.transform='%s scale('+z+')'}addEventListener('resize',fit);fit();
addEventListener('keydown',e=>{if(e.key=='ArrowRight'){S[k].classList.remove('on');k=Math.min(k+1,S.length-1);S[k].classList.add('on')}})</script>'''
FIT = ('', 'absolute;left:50%;top:50%', '', 'translate(-50%,-50%)')
SHRUNK = ('display:flex;align-items:center;justify-content:center', 'relative', '', '')      # a flex child narrower than its 1920 px: the right side was lost on a laptop
BESIDE = (*FIT[:2], '<b style="position:fixed;left:40%;top:0;width:200px;height:20px;background:#D1495B"></b>', FIT[3])


def run(root, name, parts):
    page = root / f'{name}.html'; page.write_text(PAGE % parts)
    return subprocess.run(['uv', 'run', '--no-project', '--with', 'playwright,pillow,numpy', 'python', HERE / 'check_window.py', page], capture_output=True, text=True, timeout=90)


class WindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as d, ThreadPoolExecutor(3) as pool:
            cls.fit, cls.shrunk, cls.beside = pool.map(lambda x: run(Path(d), *x), (('fit', FIT), ('shrunk', SHRUNK), ('beside', BESIDE)))

    def test_a_stage_that_fits_passes_on_both_slides(self):
        self.assertEqual(self.fit.returncode, 0, self.fit.stdout + self.fit.stderr); self.assertIn('2 states', self.fit.stdout)

    def test_a_cut_stage_is_an_error(self):
        self.assertEqual(self.shrunk.returncode, 1, self.shrunk.stdout + self.shrunk.stderr); self.assertIn('cut, shifted or squeezed', self.shrunk.stdout)

    def test_something_beside_the_stage_is_an_error(self):
        self.assertEqual(self.beside.returncode, 1, self.beside.stdout + self.beside.stderr); self.assertIn('outside the stage', self.beside.stdout)


if __name__ == '__main__':
    unittest.main()
