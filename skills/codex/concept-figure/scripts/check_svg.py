"""check_svg.py file.svg ... : named groups, unique ids, no foreignObject/filters/broken references, size (embedded transparent <image> cutouts allowed)"""
import sys,re,os,collections
from xml.etree import ElementTree as E
bad=0
for f in sys.argv[1:]:
    t=open(f).read(); r=E.fromstring(t); n=collections.Counter(e.tag.split('}')[-1] for e in r.iter()); ids=[e.get('id') for e in r.iter() if e.get('id')]; P=[]
    if n['foreignObject']: P.append('foreignObject content')
    if n['filter']: P.append('filter')
    if re.search(r'\bnan\b',t,re.I): P.append('NaN in a path')
    P+=[f'duplicate id {k}' for k,v in collections.Counter(ids).items() if v>1]+[f'missing reference {x}' for x in set(re.findall(r'(?:url\(|href=")#([^)"]+)',t))-set(ids)]
    g=[e.get('id') for e in r.iter() if e.tag.endswith('}g') and e.get('id')]
    if len(g)<4: P.append('fewer than four named groups')
    if os.path.getsize(f)>12e6: P.append('larger than 12 MB')
    print(f,f'{os.path.getsize(f)/1e6:.2f} MB,',len(g),'named groups,',n['path'],'paths:',P or 'ok'); bad+=bool(P)
sys.exit(bool(bad))
