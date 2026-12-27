
"""Minimal KiCad 10 .kicad_pcb reader: copper items, nets, outline - for routing and checks (KiCad frame, mm, y down)."""
import re, math, uuid
from shapely.geometry import Point, Polygon, LineString
from shapely.ops import unary_union, polygonize
def tokenize(s): return re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+', s)
def parse(text):
    toks=tokenize(text); pos=0
    def rec():
        nonlocal pos
        pos+=1; out=[]
        while toks[pos]!=')':
            if toks[pos]=='(': out.append(rec())
            else:
                t=toks[pos]; out.append(t[1:-1] if t.startswith('"') else t); pos+=1
        pos+=1; return out
    return rec()
def kids(n,key): return [c for c in n if isinstance(c,list) and c and c[0]==key]
def kid(n,key):
    k=kids(n,key); return k[0] if k else None
def F(x): return float(x)
class Board:
    def __init__(self,path):
        self.path=path; self.text=open(path).read(); self.tree=parse(self.text)
        self.pads=[]; self.segs=[]; self.vias=[]; self.fps={}; self.zones=[]; self.npth=[]
        edges=[]
        for c in self.tree:
            if not isinstance(c,list): continue
            if c[0]=='footprint': self._fp(c)
            elif c[0]=='segment':
                s=kid(c,'start'); e=kid(c,'end')
                self.segs.append(dict(uuid=kid(c,'uuid')[1],a=(F(s[1]),F(s[2])),b=(F(e[1]),F(e[2])),w=F(kid(c,'width')[1]),layer=kid(c,'layer')[1],net=kid(c,'net')[1] if kid(c,'net') else ''))
            elif c[0]=='via':
                a=kid(c,'at'); self.vias.append(dict(uuid=kid(c,'uuid')[1],at=(F(a[1]),F(a[2])),size=F(kid(c,'size')[1]),drill=F(kid(c,'drill')[1]),net=kid(c,'net')[1] if kid(c,'net') else ''))
            elif c[0]=='zone': self.zones.append(c)
            elif c[0] in ('gr_line',) and kid(c,'layer')[1]=='Edge.Cuts':
                s=kid(c,'start'); e=kid(c,'end'); edges.append(LineString([(F(s[1]),F(s[2])),(F(e[1]),F(e[2]))]))
        polys=list(polygonize(unary_union(edges))); self.outline=max(polys,key=lambda p:p.area)
        self.keepouts=[]
        for z in self.zones:
            if kid(z,'keepout'):
                pts=[(F(p[1]),F(p[2])) for p in kids(kid(kid(z,'polygon'),'pts'),'xy')]; self.keepouts.append(Polygon(pts))
    def _fp(self,c):
        at=kid(c,'at'); fx,fy=F(at[1]),F(at[2]); fr=F(at[3]) if len(at)>3 else 0.0
        ref=[p for p in kids(c,'property') if p[1]=='Reference'][0][2]
        self.fps[ref]=dict(at=(fx,fy,fr),layer=kid(c,'layer')[1],uuid=kid(c,'uuid')[1] if kid(c,'uuid') else None)
        t=math.radians(fr)
        for p in kids(c,'pad'):
            pa=kid(p,'at'); px,py=F(pa[1]),F(pa[2]); pr=F(pa[3]) if len(pa)>3 else fr
            gx=fx+px*math.cos(t)+py*math.sin(t); gy=fy-px*math.sin(t)+py*math.cos(t)
            sz=kid(p,'size'); sx,sy=F(sz[1]),F(sz[2])
            layers=kid(p,'layers')[1:]
            cu=set()
            for L in layers:
                if L in ('*.Cu','F&B.Cu'): cu|={'F.Cu','B.Cu'}
                elif L in('F.Cu','B.Cu'): cu.add(L)
            net=kid(p,'net')[1] if kid(p,'net') else ''
            if p[2]=='np_thru_hole':
                self.npth.append(Point(gx,gy).buffer(F(kid(p,'drill')[1])/2)); continue
            if p[3]=='circle': g=Point(gx,gy).buffer(sx/2,32)
            else:
                r=math.radians(pr); pts=[]
                for ux,uy in [(-sx/2,-sy/2),(sx/2,-sy/2),(sx/2,sy/2),(-sx/2,sy/2)]:
                    pts.append((gx+ux*math.cos(r)+uy*math.sin(r), gy-ux*math.sin(r)+uy*math.cos(r)))
                g=Polygon(pts)
            self.pads.append(dict(ref=ref,num=p[1],net=net,layers=cu,geom=g,at=(gx,gy),tht=p[2]=='thru_hole'))
    # copper geometry per item
    def items(self):
        out=[]
        for i,p in enumerate(self.pads): out.append(('pad',i,p['net'],p['layers'],p['geom']))
        for i,s in enumerate(self.segs): out.append(('seg',i,s['net'],{s['layer']},LineString([s['a'],s['b']]).buffer(s['w']/2,8) if s['a']!=s['b'] else Point(s['a']).buffer(s['w']/2)))
        for i,v in enumerate(self.vias): out.append(('via',i,v['net'],{'F.Cu','B.Cu'},Point(v['at']).buffer(v['size']/2,24)))
        return out
def clusters(items):
    """union-find connectivity per net; returns list of (net, [item indices])"""
    par=list(range(len(items)))
    def f(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    bynet={}
    for i,it in enumerate(items): bynet.setdefault(it[2],[]).append(i)
    for net,idx in bynet.items():
        if net=='' : continue
        for a in range(len(idx)):
            for b in range(a+1,len(idx)):
                A=items[idx[a]]; B=items[idx[b]]
                if A[3]&B[3] and A[4].intersects(B[4]): par[f(idx[a])]=f(idx[b])
    groups={}
    for net,idx in bynet.items():
        if net=='': continue
        for i in idx: groups.setdefault((net,f(i)),[]).append(i)
    return [(k[0],v) for k,v in groups.items()]
