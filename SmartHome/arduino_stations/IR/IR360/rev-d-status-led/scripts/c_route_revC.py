
"""Rev C step C: rip the copper broken by moving U1/D6/D7/R6/R7/C3 and re-route it (generalised from Rev B c_cleanup_route.py).
Writes a new .kicad_pcb (text edit: removes segments/vias by uuid, appends new ones)."""
import sys, math, heapq, json, uuid, re
import numpy as np, shapely
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
import pcbmodel as P
OLD=P.Board(sys.argv[1]); B=P.Board(sys.argv[2]); OUT=sys.argv[3]
import os
MOVED=set(filter(None,os.environ.get('MOVED','U1,D6,D7,R6,R7,C3').split(',')))
EXTRA=[tuple(map(float,p.split(','))) for p in filter(None,os.environ.get('DEAD_VIAS','').split(';'))]
NETS={p['net'] for p in OLD.pads if p['ref'] in MOVED and p['net'] and not p['net'].startswith('unconnected')}
CLR=0.2; MARGIN=0.07          # netclass clearance + safety
EDGE=0.5; HOLECLR=0.25
W_SIG=0.3; W_PWR={'V5':0.5,'GND':0.4}
VIA_D=0.6; VIA_DRILL=0.3
log=[]
# --- 1. tracks that touched the receiver group's OLD pads
oldpads=[p for p in OLD.pads if p['ref'] in MOVED]
dead=set()
for s in B.segs:
    g=LineString([s['a'],s['b']]).buffer(s['w']/2)
    for p in oldpads:
        if s['net']==p['net'] and s['layer'] in p['layers'] and g.intersects(p['geom']): dead.add(s['uuid'])
log.append(f"segments touching old pads of moved parts: {len(dead)}")
for s in B.segs:
    g=LineString([s['a'],s['b']]).buffer(s['w']/2)
    if any(g.intersects(k) for k in B.keepouts) or not B.outline.buffer(-0.5).contains(g):
        dead.add(s['uuid']); log.append(f"keepout/edge conflict: {s['net']} {s['a']}->{s['b']}")
for v in B.vias:
    if any(Point(v['at']).buffer(v['size']/2).intersects(k) for k in B.keepouts): pass
# --- 2. other-net copper now violating clearance to the NEW pads
newpads=[p for p in B.pads if p['ref'] in MOVED]
for s in B.segs:
    g=LineString([s['a'],s['b']]).buffer(s['w']/2)
    for p in newpads:
        if s['net']!=p['net'] and s['layer'] in p['layers'] and g.distance(p['geom'])<CLR:
            dead.add(s['uuid']); NETS.add(s['net']); log.append(f"conflict: {s['net']} segment {s['a']}->{s['b']} vs {p['ref']}.{p['num']}")
deadv=set()
for v in B.vias:
    for p in newpads:
        if v['net']!=p['net'] and Point(v['at']).buffer(v['size']/2).distance(p['geom'])<CLR: deadv.add(v['uuid']); NETS.add(v['net'])
for v in B.vias:
    if any(Point(v['at']).buffer(v['size']/2).intersects(k) for k in B.keepouts): deadv.add(v['uuid']); NETS.add(v['net'])
for s in B.segs:
    if s['uuid'] in dead: NETS.add(s['net'])
for v in B.vias:
    if any(abs(v['at'][0]-x)<0.05 and abs(v['at'][1]-y)<0.05 for x,y in EXTRA): deadv.add(v['uuid']); NETS.add(v['net']); log.append(f"dangling via removed {v['net']} {v['at']}")
EXS=[tuple(map(float,p.split(','))) for p in filter(None,os.environ.get('DEAD_SEGS','').split(';'))]
for s in B.segs:
    if any(abs(s['a'][0]-x)<0.05 and abs(s['a'][1]-y)<0.05 for x,y in EXS): dead.add(s['uuid']); NETS.add(s['net']); log.append(f"stale segment removed {s['net']} {s['a']}->{s['b']}")
