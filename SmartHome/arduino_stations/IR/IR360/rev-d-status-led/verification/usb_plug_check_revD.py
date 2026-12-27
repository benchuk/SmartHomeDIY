
"""Rev D (re-run on enclosure-revD with the lid light-pipe window): straight USB-C plug insertion check at the relocated SuperMini receptacle (-Y wall).
Meshes: enclosure-revC base/lid STL exports, carrier PCB outline, module stack envelopes.
Plug model: metal shell 8.25 x 2.4 x 6.65 mm protruding from the overmold; full mating = 6.5 mm inside the receptacle."""
import numpy as np, trimesh, json, math, sys
from shapely.geometry import Polygon
E='/workspace/ir360-review/rev-d-status-led/enclosure-revD'; OUT='/workspace/ir360-review/rev-d-status-led/verification'
P=json.load(open(E+'/parameters.json')); PCB=json.load(open(E+'/pcb-input.json'))
base=trimesh.load(E+'/exports/ir360-base.stl'); lid=trimesh.load(E+'/exports/ir360-lid.stl')
lid_top=P['base_height']+P['lid_thickness']; T=np.eye(4); T[1,1]=-1; T[2,2]=-1; T[2,3]=lid_top; lid.apply_transform(T)
top=P['floor_thickness']+P['pcb_standoff_height']+P['pcb_thickness']
cm={c['reference']:c for c in PCB['components']}; uy=cm['U1']['center']['y']
SH,SP,MT=P['module_socket_height'],P['module_spacer_height'],P['module_pcb_thickness']
mb=top+SH+SP
def boxr(x0,x1,y0,y1,z0,z1):
    b=trimesh.creation.box(extents=(x1-x0,y1-y0,z1-z0)); b.apply_translation(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)); return b
REC_FACE=uy-12.6; REC_Z=mb+MT+1.63
comp={
 'carrier PCB': trimesh.creation.extrude_polygon(Polygon([(q['x'],q['y']) for q in PCB['outline']]),P['pcb_thickness']).apply_translation((0,0,top-P['pcb_thickness'])),
 'SuperMini PCB': boxr(-9,9,uy-11.26,uy+11.26,mb,mb+MT),
 'female header L': boxr(-7.62-1.27,-7.62+1.27,uy-10.16,uy+10.16,top,top+SH),
 'female header R': boxr(7.62-1.27,7.62+1.27,uy-10.16,uy+10.16,top,top+SH),
 'pin spacer L': boxr(-7.62-1.27,-7.62+1.27,uy-10.16,uy+10.16,top+SH,mb),
 'pin spacer R': boxr(7.62-1.27,7.62+1.27,uy-10.16,uy+10.16,top+SH,mb),
}
receptacle=boxr(-4.47,4.47,REC_FACE,REC_FACE+7.35,REC_Z-1.63,REC_Z+1.63)
FULL=6.5; SHELL=6.65
def plug(w,h,L=20.0,face=None):
    face=REC_FACE-(SHELL-FULL) if face is None else face
    return {'overmold':boxr(-w/2,w/2,face-L,face,REC_Z-h/2,REC_Z+h/2),
            'strain relief':trimesh.creation.cylinder(radius=2.4,height=8,transform=trimesh.transformations.rotation_matrix(math.pi/2,[1,0,0])).apply_translation((0,face-L-4,REC_Z)),
            'shell':boxr(-4.125,4.125,face,face+SHELL,REC_Z-1.2,REC_Z+1.2)}
plugs={'Ben spec straight plug, overmold 12.5 x 7.0 mm':(12.5,7.0),
       'USB-IF recommended max overmold 12.35 x 6.5 mm':(12.35,6.5),
       'bulky straight plug, overmold 13.0 x 7.5 mm':(13.0,7.5)}
def vol(a,b):
    lo=np.maximum(a.bounds[0],b.bounds[0]); hi=np.minimum(a.bounds[1],b.bounds[1])
    if np.any(hi<=lo): return 0.0
    return float(trimesh.boolean.intersection([a,b],engine='manifold').volume)
scene=trimesh.util.concatenate([base,lid]+list(comp.values()))
def stop_y(w,h):
    """push the overmold front along +y from outside; first obstacle (not counting the receptacle) in its cross-section"""
    xs=np.linspace(-w/2+0.01,w/2-0.01,60); zs=np.linspace(REC_Z-h/2+0.01,REC_Z+h/2-0.01,30)
    X,Z=np.meshgrid(xs,zs); o=np.c_[X.ravel(),np.full(X.size,-70.0),Z.ravel()]; d=np.tile([0,1,0],(X.size,1))
    loc,idx,_=scene.ray.intersects_location(o,d,multiple_hits=False)
    return float(loc[:,1].min()) if len(loc) else 99.0
res={'receptacle_face_y_mm':round(REC_FACE,3),'receptacle_centre_z_mm':round(REC_Z,3),
     'outer_wall_y_at_x0_mm':-P['outer_diameter']/2 if 'outer_diameter' in P else -39.0,
     'inner_wall_y_at_x0_mm':-37.0,'module_stack':f'{SH} mm female header + {SP} mm male-pin spacer + {MT} mm module PCB',
     'usb_opening':{'width_mm':P['usb_exit_width'],'bottom_z_mm':round(P['usb_exit_center_height']-P['usb_exit_height']/2,2),'top':'open up to the lid roof (z 28.0); lid lip notched'},
     'plugs':{}}
# shell vs SuperMini PCB: shell must stay above module PCB top
for name,(w,h) in plugs.items():
    p=plug(w,h); face=REC_FACE-(SHELL-FULL)
    hits={}
    for pn,pm in p.items():
        for cn,m in list(comp.items())+[('enclosure base',base),('lid',lid)]:
            v=vol(pm,m)
            if v>1e-3: hits[f'{pn} vs {cn}']=round(v,3)
    ys=stop_y(w,h)
    depth=min(FULL, FULL+(ys-face))
    slot_bottom=P['usb_exit_center_height']-P['usb_exit_height']/2
    res['plugs'][name]={'interference_mm3':hits or 0,'overmold_face_y_at_full_insertion':round(face,3),
        'first_obstacle_y_for_overmold':round(ys,3),'spare_travel_beyond_full_mate_mm':round(ys-face,3),
        'achieved_mating_depth_mm':round(depth,3),
        'clearance_side_each_mm':round(P['usb_exit_width']/2-w/2,3),'clearance_below_mm':round(REC_Z-h/2-slot_bottom,3),
        'clearance_above_to_lid_roof_mm':round(P['base_height']-(REC_Z+h/2),3),
        'overmold_depth_inside_outer_wall_mm':round(face-(-39.0),3)}
# module vs wall
mod_corner_r=math.hypot(9,uy-11.26)
res['module_pcb_corner_radius_mm']=round(mod_corner_r,3); res['module_corner_to_inner_wall_mm']=round(37-mod_corner_r,3)
res['receptacle_behind_inner_wall_face_mm']=round(REC_FACE-(-37.0),3)
res['module_vs_enclosure_mm3']={k:round(vol(m,base)+vol(m,lid),4) for k,m in list(comp.items())+[('USB-C receptacle',receptacle)]}
res['watertight']={'base':bool(base.is_watertight),'lid':bool(lid.is_watertight)}
print(json.dumps(res,indent=1))
json.dump(res,open(OUT+'/usb_plug_check_revD.json','w'),indent=1)
