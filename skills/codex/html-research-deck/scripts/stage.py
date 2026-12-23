"""stage.py: a talk drawn on one carrying picture. Slides are stops of a camera inside it, plus labels and results laid over it.

    from stage import *
    d=Deck('/abs/out','name','Window title',lang='ko')                   # motion=False: slides change at once, without any movement
    d.level('cell','art/cell.svg',ground='#FFFFFF')                      # the outermost picture; its own viewBox units
    d.level('pocket','art/pocket.svg',on='cell',at=(820,410,60))         # sits inside 'cell' at x,y with width 60 (cell units)
    s=d.slide('Title','one line under it',view=('cell',800,500,1600))    # what the stage shows: level, centre x, centre y, width in that level's units
    s.label('BCL-2',part=(820,410),at=(1330,400))                        # name at stage position `at`, leader ends exactly on the part (level units)
    s.add(t(1300,700,'48 nM',72,ACC,700)); s.cite('Souers 2013'); s.note('...')
    d.save()

Stage 1920x1080, y down. s.px(x,y[,level]) turns level units into stage positions. d.keep([1,2],svg) holds one overlay still over several slides that share one view.
A slide without view is a plain slide on its ground. Pictures are SVG files; ids are kept apart for you.
Inside a picture: data-on="1 3" shows an element only on those slides, data-soft="2" fades it to a quarter there.
data-from="60 -80" on such an element (a <g> without its own transform) lets it fly in from that offset and leave to it.
In a move the words belong to the picture: names, numbers and leaders ride along with it while they fade, the picture changes on the way, and the new words
settle in as the camera stops. Title, subtitle, source line and the calm side stay where they are and only fade. data-when="start" lets an element leave with
the first step, for anything that would lie under the new words or in the way of the zoom. <text data-on="..."> inside a picture keeps time with the other words.
Best is one world: one level, every slide a camera inside it. Use a second level only when the scales are more than about 20 apart.
s.quiet('left',760) lays a calm reading side over a close-up.
At rest only the level named in view is shown; also={'cell':.3} keeps another one visible at that strength.
Draw the small version of a level into its parent at the same place, so the zoom has something to grow out of.
Output: name.html (arrows, space, click, swipe; N notes; F full screen; M movement on or off), slides/name-k.svg, name-print.html for the PDF.
"""
import base64,html,json,math,pathlib,re
from inline_svg import inline
K=pathlib.Path(__file__).resolve().parent
PAPER='#FFFFFF'; INK='#0E2A33'; MID='#50707A'; SOFT='#A3B6BC'; HAIR='#DBE6E8'; WASH='#ECF4F5'      # ground, text, context
ACC='#F2693B'; OBJ='#0F7D8C'; AUX='#E8B13F'                                                            # the point; the thing studied; a third thing
SERIES=['#0D4A66','#1B8D9B','#58B79C','#A8C76A','#EBB24C']; RAMP=['#1F6A82','#57A6AF','#A2D1C7','#DCEACF','#FCFBF2']
def _h(c): c=c.lstrip('#'); return [int(c[i:i+2],16) for i in (0,2,4)]
def mix(c,a,b=PAPER): return '#%02x%02x%02x'%tuple(round(x*a+y*(1-a)) for x,y in zip(_h(c),_h(b)))      # c at strength a on b
def deep(c,k=.42): return mix(INK,k,c)
def ramp(v,cs=RAMP): v=max(0.,min(1.,v))*(len(cs)-1); i=min(int(v),len(cs)-2); return mix(cs[i+1],v-i,cs[i])
def t(x,y,s,size=26,fill=INK,w=450,a='start',extra=''): return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" font-weight="{w}" text-anchor="{a}" {extra}>{s}</text>'
def ln(x1,y1,x2,y2,c=INK,w=2,extra=''): return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" {extra}/>'
def path(p,c,w=3,extra=''): return '<path d="M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in p)+f'" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'
def dot(x,y,c,r=8,ring=PAPER): return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}" stroke="{ring}" stroke-width="3"/>'
def arrow(x1,y1,x2,y2,c=INK,w=4,bend=0.):
    """one smooth arrow with its head on the tangent; bend is the sideways bulge as a share of the length"""
    dx,dy=x2-x1,y2-y1; L=math.hypot(dx,dy); mx,my=(x1+x2)/2-dy*bend,(y1+y2)/2+dx*bend; ux,uy=x2-mx,y2-my; q=math.hypot(ux,uy); ux/=q; uy/=q; h=w*3.6; bx,by=x2-ux*h,y2-uy*h
    return f'<path d="M{x1:.1f} {y1:.1f} Q{mx:.1f} {my:.1f} {bx:.1f} {by:.1f}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/><path d="M{x2:.1f} {y2:.1f} L{bx-uy*h*.5:.1f} {by+ux*h*.5:.1f} L{bx+uy*h*.5:.1f} {by-ux*h*.5:.1f} z" fill="{c}"/>'
