
import sys, json, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import LineString, Point
import pcbmodel as P
b=P.Board(sys.argv[1]); out=sys.argv[2]; title=sys.argv[3] if len(sys.argv)>3 else ""
hl=json.load(open(sys.argv[4])) if len(sys.argv)>4 else None
zoom=sys.argv[5] if len(sys.argv)>5 else None
fig,ax=plt.subplots(figsize=(12,12))
x,y=b.outline.exterior.xy; ax.fill(x,y,fc="#0b3d1e",ec="#d4b000",lw=2)
for k in b.keepouts: x,y=k.exterior.xy; ax.fill(x,y,fc="none",ec="#ff5252",hatch="//",lw=1)
for s in b.segs:
    col="#e53935" if s['layer']=="F.Cu" else "#42a5f5"
    ax.plot([s['a'][0],s['b'][0]],[s['a'][1],s['b'][1]],color=col,lw=s['w']*14 if not zoom else s['w']*30,solid_capstyle="round",alpha=.85,zorder=3 if s['layer']=="F.Cu" else 2)
for p in b.pads:
    g=p['geom']; x,y=g.exterior.xy; ax.fill(x,y,fc="#ffca28" if p['tht'] else ("#ef9a9a" if 'F.Cu' in p['layers'] else "#90caf9"),ec="k",lw=.4,zorder=4)
for v in b.vias: ax.add_patch(plt.Circle(v['at'],v['size']/2,fc="#bdbdbd",ec="k",zorder=5)); ax.add_patch(plt.Circle(v['at'],v['drill']/2,fc="k",zorder=6))
for h in b.npth: x,y=h.exterior.xy; ax.fill(x,y,fc="white",ec="k",zorder=4)
for ref,f in b.fps.items():
    if ref.startswith("TP"): continue
    ax.text(f['at'][0],f['at'][1]-1.4 if ref[0] in "RCQ" else f['at'][1],ref,color="white",fontsize=11 if not zoom else 16,ha="center",weight="bold",zorder=8)
if hl:
    for s in hl['new_segments']:
        ax.plot([s['a'][0],s['b'][0]],[s['a'][1],s['b'][1]],color="#00e676",lw=1.2,ls="--",zorder=7)
ax.set_aspect("equal"); ax.invert_yaxis()
if zoom:
    x0,x1,y0,y1=map(float,zoom.split(",")); ax.set_xlim(x0,x1); ax.set_ylim(y1,y0)
ax.set_title(title,fontsize=18,weight="bold"); ax.set_xlabel("KiCad x (mm)"); ax.set_ylabel("KiCad y (mm)")
ax.plot([],[],color="#e53935",lw=4,label="top copper (F.Cu)"); ax.plot([],[],color="#42a5f5",lw=4,label="bottom copper (B.Cu)")
if hl: ax.plot([],[],color="#00e676",lw=2,ls="--",label="new tracks")
ax.legend(loc="lower left",fontsize=12)
plt.savefig(out,dpi=90,bbox_inches="tight")
