
import json, math
from shapely.geometry import Point, box, Polygon
from shapely.ops import unary_union
from shapely import affinity
def led(ang, r):
    a=math.radians(ang); return (r*math.cos(a), r*math.sin(a))
D6=led(-112.5,28.8); D7=led(-67.5,28.8)
circle=Point(0,0).buffer(27.5, quad_segs=48)
tab=box(-9.7,-34.8,9.7,-18).buffer(1.0,join_style=1).buffer(-1.0,join_style=1)
tab=box(-9.7,-34.8,9.7,-18)
# round tab corners r=1.2
tab=tab.buffer(-1.2,join_style=1).buffer(1.2,join_style=1,quad_segs=8)
bumps=[]
for (cx,cy),ang in ((D6,-112.5),(D7,-67.5)):
    a=math.radians(ang); t=(-math.sin(a),math.cos(a))
    p1=Point(cx+1.27*t[0],cy+1.27*t[1]); p2=Point(cx-1.27*t[0],cy-1.27*t[1])
    bumps.append(unary_union([p1.buffer(2.4,quad_segs=16),p2.buffer(2.4,quad_segs=16)]).convex_hull)
shape=unary_union([circle,tab]+bumps)
shape=shape.buffer(1.5,join_style=1,quad_segs=12).buffer(-1.5,join_style=1,quad_segs=12).simplify(0.02)
pts=list(shape.exterior.coords)[:-1]
print(len(pts), shape.bounds, shape.area)
# max radius of outline
print('max r', max(math.hypot(x,y) for x,y in pts))
json.dump({'outline_board':pts,'D6':D6,'D7':D7}, open('/workspace/ir360-review/rev-c-usb-edge/stages/revC_geometry.json','w'), indent=1)
