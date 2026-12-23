"""ink.py - turn real 3-D geometry into flat, editable vector drawings.

Every subject (protein, organelle, cell, organ, whole animal) becomes a list of Parts (a mesh and a pigment).
render() makes id / normal / position maps with the GPU, vector() traces them into SVG paths:
one named group per part, holding a base fill, a few tone shapes and tapered ink lines.
"""
import numpy as np, moderngl
from dataclasses import dataclass, field
from scipy import ndimage as ndi
from skimage import measure, morphology

# ------------------------------------------------------------------ colour (OKLab mixing)
def _lin(c): c=np.asarray(c,float); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def _srgb(c): c=np.clip(c,0,1); return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
M1=np.array([[.4122214708,.5363325363,.0514459929],[.2119034982,.6806995451,.1073969566],[.0883024619,.2817188376,.6299787005]])
M2=np.array([[.2104542553,.7936177850,-.0040720468],[1.9779984951,-2.4285922050,.4505937099],[.0259040371,.0782717662,-.8086757660]])
M2[2]=[.0259040371,.7827717662,-.8086757660]
def rgb(h): return np.array([int(h[i:i+2],16)/255 for i in (1,3,5)])
def lab(h): return M2@np.cbrt(M1@_lin(rgb(h)))
def unlab(L):
    c=_srgb(np.linalg.inv(M1)@(np.linalg.inv(M2)@L)**3); return '#'+''.join(f'{int(round(v*255)):02x}' for v in c)
def mix(a,b,f): return unlab(lab(a)*(1-f)+lab(b)*f)

@dataclass
class Part:
    name:str; v:np.ndarray; f:np.ndarray; col:str
    cap:str=None              # colour of the cut face (None: same pigment, lighter)
    pri:int=0                 # which cap wins on a shared cut plane (higher = inside)
    clip:bool=True            # does the cut plane apply to this part
    ink:float=1.; tones:float=1.; group:str=''; n:np.ndarray=None; smooth:float=1.; plane:tuple=None   # own cut plane (model space), overrides the scene's

def normals(v,f):
    a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; k=np.cross(b-a,c-a); n=np.zeros_like(v)
    for i in range(3): np.add.at(n,f[:,i],k)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)

def rot(yaw=0,pitch=0,roll=0):
    y,p,r=np.radians([yaw,pitch,roll]); cy,sy,cp,sp,cr,sr=np.cos(y),np.sin(y),np.cos(p),np.sin(p),np.cos(r),np.sin(r)
    return np.array([[cr,-sr,0],[sr,cr,0],[0,0,1]])@np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])

VS='''#version 330
in vec3 p; in vec3 n; uniform vec2 half_; uniform vec2 zr; out vec3 P; out vec3 N;
void main(){P=p;N=n; gl_Position=vec4(p.xy/half_, -((p.z-zr.x)/(zr.y-zr.x)*1.96-.98),1.);}'''
FS='''#version 330
in vec3 P; in vec3 N; uniform vec4 plane; uniform float id; uniform float useclip; uniform float pri; uniform vec2 zr; uniform float count; uniform sampler2D wind;
layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;
void main(){
  float s=dot(plane.xyz,P)-plane.w; vec3 q=P; vec3 n=normalize(N); float cap=0.;
  if(useclip>.5 && s>0.) discard;
  if(count>.5){ o0=vec4(gl_FrontFacing?1.:-1.,0,0,0); o1=vec4(0); gl_FragDepth=.5; return; }          // pass 1: is the plane inside this solid here?
  if(useclip>.5 && !gl_FrontFacing && plane.z>1e-4 && texelFetch(wind,ivec2(gl_FragCoord.xy),0).r<-.5){ q=P+vec3(0,0,-s/plane.z); n=plane.xyz; cap=1.; }
  if(cap<.5 && n.z<0.) n=-n;
  o0=vec4(n,id); o1=vec4(q,cap);
  float d=(q.z+cap*pri*1e-3*(zr.y-zr.x)-zr.x)/(zr.y-zr.x)*1.96-.98; gl_FragDepth=(-d+1.)*.5; }'''

