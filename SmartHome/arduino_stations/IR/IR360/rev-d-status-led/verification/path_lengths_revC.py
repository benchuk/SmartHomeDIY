# Rev C: shortest copper path lengths, Rev B final vs Rev C final (filter loop, 3.3 V feed, IR lines, 5 V feed).
# Graph: segment endpoints + pad centres; each segment is an edge of its length; a point lying on a pad/via joins that pad/via.
import sys, math, json, heapq
from shapely.geometry import LineString
sys.path.insert(0,'../scripts')
import pcbmodel as P
from shapely.geometry import Point
def graph(b, net):
    adj={}
    def link(a,c,w):
        adj.setdefault(a,[]).append((c,w)); adj.setdefault(c,[]).append((a,w))
    segs=[s for s in b.segs if s['net']==net]
    pts=[]  # (x,y,layer)
    vias_n=[v for v in b.vias if v['net']==net]; pads_n=[p for p in b.pads if p['net']==net]
    for s in segs:
        L=LineString([s['a'],s['b']]); cuts=[0.0,L.length]
        others=[Point(v['at']).buffer(v['size']/2) for v in vias_n]+[p['geom'] for p in pads_n if s['layer'] in p['layers'] or p['tht']]
        others+= [LineString([o['a'],o['b']]).buffer(o['w']/2) for o in segs if o is not s and o['layer']==s['layer']]
        for g in others:
            if L.intersects(g):
                ip=L.intersection(g)
                for q in getattr(ip,'geoms',[ip]):
                    for c in (q.coords if hasattr(q,'coords') else []):
                        cuts.append(L.project(Point(c)))
        cuts=sorted(set(round(c,5) for c in cuts))
        chain=[]
        for c in cuts:
            q=L.interpolate(c); chain.append((round(q.x,4),round(q.y,4),s['layer']))
        for k in range(len(chain)-1):
            link(chain[k],chain[k+1],cuts[k+1]-cuts[k])
        pts += chain
    # T-junctions: join chain points of the same layer that lie within the track half-width of each other
    for i in range(len(pts)):
        for j in range(i+1,len(pts)):
            p,q=pts[i],pts[j]
            if p[2]==q[2] and p!=q and math.dist(p[:2],q[:2])<0.26: link(p,q,math.dist(p[:2],q[:2]))
    for v in b.vias:
        if v['net']!=net: continue
        vk=('via',round(v['at'][0],4),round(v['at'][1],4))
        g=Point(v['at']).buffer(v['size']/2+0.01)
        for p in pts:
            if g.contains(Point(p[0],p[1])): link(vk,p,0.0)
        # via barrel: 1.6 mm board thickness
        adj.setdefault(vk,[])
    for pd in b.pads:
        if pd['net']!=net: continue
        pk=('pad',pd['ref'],pd['num'])
        adj.setdefault(pk,[])
        layers={'F.Cu','B.Cu'} if pd['tht'] else pd['layers']
        for p in pts:
            if p[2] in layers and pd['geom'].buffer(0.02).contains(Point(p[0],p[1])):
                link(pk,p,math.dist(pd['at'],(p[0],p[1])))
        for v in vias_n:
            if pd['geom'].buffer(0.02).intersects(Point(v['at']).buffer(v['size']/2)):
                link(pk,('via',round(v['at'][0],4),round(v['at'][1],4)),math.dist(pd['at'],v['at']))
    return adj
def dist(adj,a,b):
    a=('pad',)+tuple(a.split('.')); b=('pad',)+tuple(b.split('.'))
    if a not in adj or b not in adj: return None
    D={a:0.0}; q=[(0.0,0,a)]; n=0
    while q:
        d,_,u=heapq.heappop(q)
        if u==b: return round(d,2)
        if d>D.get(u,1e9)+1e-12: continue
        for v,w in adj[u]:
            if d+w<D.get(v,1e9)-1e-12: D[v]=d+w; n+=1; heapq.heappush(q,(d+w,n,v))
    return None
res={}
for name,f in (("revB","../stages/00_revB_final.kicad_pcb"),("revC","../stages/11_final.kicad_pcb")):
    b=P.Board(f); r={}
    vs=[p['net'] for p in b.pads if p['ref']=='U2' and p['num']=='3'][0]
    gv=graph(b,vs)
    for a,c in (("R13.2","C5.1"),("C5.1","U2.3"),("U2.3","C4.1"),("R13.2","U2.3"),("R13.2","C4.1")): r[f"{vs}: {a}->{c}"]=dist(gv,a,c)
    gg=graph(b,"GND")
    for a,c in (("C5.2","U2.2"),("C4.2","U2.2"),("C5.2","C4.2")): r[f"GND {a}->{c}"]=dist(gg,a,c)
    g3=graph(b,"V3V3"); r["V3V3 U1.14->R13.1"]=dist(g3,"U1.14","R13.1")
    r["V3V3 pads on net"]=sorted(f"{p['ref']}.{p['num']}" for p in b.pads if p['net']=="V3V3")
    gi=graph(b,"IR_RX"); r["IR_RX U2.1->U1.12"]=dist(gi,"U2.1","U1.12")
    gt=graph(b,"IR_TX"); r["IR_TX pads"]=sorted(f"{p['ref']}.{p['num']}" for p in b.pads if p['net']=="IR_TX")
    for q in r["IR_TX pads"]:
        if q!="U1.13": r[f"IR_TX U1.13->{q}"]=dist(gt,"U1.13",q)
    g5=graph(b,"V5")
    for q in sorted(f"{p['ref']}.{p['num']}" for p in b.pads if p['net']=="V5"):
        if q!="U1.16": r[f"V5 U1.16->{q}"]=dist(g5,"U1.16",q)
    res[name]=r
print(json.dumps(res,indent=1)); json.dump(res,open("filter_path_lengths_revC.json","w"),indent=1)
