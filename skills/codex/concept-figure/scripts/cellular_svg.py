"""Small editable SVG primitives for schematic cellular scenes.

Import from the generator, instantiate CellArt, insert fragments in paint order
and emit art.defs() after calls have registered their paints. Coordinates are
local to the supplied width and height. No path is a measured structure.
"""
from math import cos, sin, pi, atan2, degrees
from random import Random
from html import escape


def tint(col, f):
    return '#' + ''.join(f'{int(int(col[k:k+2], 16)*(1-abs(f))+255*max(0,f)):02x}' for k in (1,3,5))


def line(d, stroke='none', width=0, fill='none'):
    return f'<path d="{d}" stroke="{stroke}" stroke-width="{width}" fill="{fill}"/>'


def place(fragment, x, y, angle=0, sx=1, sy=1):
    return f'<g transform="translate({x:.2f} {y:.2f}) rotate({angle:.2f}) scale({sx:.3f} {sy:.3f})">{fragment}</g>'


class CellArt:
    def __init__(self, prefix='cell', *, matte=False):
        self.matte = matte
        self.prefix = escape(prefix, quote=True)
        self.items = {}

    def defs(self):
        return '<defs>' + ''.join(self.items.values()) + '</defs>'

    def paint(self, col):
        key = self.prefix + '-wash-' + col[1:]
        if key not in self.items:
            # Preserve material identity at small sizes without a specular stripe.
            ramp = ([(0,.16),(36,.08),(75,.02),(100,-.045)] if self.matte
                    else [(0,.48),(34,.18),(72,0),(100,-.16)])
            stops = ''.join(f'<stop offset="{n}%" stop-color="{tint(col,f)}"/>' for n,f in ramp)
            self.items[key] = f'<linearGradient id="{key}" x2="36%" y2="100%">{stops}</linearGradient>'
        return f'url(#{key})'

    def domain(self, x, y, rx, ry, color, variant=0, angle=0):
        """One asymmetric folded domain. Use distinct aspect ratios at joins."""
        key = f'{self.prefix}-fold-{color[1:]}-{variant%3}'
        if key not in self.items:
            shapes = [
                ('M-11 -4Q-12 -9 -5 -9C-2 -13 5 -10 6 -7Q13 -6 11 0Q13 4 8 6C7 12 1 11 -2 9Q-9 12 -10 5Q-14 1 -11 -4Z',
                 'M-10 3Q-6 5 -3 2T3 -1Q9 0 10 -3Q8 1 4 1T-2 5Q-7 8 -10 3Z'),
                ('M-10 -6 Q-9 -11 -4 -9Q1 -13 4 -8C9 -9 12 -4 10 0Q14 4 8 7Q5 12 0 9C-4 12 -10 9 -9 5Q-15 1 -10 -6Z',
                 'M-8 6Q-5 3 -6 -2Q-6 -7 -2 -7Q-5 -4 -3 -1Q-1 4 -8 6Z'),
                ('M-9 -7Q-3 -12 1 -9Q6 -11 8 -5Q14 -4 10 3Q11 9 4 8Q0 13 -6 8Q-12 10 -11 4Q-15 -2 -9 -7Z',
                 'M-8 -3Q-1 -4 1 0Q4 4 9 1Q5 7 0 3Q-3 -2 -8 -3Z')]
            d, crease = shapes[variant%3]
            body=line(d,tint(color,-.47),.85,self.paint(color))
            if self.matte:
                body+=line(crease,fill=tint(color,-.17))
                body+=line('M-7 -4 Q-5 -7 -2 -6',tint(color,.35),.6)
            else:
                body+=line(crease,fill=tint(color,-.13))
                body+=line('M-8 -5Q-5 -9 -1 -7Q-4 -7 -8 -5Z',fill=tint(color,.72))
            self.items[key]=f'<g id="{key}">{body}</g>'
        return place(f'<use xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="#{key}"/>',x,y,angle,rx/11,ry/10)

    def bilayer(self, x, y, width, thickness, amp=0, depth=0, flip=1, phase=0):
        """Membrane centered at y, with optional cytoplasm towards +y."""
        n=max(4,round(width/(thickness*.325)))
        pitch=width/n
        def surface(u):
            return amp*(.72*sin(2*pi*u+phase)+.28*sin(4*pi*u+phase))
        def edge(offset):
            return ' '.join(f'{width*i/n:.2f},{surface(i/n)+offset:.2f}' for i in range(n+1))
        h=thickness/2
        out=[]
        if depth:
            out.append(line(f'M{edge(0)} V{depth} H0Z',fill='#f8ede5'))
        a,b=edge(-h*.72),edge(h*.72)
        out.append(line(f'M{a} L'+' '.join(reversed(b.split()))+'Z',fill='#f6e3ca'))
        key=f'{self.prefix}-lipid'
        if key not in self.items:
            lipid=line('M-1.1 1q-1 2.6 .1 4.1t-.2 3.2 M1.2 1q.9 1.6 .2 4t.3 3.3','#a08770',.53)
            lipid+='<ellipse rx="2.72" ry="2.52" stroke="#7d7063" stroke-width=".55" fill="'+self.paint('#d6c2a8')+'"/>'
            self.items[key]=f'<g id="{key}">{lipid}</g>'
        for i in range(n):
            u=(i+.5)/n
            direction=degrees(atan2(surface(u+.005)-surface(u-.005),width*.01))
            for side in [-1,1]:
                out.append(place(f'<use xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="#{key}"/>',width*u,
                                 surface(u)+side*h*.74,direction,pitch/6.1,-side*thickness/21))
        return place(''.join(out),x,y,sy=flip)

    def cable(self, x,y,x2,y2,width,colors,bow=0,turns=4):
        """One curved braided contour. All strands terminate at the two anchors."""
        length=((x2-x)**2+(y2-y)**2)**.5
        out=[]
        for i in range(turns*5):
            u=i/(turns*5)
            for j in sorted(range(len(colors)),key=lambda j:cos(2*pi*(u*turns+j/len(colors)))):
                col=colors[j]
                def point(t):
                    return f'{length*t:.2f},{sin(pi*t)*(bow+.32*width*sin(2*pi*(t*turns+j/len(colors)))):.2f}'
                d=f'M{point(u)} Q{point(u+.1/turns)} {point(u+.2/turns)}'
                out.append(line(d,col,width*.4))
        return place(''.join(out),x,y,degrees(atan2(y2-y,x2-x)))

    def tissue(self, x,y,width,height,scale=32,seed=17,injury=0):
        """Illustrative muscle cross-section. Irregular cell borders share a sheet."""
        rnd=Random(seed)
        key=f'{self.prefix}-field-{len(self.items)}'
        self.items[key]=f'<clipPath id="{key}"><rect width="{width}" height="{height}"/></clipPath>'
        out=[f'<g clip-path="url(#{key})"><rect width="{width}" height="{height}" fill="#f6ede0"/>']
        nx,ny=max(2,round(width/scale)),max(2,round(height/scale))
        pts={(i,j):((i+(.45 if j%2 else 0)+rnd.uniform(-.13,.13))*width/nx,
                    (j+rnd.uniform(-.15,.15))*height/ny) for i in range(-2,nx+3) for j in range(-2,ny+3)}
        for i in range(-1,nx+2):
            for j in range(-1,ny+2):
                a,b=pts[i,j]
                poly=[(a-scale*2,b-scale*2),(a+scale*2,b-scale*2),(a+scale*2,b+scale*2),(a-scale*2,b+scale*2)]
                for u in range(i-1,i+2):
                    for v in range(j-1,j+2):
                        if (i,j)==(u,v):continue
                        c,d=pts[u,v]
                        def f(q):return (q[0]-(a+c)/2)*(c-a)+(q[1]-(b+d)/2)*(d-b)
                        new=[]
                        for P,Q in zip(poly,poly[1:]+poly[:1]):
                            fp,fq=f(P),f(Q)
                            if fp<=0:new.append(P)
                            if (fp>0)!=(fq>0):
                                t=fp/(fp-fq)
                                new.append(tuple(z+t*(w-z) for z,w in zip(P,Q)))
                        poly=new
                if not (0<=a+scale<=width+2*scale and 0<=b+scale<=height+2*scale):continue
                shrink=.94-injury*rnd.uniform(.04,.37)
                def pair(p,q,t):return f'{a+shrink*((1-t)*p[0]+t*q[0]-a):.1f},{b+shrink*((1-t)*p[1]+t*q[1]-b):.1f}'
                path='M'+pair(poly[-1],poly[0],.78)
                for p,q in zip(poly,poly[1:]+poly[:1]):path+=' Q'+pair(p,p,0)+' '+pair(p,q,.22)+' L'+pair(p,q,.78)
                col=rnd.choice(['#ecb29c','#e4a18d','#efb19f','#eaa78d'])
                out.append(line(path+'Z','#945e55',.76,self.paint(col)))
                k=rnd.randrange(len(poly))
                X,Y=map(float,pair(poly[k-1],poly[k],.5).split(','))
                out.append(place('<ellipse rx="3.4" ry="1.4" fill="#875e78"/>',X*.85+.15*a,Y*.85+.15*b,degrees(atan2(Y-b,X-a))+90,scale/32,scale/32))
        return place(''.join(out)+'</g>',x,y)