import os
_ctx=None; ZOOM=float(os.environ.get('BIO_ZOOM','1')); SS=2      # maps are made at twice the drawing size so that lines come out smooth
def render(parts,R=np.eye(3),size=(1400,1400),pad=30,view=None,plane=None):
    """view=(cx,cy,half_width) in rotated model units, or None to fit. plane=(nx,ny,nz,d) in model space: n.p > d is removed."""
    global _ctx
    if _ctx is None: _ctx=moderngl.create_standalone_context(require=330)
    ctx=_ctx; size=(round(size[0]*ZOOM),round(size[1]*ZOOM)); pad=pad*ZOOM; W,H=size[0]*SS,size[1]*SS
    P=[(p.v@R.T).astype('f4') for p in parts]; NN=[((p.n if p.n is not None else normals(p.v,p.f))@R.T).astype('f4') for p in parts]
    lo=np.min([q.min(0) for q in P],0); hi=np.max([q.max(0) for q in P],0)
    if view is None:
        cx,cy=(lo[:2]+hi[:2])/2; hw=max((hi[0]-lo[0])/2/(1-2*pad*SS/W),(hi[1]-lo[1])/2/(1-2*pad*SS/H)*W/H)
    else: cx,cy,hw=view
    half=(hw,hw*H/W); zr=(float(lo[2])-1e-3,float(hi[2])+1e-3)
    t0,t1=ctx.texture((W,H),4,dtype='f4'),ctx.texture((W,H),4,dtype='f4'); db=ctx.depth_renderbuffer((W,H))
    fb=ctx.framebuffer([t0,t1],db); fb.use(); fb.clear(0,0,0,0); ctx.enable(moderngl.DEPTH_TEST); ctx.disable(moderngl.CULL_FACE)
    tw=ctx.texture((W,H),4,dtype='f4'); tx=ctx.texture((W,H),4,dtype='f4'); fw=ctx.framebuffer([tw,tx]); tw.use(0)
    pr=ctx.program(vertex_shader=VS,fragment_shader=FS); pr['half_'].value=half; pr['zr'].value=zr
    for i,(p,v,n) in enumerate(zip(parts,P,NN)):
        F=p.f; tri=v[F]-v.mean(0); F=F[:,::-1] if np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2])).sum()<0 else F     # outward faces
        v=v-np.array([cx,cy,0],'f4'); d=np.hstack([v[F.ravel()],n[F.ravel()]]).astype('f4')
        vb=ctx.buffer(d.tobytes()); va=ctx.vertex_array(pr,[(vb,'3f 3f','p','n')])
        q=p.plane or (plane if p.clip else None); pr['id'].value=float(i+1); pr['useclip'].value=float(q is not None)
        if q is not None: nn=np.asarray(q[:3],float)@R.T; pr['plane'].value=(*nn,q[3]-nn[0]*cx-nn[1]*cy)
        pr['pri'].value=float(p.pri); pr['count'].value=0.
        if q is not None:
            fw.use(); fw.clear(0,0,0,0); ctx.disable(moderngl.DEPTH_TEST); ctx.enable(moderngl.BLEND); ctx.blend_func=(moderngl.ONE,moderngl.ONE); pr['count'].value=1.; va.render(); pr['count'].value=0.
            ctx.disable(moderngl.BLEND); ctx.enable(moderngl.DEPTH_TEST); fb.use(); tw.use(0)
        va.render(); va.release(); vb.release()
    a=np.frombuffer(t0.read(),'f4').reshape(H,W,4)[::-1]; b=np.frombuffer(t1.read(),'f4').reshape(H,W,4)[::-1]
    for o in (t0,t1,tw,tx,db,fb,fw,pr): o.release()
    return dict(id=a[...,3].round().astype(int),n=a[...,:3].copy(),z=b[...,2].copy(),cap=b[...,3]>.5,scale=size[0]/(2*hw),view=(cx,cy,hw),size=tuple(size),zr=zr)      # scale and size in drawing units

