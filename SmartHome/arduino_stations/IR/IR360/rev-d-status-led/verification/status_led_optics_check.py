
"""Rev D: status-LED light pipe checks: export the light pipe, interference with base/lid/parts, line of sight LED -> window,
radial clearances, and the TSOP38438 viewing angle to the LED."""
import numpy as np, trimesh, json, math
W='/workspace/ir360-review/rev-d-status-led'; E=W+'/enclosure-revD'
P=json.load(open(E+'/parameters.json')); PCB=json.load(open(E+'/pcb-input.json'))
base=trimesh.load(E+'/exports/ir360-base.stl'); lid=trimesh.load(E+'/exports/ir360-lid.stl')
lid_top=P['base_height']+P['lid_thickness']; T=np.eye(4); T[1,1]=-1; T[2,2]=-1; T[2,3]=lid_top; lid.apply_transform(T)
top=P['floor_thickness']+P['pcb_standoff_height']+P['pcb_thickness']
sx,sy=P['status_led_x'],P['status_led_y']; led_top=top+P['status_led_height']
z0=led_top+P['light_pipe_gap_above_led']; zc=lid_top-P['status_counterbore_depth']+0.05
rod=trimesh.creation.cylinder(radius=P['light_pipe_rod_diameter']/2,segments=96,height=zc-z0); rod.apply_translation((sx,sy,(z0+zc)/2))
cap=trimesh.creation.cylinder(radius=P['light_pipe_cap_diameter']/2,segments=96,height=P['light_pipe_cap_height']); cap.apply_translation((sx,sy,zc+P['light_pipe_cap_height']/2))
pipe=trimesh.boolean.union([rod,cap],engine='manifold')
# print orientation: cap down on the bed
pp=pipe.copy(); pp.apply_translation((-sx,-sy,-pp.bounds[0][2])); M=np.eye(4); M[2,2]=-1; M[1,1]=-1; pp.apply_transform(M); pp.apply_translation((0,0,-pp.bounds[0][2]))
pp.export(E+'/exports/ir360-status-light-pipe.stl')
def vol(a,b):
    lo=np.maximum(a.bounds[0],b.bounds[0]); hi=np.minimum(a.bounds[1],b.bounds[1])
    if np.any(hi<=lo): return 0.0
    return float(trimesh.boolean.intersection([a,b],engine='manifold').volume)
def box(c,s):
    b=trimesh.creation.box(extents=s); b.apply_translation(c); return b
comps={c['reference']:c for c in PCB['components']}
parts={'WS2812B D9':box((sx,sy,top+0.8),(5,5,1.6)),
 'U3 SOT-23-5':box((comps['U3']['center']['x'],comps['U3']['center']['y'],top+0.6),(3.1,3.1,1.2)),
 'R2 1210':box((12.0,17.0,top+0.3),(3.2,2.6,0.6)),'R3 1210':box((-12.0,17.0,top+0.3),(3.2,2.6,0.6))}
for i in (2,3):
    c=comps[f'D{i}']['center']; a=math.radians(22.5+45*(i-1)); d=np.array([math.cos(a),math.sin(a),0])
    cyl=trimesh.creation.cylinder(radius=2.5,height=8,segments=32); cyl.apply_transform(trimesh.geometry.align_vectors([0,0,1],d)); cyl.apply_translation(np.array([c['x'],c['y'],top+3.5])+d*5.5)
    parts[f'emitter D{i}']=cyl
res={'light_pipe':{'rod_d_mm':P['light_pipe_rod_diameter'],'cap_d_mm':P['light_pipe_cap_diameter'],'rod_bottom_z':round(z0,2),'led_top_z':round(led_top,2),
     'gap_led_to_pipe_mm':P['light_pipe_gap_above_led'],'length_mm':round(pipe.bounds[1][2]-pipe.bounds[0][2],2),'watertight':bool(pipe.is_watertight),'volume_mm3':round(float(pipe.volume),1),
     'cap_proud_of_lid_mm':round(zc+P['light_pipe_cap_height']-lid_top,2),
     'radial_clearance_rod_to_lid_hole_mm':round((P['status_window_diameter']-P['light_pipe_rod_diameter'])/2,2),
     'radial_clearance_cap_to_counterbore_mm':round((P['status_counterbore_diameter']-P['light_pipe_cap_diameter'])/2,2)}}
res['interference_mm3']={'pipe vs base':round(vol(pipe,base),4),'pipe vs lid':round(vol(pipe,lid),4)}
for k,m in parts.items(): res['interference_mm3'][f'pipe vs {k}']=round(vol(pipe,m),4)
# line of sight: rays from the LED emitting area (3x3 mm, z=led_top) to every point of the window top disc
rng=np.random.default_rng(1); n=4000
o=np.c_[sx+rng.uniform(-1.5,1.5,n), sy+rng.uniform(-1.5,1.5,n), np.full(n,led_top+0.01)]
r=np.sqrt(rng.uniform(0,1,n))*P['light_pipe_rod_diameter']/2; th=rng.uniform(0,2*math.pi,n)
tgt=np.c_[sx+r*np.cos(th), sy+r*np.sin(th), np.full(n,lid_top)]
dirs=tgt-o; L=np.linalg.norm(dirs,axis=1); dirs/=L[:,None]
scene=trimesh.util.concatenate([base,lid]+[m for k,m in parts.items() if k!='WS2812B D9'])
loc,idx,_=scene.ray.intersects_location(o,dirs,multiple_hits=False)
blocked=np.zeros(n,bool)
if len(idx):
    dd=np.linalg.norm(loc-o[idx],axis=1); blocked[idx[dd<L[idx]-0.05]]=True
res['line_of_sight']={'rays':n,'blocked':int(blocked.sum()),'clear_fraction':round(1-blocked.mean(),4),
   'max_ray_angle_from_vertical_deg':round(float(np.degrees(np.arccos(dirs[:,2])).max()),1)}
# TSOP: lens at the U2 centre facing +x
u2=comps['U2']['center']; lens=np.array([u2['x']+1.0+2.4,u2['y'],top+6.5]); led=np.array([sx,sy,led_top])
v=led-lens; ang=math.degrees(math.acos(v[0]/np.linalg.norm(v)))
res['tsop']={'lens_xyz':[round(x,2) for x in lens],'distance_to_led_mm':round(float(np.linalg.norm(v)),1),'led_angle_off_lens_axis_deg':round(ang,1),
   'note':'LED sits behind the receiver lens (>90 deg off axis); TSOP38438 passband ~940 nm, WS2812B emits 465/525/625 nm; light pipe confines the light; status window faces up, receiver window faces +x.'}
print(json.dumps(res,indent=1)); json.dump(res,open(W+'/verification/status_led_optics_check.json','w'),indent=1)
