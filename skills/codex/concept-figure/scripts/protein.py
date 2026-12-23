"""protein.py - structure files to flat vector drawings, with rigid placement and two checks (mirror image, clash).

    s=Scene(); st=load(fetch('1ABC'))
    s.add('receptor','chain_A',atoms(st,'A'),'#8FB3C9'); s.add('ligand','chain_B',atoms(st,'B'),'#C98B5E')
    s.move('ligand',rot(30,0,10),(40,0,0)); s.dock('ligand','receptor',direction=(-1,0,0))
    s.report(contacts=[('ligand','receptor')])
    body,px=s.draw(size=(1600,1000),view=(0,0,120))        # px(points) gives drawing coordinates for hand-drawn parts
Axes: x right, y up, z toward the viewer, in angstrom. A body moves as one rigid molecule; its parts are chains or domains with their own colour.
draw(only=[bodies]) makes one body alone, to put lipids or other curves behind and in front.
"""
import pathlib,itertools,urllib.request,numpy as np
from scipy.spatial import cKDTree
from scipy import ndimage as ndi
from skimage import measure
from ink import Part,render,vector,svg,rot,mix

def fetch(code,folder='refs'):
    p=pathlib.Path(folder)/f'{code.upper()}.cif.gz'; p.parent.mkdir(parents=True,exist_ok=True)
    if not p.exists(): p.write_bytes(urllib.request.urlopen(urllib.request.Request(f'https://files.rcsb.org/download/{code.upper()}.cif.gz',headers={'User-Agent':'structure-fetch/1.0'}),timeout=60).read())
    return p
NAMES={}
def load(path):
    import gemmi; doc=gemmi.cif.read(str(path)); st=gemmi.make_structure_from_block(doc[0]); st.setup_entities()
    NAMES[id(st)]={r[0]:r[1].strip("'\"") for r in doc[0].find('_entity.',['id','pdbx_description'])}; return st
def describe(st):
    """chains with their entity, residue range and centre: read this before choosing chains"""
    names={s:NAMES.get(id(st),{}).get(e.name,e.name) for e in st.entities for s in e.subchains}
    for ch in st[0]:
        r=[x for x in ch if x.find_atom('CA','*') is not None]
        if r: print(ch.name,names.get(r[0].subchain,''),len(r),'residues',r[0].seqid.num,'-',r[-1].seqid.num,'centre',atoms(st,ch.name).mean(0).round())
def atoms(st,chain,first=None,last=None):
    return np.array([a.pos.tolist() for r in st[0][chain] if r.find_atom('CA','*') is not None and (first is None or r.seqid.num>=first) and (last is None or r.seqid.num<=last) for a in r if not a.is_hydrogen()])
def surface(xyz,res=2.3,grid=1.1,lev=.34):
    lo=xyz.min(0)-8; n=np.ceil((xyz.max(0)+8-lo)/grid).astype(int); vol=np.zeros(n,'f4'); np.add.at(vol,tuple(np.round((xyz-lo)/grid).astype(int).T),1)
    vol=ndi.gaussian_filter(vol,res/grid)*(res/grid)**3*15.75; v,f,_,_=measure.marching_cubes(np.pad(vol,1),lev*6); return ((v-1)*grid+lo).astype('f4'),f[:,::-1].astype('i4')

class Scene:
    def __init__(self): self.body={}
    def add(self,body,name,xyz,colour): self.body.setdefault(body,{})[name]=dict(raw=np.asarray(xyz,float),xyz=np.asarray(xyz,float),col=colour)
    def xyz(self,body): return np.vstack([p['xyz'] for p in self.body[body].values()])
    def move(self,body,R=np.eye(3),t=(0,0,0),about=None):
        """turn about the body's centre (or a given point), then shift"""
        c=self.xyz(body).mean(0) if about is None else np.asarray(about,float)
        for p in self.body[body].values(): p['xyz']=(p['xyz']-c)@np.asarray(R,float).T+c+np.asarray(t,float)
    def dock(self,body,onto,direction,gap=3.6):
        """slide a body along a direction until its closest heavy atom is `gap` from the target; it first backs away, so start it on the correct side"""
        d=np.asarray(direction,float); d/=np.linalg.norm(d); T=cKDTree(self.xyz(onto)); X=self.xyz(body); s=-200.
        while s<400:
            m=T.query(X+d*s)[0].min()
            if m<=gap+.02: break
            s+=max(m-gap,.02)
        else: raise ValueError('the body passes the target without touching it')
        self.move(body,t=d*s)
    def report(self,contacts=(),floor=3.0):
        """prints and returns problems: a mirrored molecule, atoms closer than `floor`, or an intended contact that is not made.
        Two bodies still posed as in the input coordinates (chains of one structure turned together) are judged at 1.9 A, since measured contacts such as hydrogen bonds go below 3"""
        bad=[]
        def turn(b): A=np.vstack([p['raw'] for p in self.body[b].values()]); B=self.xyz(b); X=np.linalg.lstsq(A-A.mean(0),B-B.mean(0),rcond=None)[0]; return X,B.mean(0)-A.mean(0)@X
        def unmoved(a,b): (X,t),Q=turn(a),np.vstack([p['raw'] for p in self.body[b].values()]); return np.abs(Q@X+t-self.xyz(b)).max()<.05
        for b,parts in self.body.items():
            A=np.vstack([p['raw'] for p in parts.values()]); B=self.xyz(b); X=np.linalg.lstsq(A-A.mean(0),B-B.mean(0),rcond=None)[0]; d=np.linalg.det(X); err=np.abs((A-A.mean(0))@X-(B-B.mean(0))).max()
            if d<0: bad.append(f'{b} is a mirror image')
            if abs(abs(d)-1)>.01 or err>.05: bad.append(f'{b} is stretched or not rigid')
        for a,b in itertools.combinations(self.body,2):
            m=cKDTree(self.xyz(a)).query(self.xyz(b))[0].min(); near=(a,b) in contacts or (b,a) in contacts; same=unmoved(a,b); print(f'{a} - {b}: closest heavy atoms {m:.1f} A'+(' (intended contact)' if near else '')+(' (posed as in the input coordinates)' if same else ''))
            if m<(min(floor,1.9) if same else floor): bad.append(f'{a} and {b} clash at {m:.1f} A')
            if near and m>5: bad.append(f'{a} and {b} should touch but are {m:.1f} A apart')
        print('problems:',bad or 'none'); return bad
    def draw(self,size=(1600,1000),view=None,only=None,line=1.4,soft=None,res=2.3,**k):
        """returns (svg groups, projection). view=(centre x, centre y, half width) in angstrom; keep it the same for every call in one picture"""
        if view is None: Q=np.vstack([self.xyz(b) for b in self.body]); lo,hi=Q.min(0)-5,Q.max(0)+5; view=(*((lo+hi)/2)[:2],max((hi[0]-lo[0])/2,(hi[1]-lo[1])/2*size[0]/size[1])*1.12)
        P=[Part(n,*surface(p['xyz'],res),p['col']) for b in (only or self.body) for n,p in self.body[b].items()]
        s=size[0]/2/view[2]; soft=float(np.clip(.45*s,2.5,7)) if soft is None else soft; px=lambda q:np.c_[(np.atleast_2d(q)[:,0]-view[0])*s+size[0]/2,size[1]/2-(np.atleast_2d(q)[:,1]-view[1])*s]
        return vector(render(P,np.eye(3),size,view=view),P,line=line,soft=soft,**k),px