# ------------------------------------------------------------------ tracing
def curve(p,lim=1.):
    """smooth cubic path through simplified points; a handle is a third of its chord, shorter where the outline turns sharply (lim = allowed bulge)"""
    n=len(p)
    if n<3: return ''
    a=np.roll(p,1,0); b=np.roll(p,-1,0); d1=p-a; d2=b-p; l1=np.linalg.norm(d1,axis=1); l2=np.linalg.norm(d2,axis=1)
    t=d1/np.maximum(l1,1e-9)[:,None]*l2[:,None]+d2/np.maximum(l2,1e-9)[:,None]*l1[:,None]; t/=np.maximum(np.linalg.norm(t,axis=1),1e-9)[:,None]
    cos=np.clip((d1*d2).sum(1)/np.maximum(l1*l2,1e-9),-1,1); hm=2.2*lim/np.maximum(np.sqrt((1-cos)/2),1e-3)
    lp=np.roll(l2,1); ln=np.roll(l2,-1); h1=np.minimum(np.minimum(l2,1.6*lp)*.34,hm); h2=np.minimum(np.minimum(l2,1.6*ln)*.34,np.roll(hm,-1))      # long straight sides stay straight
    o=[f'M{p[0,0]:.1f} {p[0,1]:.1f}']
    for i in range(n):
        j=(i+1)%n; c1=p[i]+t[i]*h1[i]; c2=p[j]-t[j]*h2[i]
        o.append(f'C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p[j,0]:.1f} {p[j,1]:.1f}')
    return ''.join(o)+'Z'

def trace(fld,lev=.5,tol=.45,amin=14,s=1.,off=(0,0)):
    """field -> one path string with holes (use fill-rule evenodd)"""
    fld=np.pad(fld,2); d=[]
    for c in measure.find_contours(fld,lev):
        if len(c)<6: continue
        x,y=c[:,1]-2,c[:,0]-2
        if abs(np.dot(x,np.roll(y,1))-np.dot(y,np.roll(x,1)))/2<amin: continue
        q=measure.approximate_polygon(np.c_[x,y],tol)[:-1]
        if len(q)>=3: d.append(curve(q*s+np.array(off),tol*s))
    return ''.join(d)

LIGHT=np.array([-.42,.62,.66]); LIGHT/=np.linalg.norm(LIGHT)
def shade(b,ao=1.,r=(6,18,48)):
    """soft relief: light from the upper left plus occlusion measured from the depth map"""
    m=b['id']>0; n=b['n']; lam=np.clip((n*LIGHT).sum(-1),0,1); rim=np.clip(n[...,2],0,1)
    z=np.where(m,b['z'],b['z'][m].min() if m.any() else 0)*b['scale']; occ=0
    w=m.astype(float); zl=np.where(m,z,0)[::SS,::SS]; wl=w[::SS,::SS]
    for q in [max(x*ZOOM**.7,2) for x in r]:
        g=ndi.gaussian_filter(zl,q)/np.maximum(ndi.gaussian_filter(wl,q),1e-3); g=ndi.zoom(g,SS,order=1,grid_mode=True,mode='nearest'); occ=occ+np.clip((g-z)/(q*1.1),-.45,1)
    occ/=len(r); L=.30+.58*lam+.16*rim-.62*ao*occ
    return np.where(m,np.where(b['cap'],.80-.35*np.clip(occ,0,1),L),0)

def edges(b,crease=.55,jump=1.):
    """0..1 strength of drawn lines: depth steps, part borders, sharp folds"""
    m=b['id']>0; z=np.where(m,b['z'],b['zr'][0]-60/b['scale'])*b['scale']; e=np.zeros(z.shape); B=b.get('gid',b['id'])*2+b['cap']      # parts of one group share a border without a line
    for dy,dx in ((0,1),(1,0),(1,1),(1,-1)):
        bord=(np.roll(B,(dy,dx),(0,1))!=B)|(np.roll(B,(-dy,-dx),(0,1))!=B); dy*=SS; dx*=SS; a=np.roll(z,(dy,dx),(0,1)); c=np.roll(z,(-dy,-dx),(0,1)); lap=np.abs(a+c-2*z)            # flat slopes cancel
        e=np.maximum(e,np.clip((lap-3.*jump)/7.,0,1))
        i=(np.roll(B,(dy,dx),(0,1))!=B)|(np.roll(B,(-dy,-dx),(0,1))!=B); e=np.where(bord|i,0,e)     # borders are drawn as offsets
        nn=(np.roll(b['n'],(dy,dx),(0,1))*np.roll(b['n'],(-dy,-dx),(0,1))).sum(-1); e=np.maximum(e,np.clip((crease-nn)*1.6,0,.8)*(m&~i))
    return e