if os.environ.get('ALSO_NETS'): NETS|=set(os.environ['ALSO_NETS'].split(','))
log.append('nets to repair: '+','.join(sorted(NETS)))
# --- 3. prune dangling stubs (only on the nets we touch)
def prune():
    changed=True; n=0
    while changed:
        changed=False
        segs=[s for s in B.segs if s['uuid'] not in dead]
        vias=[v for v in B.vias if v['uuid'] not in deadv]
        for s in segs:
            if s['net'] not in NETS: continue
            for end in (s['a'],s['b']):
                pt=Point(end)
                ok=any(p['net']==s['net'] and s['layer'] in p['layers'] and p['geom'].buffer(1e-3).contains(pt) for p in B.pads)
                ok=ok or any(v['net']==s['net'] and Point(v['at']).buffer(v['size']/2+1e-3).contains(pt) for v in vias)
                ok=ok or any(o is not s and o['net']==s['net'] and o['layer']==s['layer'] and LineString([o['a'],o['b']]).distance(pt)<1e-3 for o in segs)
                if not ok: dead.add(s['uuid']); changed=True; n+=1; break
        segs=[s for s in B.segs if s['uuid'] not in dead]
        for v in vias:
            if v['net'] not in NETS: continue
            touch=sum(1 for s in segs if s['net']==v['net'] and Point(v['at']).buffer(v['size']/2+1e-3).intersects(LineString([s['a'],s['b']])))
            touch+=sum(1 for p in B.pads if p['net']==v['net'] and Point(v['at']).buffer(v['size']/2).intersects(p['geom']))
            if touch<=1: deadv.add(v['uuid']); changed=True; n+=1
    return n
log.append(f"pruned dangling items: {prune()}")
B.segs=[s for s in B.segs if s['uuid'] not in dead]; B.vias=[v for v in B.vias if v['uuid'] not in deadv]
removed_segs=sorted(dead); removed_vias=sorted(deadv)
# --- 4. router
G=0.1
x0,y0,x1,y1=B.outline.bounds; nx=int((x1-x0)/G)+3; ny=int((y1-y0)/G)+3
XS=x0-G+np.arange(nx)*G; YS=y0-G+np.arange(ny)*G
GX,GY=np.meshgrid(XS,YS,indexing='ij')
inside_cache={}
def free_mask(net,layer,w):
    """True where a track of width w (centre line) of net 'net' may run on 'layer'"""
    obs=[]
    for kind,i,n,lays,g in B.items():
        if n==net or layer not in lays: continue
        obs.append(g.buffer(CLR+MARGIN+w/2,8))
    for h in B.npth: obs.append(h.buffer(HOLECLR+MARGIN+w/2))
    for k in B.keepouts: obs.append(k.buffer(w/2))
    for s in new_segs:
        if s['net']!=net and s['layer']==layer: obs.append(LineString([s['a'],s['b']]).buffer(s['w']/2+CLR+MARGIN+w/2))
    for v in new_vias:
        if v['net']!=net: obs.append(Point(v['at']).buffer(VIA_D/2+CLR+MARGIN+w/2))
    U=unary_union(obs); inner=B.outline.buffer(-(EDGE+MARGIN+w/2))
    m=shapely.contains_xy(inner,GX,GY) & ~shapely.contains_xy(U,GX,GY)
    return m
def via_mask(net):
    a=free_mask(net,'F.Cu',VIA_D); b=free_mask(net,'B.Cu',VIA_D)
    # vias also need hole-to-hole clearance and must avoid keepouts (already) 
    return a&b
new_segs=[]; new_vias=[]
def item_cells(geoms):
    m=np.zeros((nx,ny),bool)
    for g in geoms: m|=shapely.contains_xy(g,GX,GY)
    return m