def photo(file,x,y,w,h,r=0):
    """a real image or sample (never a drawing), embedded"""
    b=pathlib.Path(file).read_bytes(); m='png' if b[:4]==b'\x89PNG' else 'jpeg'; i=f'c{abs(hash((str(file),x,y)))%10**8}'
    return f'<clipPath id="{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath><image clip-path="url(#{i})" href="data:image/{m};base64,{base64.b64encode(b).decode()}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>'

class Slide:
    dark=False
    def __init__(s,d,k,title,sub,view,ground,also): s.d,s.k,s.view,s.ground,s.also,s.o,s.n,s.title=d,k,view,ground,also or {},[],'',title; s.o.append(t(110,118,title,56,INK,680,extra='letter-spacing="-1.2" class="ttl"')+(t(110,168,sub,28,MID,430,extra='class="sub"') if sub else ''))
    def add(s,*x): s.o+=x; return s
    def note(s,x): s.n=x; return s
    def cite(s,x,on=None):
        """the source line. on: the colour under it when the picture reaches the bottom of the page; line and page number turn dark and the line gets an edge in that colour"""
        s.dark=bool(on); return s.add(t(110,1050,x,17,'#1F4550' if on else '#6E8189',560 if on else 430,extra='class="src"'+(f' stroke="{on}" stroke-width="7" stroke-linejoin="round" paint-order="stroke"' if on else '')))
    def px(s,x,y,level=None):
        a=s.d.L[level or s.view[0]]; cx,cy,w=s.d.root(s.view); k=1920/w; return 960+(a['x']+a['s']*x-cx)*k,540+(a['y']+a['s']*y-cy)*k
    def quiet(s,side='left',w=760,op=.96):
        """a calm reading side over a close-up: the ground colour fading into the picture; side is left, right, top or bottom"""
        i=f'q{s.k}{side}{int(w)}'; v={'left':(0,0,w,1080,'x1="0" x2="1"'),'right':(1920-w,0,w,1080,'x1="1" x2="0"'),'top':(0,0,1920,w,'x1="0" x2="0" y1="0" y2="1"'),'bottom':(0,1080-w,1920,w,'x1="0" x2="0" y1="1" y2="0"')}[side]
        s.o.insert(0,f'<linearGradient id="{i}" {v[4]}><stop offset="0" stop-color="{s.ground}" stop-opacity="{op}"/><stop offset=".62" stop-color="{s.ground}" stop-opacity="{op*.9:.2f}"/><stop offset="1" stop-color="{s.ground}" stop-opacity="0"/></linearGradient><rect x="{v[0]-3}" y="{v[1]-3}" width="{v[2]+6}" height="{v[3]+6}" fill="url(#{i})" class="calm"/>'); return s
    def label(s,name,part,at,sub='',level=None,fill=INK,size=28,a=None):
        x,y=s.px(*part,level); X,Y=at; a=a or ('start' if X>=x else 'end'); g=10 if a=='start' else -10
        return s.add(ln(X-g if a!='middle' else X,Y-size*.33,x,y,fill,2),f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{fill}" stroke="{PAPER}" stroke-width="2"/>',t(X,Y,name,size,fill,640,a),t(X,Y+size*1.15,sub,22,MID,430,a) if sub else '')

class Deck:
    def __init__(d,out,name,head,lang='ko',motion=True): d.D=pathlib.Path(out).resolve(); d.name,d.head,d.lang,d.motion,d.L,d.S,d.k=name,head,lang,motion,{},[],[]
    def level(d,name,file,on=None,at=None,ground=PAPER):
        f=pathlib.Path(file); f=f if f.is_absolute() else d.D/f; x,y,w,h=map(float,re.search(r'viewBox="([^"]+)"',f.read_text())[1].replace(',',' ').split()); p=d.L[on] if on else dict(x=0,y=0,s=1); q=at or (x,y,w); s=q[2]/w
        d.L[name]=dict(x=p['x']+p['s']*(q[0]-x*s),y=p['y']+p['s']*(q[1]-y*s),s=p['s']*s,g=inline(f,name),ground=ground)
    def root(d,v): a=d.L[v[0]]; return a['x']+a['s']*v[1],a['y']+a['s']*v[2],a['s']*v[3]
    def slide(d,title,sub='',view=None,ground=None,also=None): s=Slide(d,len(d.S)+1,title,sub,view,ground or (d.L[view[0]]['ground'] if view else PAPER),also); d.S.append(s); return s
    def keep(d,on,svg): d.k.append((list(on),svg))
    def _over(d,k): return ''.join(x for on,x in d.k if k in on)+''.join(d.S[k-1].o)
    def _lev(d,s):
        out=''
        for n,a in d.L.items():
            o=1 if s.view and n==s.view[0] else s.also.get(n,0)
            if not o or not s.view: continue
            cx,cy,w=d.root(s.view); k=1920/w; g=re.sub(r'<(\w+)((?:[^<>]*?\s)?)data-(on|soft)="([\d ]+)"',lambda m:f'<{m[1]}{m[2]}data-{m[3]}="{m[4]}" '+('' if (str(s.k) in m[4].split())==(m[3]=='on') else 'style="opacity:0"' if m[3]=='on' else 'style="opacity:.25"'),a['g'])
            out+=f'<g opacity="{o}" transform="matrix({a["s"]*k:.6f} 0 0 {a["s"]*k:.6f} {960+(a["x"]-cx)*k:.3f} {540+(a["y"]-cy)*k:.3f})">{g}</g>'
        return out
    def save(d):
        if len(d.L)>1: print('note:',len(d.L),'pictures; one world moves better. Look at every x.5 stop for ghosts.')
        for on,_ in d.k:
            if len({d.S[k-1].view and tuple(d.root(d.S[k-1].view)) for k in on})>1: print('note: keep',on,'stands still while the camera moves between these slides. Write names that belong to the picture into the picture: <text data-on="...">.')
        N=len(d.S); font=lambda n:'data:font/woff2;base64,'+base64.b64encode((K/'fonts'/n).read_bytes()).decode()
        faces=''.join(f"@font-face{{font-family:'{f}';src:url({font(p)});font-weight:{w}}}" for f,p,w in (('Inter Tight','InterTight.woff2','100 900'),('Pretendard Variable','PretendardVariable.woff2','45 920'),('KMain','KaTeX_Main-Regular.woff2','400'),('KMath','KaTeX_Math-Italic.woff2','400'),('KCal','KaTeX_Caligraphic-Regular.woff2','400')))
        # geometricPrecision: otherwise the browser makes every font size and weight anew on every frame of a move, nine tenths of the work. What is off is also hidden (mark): at opacity 0 alone it is still drawn
        css="svg{font-family:'Inter Tight','Pretendard Variable',Pretendard,sans-serif;font-feature-settings:'tnum'}text{text-rendering:geometricPrecision}.mc{font-family:KCal}.mr{font-family:KMain}.mi{font-family:KMath}"
        head='<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1920 1080"'; num=lambda s:t(1810,1050,str(s.k),17,'#1F4550' if s.dark else '#6E8189',560 if s.dark else 430,'end','class="src"')
        (d.D/'slides').mkdir(parents=True,exist_ok=True); pages=[]
        for s in d.S:
            b=f'<rect width="1920" height="1080" fill="{s.ground}"/>{d._lev(s)}{d._over(s.k)}{num(s)}'; pages.append(b); (d.D/f'slides/{d.name}-{s.k}.svg').write_text(f'{head}><style>{faces}{css}</style>{b}</svg>')
        (d.D/f'{d.name}-print.html').write_text(f'<!doctype html><meta charset="utf-8"><style>{faces}{css}@page{{size:1920px 1080px;margin:0}}body{{margin:0}}section{{width:1920px;height:1080px;overflow:hidden;break-after:page}}section:last-child{{break-after:auto}}svg{{display:block;width:1920px;height:1080px}}</style>'+''.join(f'<section>{head}>{b}</svg></section>' for b in pages))
        over=''.join(f'<g class="o" data-on="{" ".join(map(str,on))}">{x}</g>' for on,x in d.k)+''.join(f'<g class="o" data-on="{s.k}">{"".join(s.o)}{num(s)}</g>' for s in d.S)
        P=dict(m=int(d.motion),L={n:[a['x'],a['y'],a['s']] for n,a in d.L.items()},S=[dict(v=d.root(s.view) if s.view else None,on={**({s.view[0]:1} if s.view else {}),**s.also},g=s.ground,n=s.n) for s in d.S])
        js=r"""const P=DATA,N=P.S.length,q=new URLSearchParams(location.search),G={};document.querySelectorAll('.lv').forEach(e=>G[e.dataset.l]=e);const O=[...document.querySelectorAll('.o')],bg=document.getElementById('bg'),nt=document.getElementById('note');
let still=q.has('still')||q.has('mid')||!P.m;O.forEach(o=>{if(o.dataset.on.includes(' '))return;const r=o._r=document.createElementNS('http://www.w3.org/2000/svg','g');[...o.children].forEach(c=>{if(!c.matches('.ttl,.sub,.src,.calm,linearGradient'))r.appendChild(c)});o.insertBefore(r,o.querySelector('.ttl,.sub,.src'))});
let last=1,i=Math.min(N,Math.max(1,+location.hash.slice(1)||1)),raf=0,cur=null;const has=(e,k)=>e.split(' ').includes(''+k),ease=u=>u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2,win=(u,a,b)=>Math.min(1,Math.max(0,(u-a)/(b-a)));
function ride(v){O.forEach(o=>{if(!o._r||!(o._a>0||has(o.dataset.on,i)))return;const a=P.S[o.dataset.on-1].v;if(!a||!v){o._r.removeAttribute('transform');return}const s=1920/v[2],r=a[2]/v[2];o._r.setAttribute('transform',`matrix(${r} 0 0 ${r} ${960+(a[0]-v[0])*s-960*r} ${540+(a[1]-v[1])*s-540*r})`)})}
function fade(u,k,late){O.forEach(o=>{const x=has(o.dataset.on,k)?o._a+(1-o._a)*win(u,late?.74:.6,1):o._a*(1-win(u,.02,.36));o.style.opacity=x;o.style.visibility=x>.002?'visible':'hidden'})}
function free(){O.forEach(o=>{o.style.transition='none';o.style.opacity=o.style.visibility='';void getComputedStyle(o).opacity;o.style.transition=''})}
function draw(v,op){for(const l in G){const o=op[l]||0,g=G[l];if(!o||!v){g.style.display='none';continue}const[x,y,s]=P.L[l],k=1920/v[2];g.style.display='';g.setAttribute('opacity',o);g.setAttribute('transform',`matrix(${s*k} 0 0 ${s*k} ${960+(x-v[0])*k} ${540+(y-v[1])*k})`)}cur=[v,op];ride(v)}
function mark(k,w,wt){w=w||0;document.querySelectorAll('.lv [data-on]').forEach(e=>{const y=has(e.dataset.on,k),f=e.dataset.from,d=e.dataset.when=='start'&&!y?0:w,hide=ms=>y?'':`,visibility 0s ${ms}ms`;e.style.opacity=y?1:0;e.style.visibility=y?'':'hidden';if(e.tagName=='text'){e.style.transition=y?`opacity .35s ${wt||0}ms`:'opacity .22s'+hide(220);return}if(f){const[a,b]=f.split(' ');e.style.transform=y?'none':`translate(${a}px,${b}px)`;e.style.transition=y?`transform .8s ${d+200}ms cubic-bezier(.3,.7,.2,1),opacity .35s ${d+200}ms`:`transform .6s ${d}ms cubic-bezier(.5,0,.8,.5),opacity .3s ${d+150}ms`+hide(d+600)}else e.style.transition=y?`opacity .35s ${d}ms`:`opacity .35s ${d+350}ms`+hide(d+700)});document.querySelectorAll('.lv [data-soft]').forEach(e=>{e.style.opacity=has(e.dataset.soft,k)?.25:1;e.style.transition=`opacity .5s ${w}ms`});bg.style.fill=P.S[k-1].g;nt.textContent=P.S[k-1].n||''}
function between(a,b,u){const A=a[0],B=b[0],op={},same=l=>(a[1][l]||0)&&(b[1][l]||0);for(const l in G){const p=a[1][l]||0,r=b[1][l]||0;op[l]=same(l)?p+(r-p)*u:Math.max(p*(1-win(u,.6,.92)),r*win(u,.2,.58))}if(!A||!B)return[B||A,op];const e=ease(u),w=Math.exp(Math.log(A[2])*(1-e)+Math.log(B[2])*e),f=Math.abs(A[2]/B[2]-1)<.02?1-e:(w-B[2])/(A[2]-B[2]);return[[B[0]+(A[0]-B[0])*f,B[1]+(A[1]-B[1])*f,w],op]}
function go(n,first){n=Math.min(N,Math.max(1,n));if(n==i&&!first)return;O.forEach(o=>o._a=+getComputedStyle(o).opacity);free();i=n;history.replaceState(0,'','#'+i);const T=P.S[i-1],to=[T.v,T.on],from=cur;cancelAnimationFrame(raf);const move=from&&from[0]&&T.v&&!still&&(from[0].some((x,j)=>Math.abs(x-T.v[j])>1e-6*T.v[2])||JSON.stringify(from[1])!=JSON.stringify(to[1])),was=first?0:last;last=i;
const ms=move?910+338*Math.min(4,Math.abs(Math.log(from[0][2]/T.v[2]))):0,chg=!first&&[...document.querySelectorAll('.lv [data-on]')].some(e=>has(e.dataset.on,i)!=has(e.dataset.on,was)&&(e.dataset.when!='start'||has(e.dataset.on,i))),words=move?ms*.74:chg?650:120;
mark(i,ms*.4,words);O.forEach(e=>{const on=has(e.dataset.on,i);e.style.transitionDelay=on&&!e.classList.contains('on')&&!first?words+'ms':'0s';e.classList.toggle('on',on)});if(!move){draw(...to);return}
O.forEach(o=>o.style.transition='none');fade(0,i,chg);let t0;const f=t=>{t0??=t;const u=Math.min(1,Math.max(0,(t-t0)/ms));draw(...between(from,to,u));fade(u,i,chg);if(u<1)raf=requestAnimationFrame(f);else{draw(...to);free()}};raf=requestAnimationFrame(f)}
if(still)document.body.className='still';if(q.has('mid')){const m=+q.get('mid'),a=P.S[Math.floor(m)-1],b=P.S[Math.min(N,Math.floor(m)+1)-1];i=Math.min(N,Math.floor(m)+1);O.forEach(o=>o._a=has(o.dataset.on,Math.floor(m))?1:0);mark(m%1<.5?Math.floor(m):i);draw(...between([a.v,a.on],[b.v,b.on],m%1));fade(m%1,i,1)}else{document.body.classList.add('boot');go(i,1);setTimeout(()=>document.body.classList.remove('boot'),60)}
addEventListener('keydown',e=>{const k=e.key;if(['ArrowRight','ArrowDown',' ','PageDown'].includes(k)){e.preventDefault();go(i+1)}if(['ArrowLeft','ArrowUp','PageUp'].includes(k))go(i-1);if(k=='Home')go(1);if(k=='End')go(N);if(k=='n')nt.classList.toggle('on');if(k=='m')document.body.classList.toggle('still',still=!still);if(k=='f')document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()});
let tx=null;addEventListener('touchstart',e=>tx=e.touches[0].clientX);addEventListener('touchend',e=>{const m=e.changedTouches[0].clientX-tx;if(Math.abs(m)>40){e.preventDefault();go(i+(m<0?1:-1))}},{passive:false});addEventListener('click',()=>go(i+1));addEventListener('hashchange',()=>go(+location.hash.slice(1)||1));""".replace('DATA',json.dumps(P,ensure_ascii=False).replace('</','<\\/'))
        page=css+"html,body{margin:0;height:100%;overflow:hidden;background:#E9EDEE}#st{position:fixed;inset:0;margin:auto;width:min(100vw,177.7778vh);height:min(100vh,56.25vw);overflow:hidden;cursor:none}#bg{transition:fill .8s}.o{opacity:0;visibility:hidden;transition:opacity .16s,visibility .16s}.o.on{opacity:1;visibility:visible;transition:opacity .35s,visibility .35s}#note{position:fixed;left:0;right:0;bottom:0;padding:22px 60px;background:#0E2A33ee;color:#fff;font:20px/1.55 'Inter Tight','Pretendard Variable',sans-serif;white-space:pre-wrap;display:none}#note.on{display:block}.still *,.still,.boot *{transition:none!important;animation:none!important}"
        lv=''.join(f'<g class="lv" data-l="{n}">{a["g"]}</g>' for n,a in d.L.items())
        (d.D/f'{d.name}.html').write_text(f'<!doctype html><html lang="{d.lang}"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{html.escape(d.head)}</title><style>{faces}{page}</style><body>{head} id="st"><rect id="bg" x="-4000" y="-4000" width="10000" height="10000"/>{lv}{over}</svg><div id="note"></div><script>{js}</script></body></html>')
        print(d.D/f'{d.name}.html',N,'slides')
