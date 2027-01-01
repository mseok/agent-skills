"""stage_check.py OUTDIR NAME : measures every slide. Errors: text off the stage or overlapping, type under 22 px, ball-and-stick plots, live page and PDF page that differ.
Warnings, to be judged by eye: labels lying on strokes, an arrow much closer to one thing than to the other, a large empty area, many words. Run stage_shot.sh first."""
import sys,shutil,subprocess,tempfile,pathlib,json,re,html,os
import numpy as np
from PIL import Image,ImageDraw
D=pathlib.Path(sys.argv[1]).resolve(); N=sys.argv[2]; C=next((c for c in (os.environ.get('CHROME'),'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',*map(shutil.which,('google-chrome','google-chrome-stable','chromium','chromium-browser'))) if c and os.access(c,os.X_OK)),'') or sys.exit('Chrome not found (set CHROME=...)')
F=sorted((D/'slides').glob(f'{N}-*.svg'),key=lambda f:int(f.stem.rsplit('-',1)[1])); S=[f.read_text() for f in F]; face=re.search(r'<style>.*?</style>',S[0],re.S)[0]
def page(css='',js='',part=S): return f'<!doctype html><meta charset="utf-8">{face}<style>body{{margin:0;overflow:hidden}}body>svg{{display:block;width:1920px;height:1080px;overflow:hidden}}{css}</style>'+''.join(re.sub(r'<style>.*?</style>','',s,flags=re.S) for s in part)+js
JS="""<script>document.fonts.ready.then(()=>{const R=[];document.querySelectorAll('body>svg').forEach((s,k)=>{const y0=1080*k,T=[],B=[],L=[],A=[];const vis=e=>{for(let x=e;x&&x!=s;x=x.parentNode){if(x.style&&x.style.opacity==='0')return false}return !e.closest('clipPath,defs,mask')};
s.querySelectorAll('text').forEach(e=>{const r=e.getBoundingClientRect();if(!vis(e)||!r.width||!e.textContent.trim()||r.right<0||r.left>1920||r.bottom<y0||r.top>y0+1080)return;const m=e.getScreenCTM();T.push({s:e.textContent.trim(),x0:r.left,x1:r.right,y0:r.top-y0,y1:r.bottom-y0,f:parseFloat(getComputedStyle(e).fontSize)*Math.hypot(m.a,m.b),src:e.classList.contains('src'),ttl:e.classList.contains('ttl'),rot:Math.abs(m.b)>.01,w:e.parentNode!==s})});
s.querySelectorAll('circle').forEach(e=>{const r=e.getBoundingClientRect();if(vis(e)&&r.width>=10&&r.width<=40)B.push([(r.left+r.right)/2,(r.top+r.bottom)/2-y0,r.width/2])});
s.querySelectorAll('line,path').forEach(e=>{if(!vis(e)||e.getAttribute('fill')&&e.getAttribute('fill')!='none'&&e.tagName=='path')return;const r=e.getBoundingClientRect(),w=parseFloat(getComputedStyle(e).strokeWidth)||0;if(r.width>=40&&r.height<=Math.max(2,w+1))L.push([r.left,r.right,(r.top+r.bottom)/2-y0])});
s.querySelectorAll('path,line,polyline').forEach(e=>{const h=e.nextElementSibling,mk=e.getAttribute('marker-end'),hd=h&&h.tagName=='path'&&/^M[^MCQ]+L[^MCQ]+L[^MCQ]+z\s*$/i.test(h.getAttribute('d')||'')&&h.getAttribute('fill')!='none'&&h.getAttribute('fill')==e.getAttribute('stroke');if(!vis(e)||e.getAttribute('fill')!='none'&&e.tagName!='line'||!(mk||hd))return;
const m=e.getScreenCTM(),n=e.getTotalLength(),at=q=>{const p=new DOMPoint(q.x,q.y).matrixTransform(m);return[p.x,p.y-y0]},P=[...Array(41).keys()].map(i=>at(e.getPointAtLength(n*i/40)));let tip=P[40];if(hd)tip=at(h.getPointAtLength(0));A.push({P:[...P,tip],w:(parseFloat(getComputedStyle(e).strokeWidth)||1)*Math.hypot(m.a,m.b)})});R.push({T,B,L,A})});
const p=document.createElement('pre');p.id='RES';p.textContent=JSON.stringify(R);document.body.append(p)})</script>"""
def chrome(d,h,*a): return subprocess.run([C,'--headless=new','--no-first-run','--hide-scrollbars',f'--user-data-dir={d}/u{len(a[-1])%7}',f'--window-size=1920,{h}','--virtual-time-budget=6000',*a],capture_output=True,text=True,timeout=110).stdout
def gaps(Z,gc,a,far=160):
    """how far an arrow stands from the next drawn thing at its start and at its head, in px"""
    P=[tuple(p) for p in a['P']]; own=Image.new('L',(1920,1080)); d=ImageDraw.Draw(own); r=a['w']*2.2+3; d.line(P,fill=1,width=int(2*r)+1); [d.ellipse((x-r,y-r,x+r,y+r),fill=1) for x,y in (P[0],P[-1])]; I=(np.abs(Z-gc).max(2)>14)&(np.asarray(own)==0); out=[]
    for x,y in (P[0],P[-1]):
        x0,y0=max(0,int(x)-far),max(0,int(y)-far); yy,xx=np.nonzero(I[y0:int(y)+far,x0:int(x)+far]); out.append(min(far,np.hypot(xx+x0-x,yy+y0-y).min()) if len(xx) else far)
    return out
