"""Does the camera move smoothly? Work per frame of every move, in ms, in Chrome with the GPU and without its frame limit.
python stage_smooth.py OUTDIR NAME [WIDTH HEIGHT SCALE]      needs playwright and Google Chrome; about 3 s per move
A 60 Hz screen allows 16 ms for everything, a slower laptop needs two to three times as long as a fast one: aim below 6."""
import sys,pathlib
from playwright.sync_api import sync_playwright
LIMIT=6
def busy(ev):
    """ms the thread is at work: nested slices count once"""
    end=s=0
    for t,d in sorted(ev,key=lambda x:(x[0],-x[1])):
        if t>=end: s+=d; end=t+d
    return s/1000
def measure(f,W=1920,H=1080,D=2,moves=None):
    out=[]
    with sync_playwright() as p:
        b=p.chromium.launch(channel='chrome',headless=True,ignore_default_args=['--disable-gpu'],args=['--enable-gpu','--ignore-gpu-blocklist','--enable-gpu-rasterization','--disable-gpu-vsync','--disable-frame-rate-limit']+(['--use-angle=metal'] if sys.platform=='darwin' else []))
        pg=b.new_page(); pg.goto(f'file://{f}'); N=pg.evaluate('N'); pg.close()
        for a in moves or range(1,N):
            pg=b.new_context(viewport={'width':W,'height':H},device_scale_factor=D).new_page(); pg.goto(f'file://{f}#{a}'); pg.wait_for_timeout(1000); c=b.new_browser_cdp_session(); ev=[]; done=[]; c.on('Tracing.dataCollected',lambda e:ev.extend(e['value'])); c.on('Tracing.tracingComplete',lambda e:done.append(1))
            c.send('Tracing.start',{'transferMode':'ReportEvents','traceConfig':{'includedCategories':['toplevel','devtools.timeline','cc','__metadata']}}); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(900); c.send('Tracing.end')
            while not done: pg.wait_for_timeout(30)
            pg.context.close(); names={(e['pid'],e['tid']):e['args']['name'] for e in ev if e['name']=='thread_name'}; X=[e for e in ev if e.get('ph')=='X']; F=[e for e in X if e['name']=='ProxyMain::BeginMainFrame']; n=max(1,len(F)); th={}
            for e in X: th.setdefault(names.get((e['pid'],e['tid'])),{}).setdefault(e['pid'],[]).append((e['ts'],e.get('dur',0)))
            t=lambda k:max((busy(l) for l in th.get(k,{}).values()),default=0)/n; out.append((a,n,t('CrRendererMain'),t('CrGpuMain'),sum(e.get('dur',0) for e in X if e['name']=='Layout')/1000/n,max((e.get('dur',0)/1000 for e in F),default=0)))
        b.close()
    return out
if __name__=='__main__':
    f=pathlib.Path(sys.argv[1]).resolve()/f'{sys.argv[2]}.html'; slow=0
    for a,n,m,g,l,w in measure(f,*map(float,sys.argv[3:6])):
        bad=max(m,g)>LIMIT; slow+=bad; print(f'{a} -> {a+1}: page {m:.1f} ms (layout {l:.1f}), drawing {g:.1f} ms, longest frame {w:.0f} ms, {n} frames'+('   SLOW' if bad else ''),flush=True)
    print(f'{slow} slow moves'); sys.exit(bool(slow))