def route(net,w):
    items=B.items()+[('nseg',i,s['net'],{s['layer']},LineString([s['a'],s['b']]).buffer(s['w']/2)) for i,s in enumerate(new_segs)]+[('nvia',i,v['net'],{'F.Cu','B.Cu'},Point(v['at']).buffer(VIA_D/2)) for i,v in enumerate(new_vias)]
    cl=[idx for n,idx in P.clusters(items) if n==net]
    if net=='GND':
        fills=[]
        for z in B.zones:
            for fp in P.kids(z,'filled_polygon'):
                fills.append(shapely.Polygon([(float(p[1]),float(p[2])) for p in P.kids(P.kid(fp,'pts'),'xy')]).buffer(0))
        if fills:
            main=max(fills,key=lambda p:p.area)
            onmain=lambda idx: any('B.Cu' in items[i][3] and items[i][4].intersects(main) for i in idx)
        else:
            onmain=lambda idx: any('B.Cu' in items[i][3] for i in idx)
        bot=[idx for idx in cl if onmain(idx)]
        top=[idx for idx in cl if not onmain(idx)]
        cl=([sum(bot,[])] if bot else [])+top
        if len(cl)>1:
            # route each top-only cluster to the pour-connected set
            cl=[top[0], sum(bot,[])] if bot else cl
    if len(cl)<=1: return 0
    # source: smallest cluster containing a moved-part pad if possible
    def score(idx): return -sum(1 for i in idx if items[i][0]=='pad' and B.pads[items[i][1]]['ref'] in MOVED)
    if net!='GND': cl.sort(key=lambda idx:(score(idx),len(idx)))
    src=cl[0]; dst=[i for c in cl[1:] for i in c]
    fm={L:free_mask(net,L,w) for L in ('F.Cu','B.Cu')}; vm=via_mask(net)
    S={L:item_cells([items[i][4] for i in src if L in items[i][3]]) for L in fm}
    T={L:item_cells([items[i][4] for i in dst if L in items[i][3]]) for L in fm}
    Ls=['F.Cu','B.Cu']
    tpts=np.argwhere(T['F.Cu']|T['B.Cu'])
    if len(tpts)==0: raise SystemExit('no target cells '+net)
    tc=tpts.mean(axis=0)
    INF=1e18; dist=np.full((2,nx,ny),INF); prev={}
    pq=[]
    for li,L in enumerate(Ls):
        for i,j in np.argwhere(S[L]):
            dist[li,i,j]=0; heapq.heappush(pq,(0,0,li,i,j))
    # traversable: free cells OR own-net copper cells (pads of src/dst) 
    trav={L:fm[L]|S[L]|T[L] for L in Ls}
    moves=[(1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.414),(1,-1,1.414),(-1,1,1.414),(-1,-1,1.414)]
    tgtmin=np.argwhere(T['F.Cu']|T['B.Cu'])
    found=None; it=0
    while pq:
        f,d,li,i,j=heapq.heappop(pq)
        if d>dist[li,i,j]: continue
        if T[Ls[li]][i,j] and not S[Ls[li]][i,j]: found=(li,i,j); break
        it+=1
        for di,dj,c in moves:
            a,b=i+di,j+dj
            if not(0<=a<nx and 0<=b<ny) or not trav[Ls[li]][a,b]: continue
            # penalise direction change mildly
            nd=d+c
            pr=prev.get((li,i,j))
            if pr and pr[0]==li and (i-pr[1],j-pr[2])!=(di,dj): nd+=0.6
            if nd<dist[li,a,b]:
                dist[li,a,b]=nd; prev[(li,a,b)]=(li,i,j)
                h=0  # Dijkstra (targets can be spread)
                heapq.heappush(pq,(nd+h,nd,li,a,b))
        if vm[i,j]:
            lo=1-li; nd=d+40   # via costs ~4 mm
            if trav[Ls[lo]][i,j] and nd<dist[lo,i,j]:
                dist[lo,i,j]=nd; prev[(lo,i,j)]=(li,i,j); heapq.heappush(pq,(nd,nd,lo,i,j))
    if not found: raise SystemExit('route failed for '+net)
    path=[found]
    while path[-1] in prev: path.append(prev[path[-1]])
    path.reverse()
    # convert to segments
    pts=[(Ls[li],XS[i],YS[j]) for li,i,j in path]
    runs=[]; cur=[pts[0]]
    for p in pts[1:]:
        if p[0]!=cur[-1][0]:
            runs.append(cur); new_vias.append(dict(at=(round(p[1],4),round(p[2],4)),net=net)); cur=[p]
        else: cur.append(p)
    runs.append(cur)
    nseg=0
    for run in runs:
        if len(run)<2: continue
        # collapse collinear points
        simp=[run[0]]
        for k in range(1,len(run)-1):
            a,b,c=simp[-1],run[k],run[k+1]
            d1=(round((b[1]-a[1])/G),round((b[2]-a[2])/G)); d2=(round((c[1]-b[1])/G),round((c[2]-b[2])/G))
            g1=math.gcd(*map(abs,d1)) or 1; g2=math.gcd(*map(abs,d2)) or 1
            if (d1[0]//g1,d1[1]//g1)!=(d2[0]//g2,d2[1]//g2): simp.append(b)
        simp.append(run[-1])
        for a,b in zip(simp,simp[1:]):
            new_segs.append(dict(a=(round(a[1],4),round(a[2],4)),b=(round(b[1],4),round(b[2],4)),w=w,layer=a[0],net=net)); nseg+=1
    log.append(f"routed {net}: {nseg} segments, {len(runs)-1} via(s), {len(path)} cells")
    return 1
ORDER=[n for n in ['V5','GND','V3V3','IR_RX','IR_TX'] if n in NETS]+sorted(n for n in NETS if n not in ('V5','GND','V3V3','IR_RX','IR_TX'))
failed=[]
for net in ORDER:
    w=W_PWR.get(net,W_SIG)
    for _ in range(12):
        try:
            if not route(net,w): break
        except SystemExit as e:
            failed.append(str(e)); log.append('FAILED '+str(e)); break
log.append('failed: '+repr(failed))
# --- 5. write the file
t=B.text
def drop_block(t,kind,u):
    i=t.find(f'(uuid "{u}")')
    if i<0: raise SystemExit('uuid not found '+u)
    s=t.rfind(f'({kind}',0,i); depth=0; k=s
    while True:
        if t[k]=='(': depth+=1
        elif t[k]==')':
            depth-=1
            if depth==0: break
        k+=1
    e=k+1
    while e<len(t) and t[e] in ' \t': e+=1
    if e<len(t) and t[e]=='\n': e+=1
    ls=t.rfind('\n',0,s)+1
    return t[:ls]+t[e:] if t[ls:s].strip()=='' else t[:s]+t[e:]
for u in removed_segs: t=drop_block(t,'segment',u)
for u in removed_vias: t=drop_block(t,'via',u)
add=[]
for s in new_segs:
    add.append(f'\t(segment\n\t\t(start {s["a"][0]} {s["a"][1]})\n\t\t(end {s["b"][0]} {s["b"][1]})\n\t\t(width {s["w"]})\n\t\t(layer "{s["layer"]}")\n\t\t(net "{s["net"]}")\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n')
for v in new_vias:
    add.append(f'\t(via\n\t\t(at {v["at"][0]} {v["at"][1]})\n\t\t(size {VIA_D})\n\t\t(drill {VIA_DRILL})\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "{v["net"]}")\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n')
k=t.rfind('\t(embedded_fonts')
if k<0: k=t.rstrip().rfind(')')
t=t[:k]+''.join(add)+t[k:]
open(OUT,'w').write(t)
json.dump(dict(log=log,removed_segments=len(removed_segs),removed_vias=len(removed_vias),new_segments=new_segs,new_vias=new_vias),open(OUT+'.route.json','w'),indent=1)
print('\n'.join(log)); print('removed',len(removed_segs),'segs',len(removed_vias),'vias; added',len(new_segs),'segs',len(new_vias),'vias')