def shots(css):
    out=[]
    for i in range(0,len(S),6):
        with tempfile.TemporaryDirectory() as d: p=pathlib.Path(d,'p.html'); p.write_text(page(css,'',S[i:i+6])); n=len(S[i:i+6]); chrome(d,1080*n,f'--screenshot={d}/p.png',f'file://{p}'); A=np.asarray(Image.open(f'{d}/p.png').convert('RGB')).astype(int); out+=[A[1080*j:1080*(j+1)] for j in range(n)]
    return out
with tempfile.TemporaryDirectory() as d: p=pathlib.Path(d,'p.html'); p.write_text(page('',JS)); m=re.search(r'<pre id="RES">(.*?)</pre>',chrome(d,1080*len(S),'--dump-dom',f'file://{p}'),re.S)
if not m: sys.exit('could not read the slides')
bare,full=shots('text{visibility:hidden}'),shots(''); bad=0
for k,(R,A,Z) in enumerate(zip(json.loads(html.unescape(m[1])),bare,full),1):
    e,w=[],[]; T=R['T']; at=lambda a:f"'{a['s'][:40]}' at ({a['x0']:.0f},{a['y0']:.0f})"
    for i,a in enumerate(T):
        if a['x0']<60 or a['x1']>1860 or a['y0']<40 or a['y1']>1068: (w if a['w'] else e).append(('lettering of the picture cut by the edge: ' if a['w'] else 'off the stage: ')+at(a))
        if a['f']<21.5 and not a['src'] and len(a['s'])>2: e.append(f"type {a['f']:.0f} px: "+at(a))
        for b in T[i+1:]:
            if min(a['x1'],b['x1'])-max(a['x0'],b['x0'])>3 and min(a['y1'],b['y1'])-max(a['y0'],b['y0'])>max(3,.2*min(a['f'],b['f'])) and not a['rot'] and not b['rot']: e.append(f'text overlap: {at(a)} x {at(b)}')
    ball=lambda x,y:any(abs(c[1]-y)<=2 and abs(c[0]-x)<=c[2]+2 for c in R['B']); two,one=set(),{}
    for x0,x1,y in R['L']:
        a,b=ball(x0,y),ball(x1,y)
        if a and b: two.add(round(y/4))
        elif a or b: one.setdefault(round((x1 if a else x0)/4),set()).add(round(y/4))
    if max([len(two)]+[len(v) for v in one.values()])>=3: e.append('horizontal ball-and-stick plot')
    g=A.mean(2); G=np.maximum(np.abs(np.diff(g,axis=1,append=g[:,-1:])),np.abs(np.diff(g,axis=0,append=g[-1:])))>12
    for a in T:
        h=a['y1']-a['y0']; c=G[max(0,int(a['y0']+h*.18)):int(a['y1']-h*.18),max(0,int(a['x0'])):int(a['x1'])]
        if c.size and c.mean()>.012 and not a['rot']: w.append(f'label on strokes ({c.mean():.2f}): '+at(a))
    gr=re.search(r'<rect width="1920" height="1080" fill="#(\w{6})"',S[k-1])[1]; gc=np.array([int(gr[i:i+2],16) for i in (0,2,4)]); I=(np.abs(Z-gc).max(2)>7)[200:1020,100:1820]; I=I[:820//20*20,:1720//20*20].reshape(41,20,86,20).any((1,3)); H=np.zeros(86,int); best=(0,)
    for y in range(41):
        H=np.where(I[y],0,H+1)
        for x in range(86):
            mn=99
            for x2 in range(x,86):
                mn=min(mn,H[x2])
                if not mn: break
                if mn*(x2-x+1)>best[0]: best=(mn*(x2-x+1),100+20*x,200+20*(y-mn+1),20*(x2-x+1),20*mn)
    if best[0]>.2*41*86: w.append(f'empty area {100*best[0]/(41*86):.0f}% at x {best[1]} y {best[2]} size {best[3]}x{best[4]}')
    for a in R['A']:
        if all(0<x<1920 and 0<y<1080 for x,y in a['P']):
            u,v=gaps(Z,gc,a)
            if abs(u-v)>36: w.append(f"arrow from ({a['P'][0][0]:.0f},{a['P'][0][1]:.0f}) to ({a['P'][-1][0]:.0f},{a['P'][-1][1]:.0f}) stands {u:.0f} px from the nearest thing at its start and {v:.0f} px at its head")
    n=sum(len(a['s'].split()) for a in T if not a['src'])
    if n>60: w.append(f'{n} words')
    q=D/'out'/f'{N}-{k}.png'
    if not q.exists(): w.append('no live picture: run stage_shot.sh')
    else:
        v=np.abs(np.asarray(Image.open(q).convert('RGB')).astype(int)-Z).mean()
        if v>1.5: e.append(f'live page and PDF page differ (mean {v:.1f}); rebuild, then stage_shot.sh again')
    bad+=len(e); print(f'slide {k}: {n} words, largest empty area {100*best[0]/(41*86):.0f}%'); [print('  ERROR',x) for x in e]; [print('  warn ',x) for x in w]
print('errors',bad); sys.exit(bad>0)
