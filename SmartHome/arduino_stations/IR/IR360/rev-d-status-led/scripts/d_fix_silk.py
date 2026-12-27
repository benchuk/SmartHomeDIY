
"""Rev C step D: move the D6/D7 reference text inside the board outline (silk-edge warning)."""
import re, sys, math
src,dst=sys.argv[1],sys.argv[2]
t=open(src).read()
want={'D6':(87.63,123.33),'D7':(112.37,123.33)}
for ref,(gx,gy) in want.items():
    m=re.search(r'\(property "Reference" "%s"'%ref,t)
    fs=t.rfind('(footprint',0,m.start())
    at=re.search(r'\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)',t[fs:])
    fx,fy=float(at.group(1)),float(at.group(2)); th=math.radians(float(at.group(3) or 0))
    dx,dy=gx-fx,gy-fy
    px=dx*math.cos(th)-dy*math.sin(th); py=dx*math.sin(th)+dy*math.cos(th)
    pa=re.compile(r'\(at [-\d.]+ [-\d.]+( [-\d.]+)?\)')
    mm=pa.search(t,m.end())
    t=t[:mm.start()]+'(at %.3f %.3f%s)'%(px,py,mm.group(1) or '')+t[mm.end():]
    print(ref,'ref local',round(px,3),round(py,3))
open(dst,'w').write(t)