TONES=((.30,.52),(.43,.34),(.56,.17),(.70,.0),(.84,-.30),(.95,-.55))     # upper bound of the tone, mix toward ink (+) or paper (-)
def vector(b,parts,ink='#0E2A33',paper='#FBFCFC',s=1.,off=(0,0),line=1.,soft=2.2,ao=1.,tol=.5,amin=26,tones=TONES,crease=.55,jump=1.,ground=True,shadow=.42,gid=''):
    """-> svg string; one <g> per part"""
    s=s/SS; line=line*SS*ZOOM**.6; soft=soft*SS*ZOOM**.8; amin=amin*SS*SS*.6; tol=tol*SS*.8
    keys=[p.group or f'#{i}' for i,p in enumerate(parts)]; uk={k:j+1 for j,k in enumerate(dict.fromkeys(keys))}; gi=np.array([0]+[uk[k] for k in keys]); b['gid']=gi[b['id']]
    L0=shade(b,ao); E=edges(b,crease,jump); out=[]; kw=dict(s=s,off=off,tol=tol)
    allm=b['id']>0
    if ground: out.append(f'<path class="under" fill="{mix("#6f8c93",ink,.72)}" d="{trace(ndi.gaussian_filter(ndi.binary_dilation(allm,iterations=1).astype(float),.8),**kw)}"/>')
    groups={}
    for i,p in enumerate(parts):
        for cap in (False,True):
            m=(b['id']==i+1)&(b['cap']==cap)
            if m.sum()<60: continue
            ys,xs=np.where(m); y0,y1,x0,x1=max(ys.min()-12,0),ys.max()+13,max(xs.min()-12,0),xs.max()+13; sl=(slice(y0,y1),slice(x0,x1)); mm=m[sl]
            o2=(off[0]+x0*s,off[1]+y0*s); base=p.col if not cap else (p.cap or mix(p.col,paper,.5)); dark=mix(base,ink,.86)
            mf=ndi.gaussian_filter(mm.astype(float),.7); g=[f'<path fill="{base}" d="{trace(mf,.42,s=s,off=o2,tol=tol)}"/>']
            sg=soft*p.smooth; w=ndi.gaussian_filter(mm.astype(float),sg); L=ndi.gaussian_filter(np.where(mm,L0[sl],0),sg)/np.maximum(w,1e-3)
            dn=[t for t in tones if t[1]>0]; upn=[t for t in tones if t[1]<0]
            for th,k in sorted(dn,reverse=True):
                d=trace(np.minimum(mf*1.18,ndi.gaussian_filter(np.where(L<th,1.,0.),.9)),s=s,off=o2,tol=tol,amin=amin)
                if d: g.append(f'<path fill="{mix(base,ink,k*p.tones*shadow/.52)}" d="{d}"/>')
            for th,k in sorted(upn):
                d=trace(np.minimum(mf*1.18,ndi.gaussian_filter(np.where(L>th-.10,1.,0.),.9)),s=s,off=o2,tol=tol,amin=amin)
                if d: g.append(f'<path fill="{mix(base,paper,-k*p.tones*.8)}" d="{d}"/>')
            if line*p.ink>0:
                lw=line*p.ink; e=ndi.gaussian_filter(E[sl]*mm,.6+.45*lw)*min(1.4,.5/.36*lw**.6)
                dist=ndi.distance_transform_edt((b['gid'][sl]==gi[i+1])&(b['cap'][sl]==cap)); bw=lw*1.5*(1.45-.85*np.clip(L,0,1)); e=np.maximum(e,ndi.gaussian_filter(np.where(mm,np.clip(.5+(bw+.5-dist),0,1),1.),.7)*np.clip(mf*1.6,0,1)); d=trace(e,.5,s=s,off=o2,tol=tol*.8,amin=6)
                if d: g.append(f'<path class="ink" fill="{dark}" d="{d}"/>')
            groups.setdefault(p.group or p.name,[]).append(f'<g id="{gid}{p.name}{"-cut" if cap else ""}" fill-rule="evenodd">'+''.join(g)+'</g>')
    for k,v in groups.items():
        u=''
        if k in uk and keys.count(k)>1: q=ndi.gaussian_filter((b['gid']==uk[k]).astype(float),.7); u=f'<path fill="{parts[keys.index(k)].col}" fill-rule="evenodd" d="{trace(q,.42,**kw)}"/>'
        out.append(f'<g data-part="{k}">'+u+''.join(v)+'</g>')
    return ''.join(out)

def svg(body,W,H,bg='#FBFCFC',extra=''):
    return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Pretendard,Inter,Helvetica,Arial,sans-serif">{extra}<rect width="{W}" height="{H}" fill="{bg}"/>{body}</svg>'
