
import json, sys, math
import pcbnew as pcb
src, dst, geo = sys.argv[1], sys.argv[2], sys.argv[3]
G=json.load(open(geo))
b=pcb.LoadBoard(src)
mm=pcb.FromMM
def P(x,y): return pcb.VECTOR2I(mm(x),mm(y))
moves={'U1':(100.0,124.05,None),
 'D6':(100+G['D6'][0],100-G['D6'][1],None),'D7':(100+G['D7'][0],100-G['D7'][1],None),
 'R6':(88.0,117.5,90.0),'R7':(112.0,117.5,90.0),'C3':(108.6,110.6,None)}
for ref,(x,y,rot) in moves.items():
    f=b.FindFootprintByReference(ref)
    old=f.GetPosition(); 
    f.SetPosition(P(x,y))
    if rot is not None: f.SetOrientationDegrees(rot)
    print(ref,'->',x,y,f.GetOrientationDegrees())
# Edge cuts
n=0
for d in list(b.GetDrawings()):
    if d.GetLayer()==pcb.Edge_Cuts: b.Remove(d); n+=1
pts=G['outline_board']
for i in range(len(pts)):
    x1,y1=pts[i]; x2,y2=pts[(i+1)%len(pts)]
    s=pcb.PCB_SHAPE(b); s.SetShape(pcb.SHAPE_T_SEGMENT); s.SetLayer(pcb.Edge_Cuts); s.SetWidth(mm(0.05))
    s.SetStart(P(100+x1,100-y1)); s.SetEnd(P(100+x2,100-y2)); b.Add(s)
print('edge removed',n,'added',len(pts))
# zone outlines are edited in text by b2_zones.py
# title block is edited in text
pcb.SaveBoard(dst,b); print('saved')
