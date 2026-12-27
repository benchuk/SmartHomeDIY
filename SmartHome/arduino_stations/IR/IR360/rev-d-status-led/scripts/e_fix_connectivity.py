
"""Rev C step E: last connectivity fixes found by KiCad DRC.
1) R12 pad 2 (GND) island -> add a GND stitching via to the bottom pour.
2) Remove a redundant DRAIN_A branch (via + bottom stub) left over after the rip-up."""
import sys, uuid, re
import pcbmodel as P
from shapely.geometry import Point, LineString
src,dst=sys.argv[1],sys.argv[2]
B=P.Board(src); t=B.text; items=B.items()
pad=[p for p in B.pads if p['ref']=='R12' and p['num']=='2'][0]
pc=pad['at']
cands=[]
for dx in [x*0.1 for x in range(-20,21)]:
  for dy in [y*0.1 for y in range(-20,21)]:
    d=(dx*dx+dy*dy)**.5
    if d<1.05: continue
    v=(round(pc[0]+dx,3),round(pc[1]+dy,3)); vg=Point(v).buffer(0.3); tr=LineString([pc,v]).buffer(0.2)
    if not B.outline.buffer(-0.9).contains(vg) or any(k.intersects(vg) for k in B.keepouts): continue
    md=min(min(g.distance(vg), g.distance(tr) if 'F.Cu' in l else 99) for k,i,n,l,g in items if n!='GND')
    if md>=0.35: cands.append((d,md,v))
cands.sort(); d,md,v=cands[0]; print('stitch via',v,'dist',round(d,2),'clear',round(md,3))
def drop(t,kind,u):
    i=t.find(f'(uuid "{u}")'); s=t.rfind(f'({kind}',0,i); depth=0;k=s
    while True:
        if t[k]=='(': depth+=1
        elif t[k]==')':
            depth-=1
            if depth==0: break
        k+=1
    ls=t.rfind('\n',0,s)+1; e=k+1
    if t[e:e+1]=='\n': e+=1
    return t[:ls]+t[e:]
for vv in B.vias:
    if vv['net']=='DRAIN_A' and abs(vv['at'][0]-89.046)<0.01 and abs(vv['at'][1]-101.524)<0.01: t=drop(t,'via',vv['uuid']); print('drop via')
for s in B.segs:
    if s['net']=='DRAIN_A' and s['layer']=='B.Cu' and (LineString([s['a'],s['b']]).distance(Point(89.046,101.524))<0.4): t=drop(t,'segment',s['uuid']); print('drop seg',s['a'],s['b'])
add=f'\t(segment\n\t\t(start {pc[0]} {pc[1]})\n\t\t(end {v[0]} {v[1]})\n\t\t(width 0.4)\n\t\t(layer "F.Cu")\n\t\t(net "GND")\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n'
add+=f'\t(via\n\t\t(at {v[0]} {v[1]})\n\t\t(size 0.6)\n\t\t(drill 0.3)\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "GND")\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n'
k=t.rfind('\t(embedded_fonts'); t=t[:k]+add+t[k:]
open(dst,'w').write(t)
