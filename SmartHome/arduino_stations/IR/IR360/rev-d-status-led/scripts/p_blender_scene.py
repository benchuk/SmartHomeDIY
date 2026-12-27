
# Rev D Blender scene: assembled IR360 with the status-LED light pipe. Renders "off" and "lit" passes per view
# (Cycles, linear light => any LED colour = off + colour * (lit - off), composited later in Python).
# usage: blender -b -P p_blender_scene.py -- <workdir> <job>   job = stills | turntable
import bpy, sys, math, json, os, mathutils
argv=sys.argv[sys.argv.index('--')+1:]; WD=argv[0]; JOB=argv[1]; OUT=os.path.join(WD,'out'); os.makedirs(OUT,exist_ok=True)
P={'base_height':28.0,'lid_thickness':2.4,'led':(0.0,22.0),'pcb_top':9.0,'cap_proud':0.45}
LID_TOP=P['base_height']+P['lid_thickness']
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.unit_settings.scale_length=0.001
sc.render.engine='CYCLES'
try:
    pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices()
    for d in pr.devices: d.use=True
    sc.cycles.device='GPU'
except Exception as e: print('GPU setup failed',e)
sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_depth='16'
sc.render.film_transparent=False
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.020,0.022,0.028,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.0
def mat(name,col,rough=0.5,trans=0.0,emis=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    b.inputs['Transmission Weight'].default_value=trans
    if emis is not None: b.inputs['Emission Color'].default_value=(1,1,1,1); b.inputs['Emission Strength'].default_value=0.0
    return m
M_case=mat('case_black_petg',(0.045,0.047,0.055),0.42)
M_lid=mat('lid_black_petg',(0.05,0.052,0.06),0.38)
M_pipe=mat('pipe_frosted_petg',(0.85,0.87,0.9),0.55,0.55,emis=True)
M_ledsrc=mat('led_source',(1,1,1),0.5,emis=True)
def stl(fn,name,m):
    bpy.ops.wm.stl_import(filepath=os.path.join(WD,fn)); o=bpy.context.selected_objects[0]; o.name=name; o.data.materials.clear(); o.data.materials.append(m)
    bpy.ops.object.shade_auto_smooth(angle=math.radians(35)) if hasattr(bpy.ops.object,'shade_auto_smooth') else None
    return o
base=stl('ir360-base.stl','Base',M_case)
lid=stl('ir360-lid.stl','Lid',M_lid); lid.data.transform(mathutils.Matrix(((1,0,0,0),(0,-1,0,0),(0,0,-1,LID_TOP),(0,0,0,1)))); lid.data.flip_normals()
pipe=stl('ir360-status-light-pipe.stl','LightPipe',M_pipe); pipe.data.transform(mathutils.Matrix(((1,0,0,0),(0,-1,0,0),(0,0,-1,0),(0,0,0,1)))); pipe.data.flip_normals()
zs=[v.co.z for v in pipe.data.vertices]; pipe.data.transform(mathutils.Matrix.Translation((P['led'][0],P['led'][1],LID_TOP+P['cap_proud']-max(zs))))
for o in (lid,pipe): o.data.update()
# PCB (KiCad GLB, metres, origin at the board centre)
before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(WD,'board.glb')); pcb=[o for o in bpy.data.objects if o not in before]
root=bpy.data.objects.new('PCB',None); sc.collection.objects.link(root)
for o in pcb:
    if o.parent is None: o.parent=root
root.scale=(1,1,1)  # KiCad GLB is already in mm here
bpy.context.view_layer.update()
mins=[];maxs=[]
for o in pcb:
    if o.type=='MESH':
        for c in o.bound_box:
            v=o.matrix_world@mathutils.Vector(c); mins.append(v); maxs.append(v)
zmin=min(v.z for v in mins); xmin=min(v.x for v in mins); xmax=max(v.x for v in maxs); ymin=min(v.y for v in mins); ymax=max(v.y for v in maxs)
print('PCB bbox before shift',xmin,xmax,ymin,ymax,zmin)
root.location.z=P['pcb_top']-1.6-zmin; bpy.context.view_layer.update()
# small emitter on the LED die (for the cutaway; the light-pipe emission does the rest)
bpy.ops.mesh.primitive_cylinder_add(radius=1.2,depth=0.1,location=(P['led'][0],P['led'][1],P['pcb_top']+1.6+0.05)); src=bpy.context.object; src.name='LEDdie'; src.data.materials.append(M_ledsrc)
# light: soft key + rim
def light(name,typ,loc,energy,size=None,rot=None):
    d=bpy.data.lights.new(name,typ); d.energy=energy
    if size: d.size=size
    o=bpy.data.objects.new(name,d); sc.collection.objects.link(o); o.location=loc
    if rot: o.rotation_euler=rot
    return o
light('Key','SUN',(0,0,100),1.5,rot=(math.radians(40),0,math.radians(-35))).data.angle=math.radians(12)
light('Rim','SUN',(0,0,100),1.0,rot=(math.radians(70),0,math.radians(150)))
floor_m=mat('floor',(0.06,0.065,0.08),0.6)
bpy.ops.mesh.primitive_plane_add(size=2000,location=(0,0,-0.01)); fl=bpy.context.object; fl.data.materials.append(floor_m)
tgt=bpy.data.objects.new('Target',None); sc.collection.objects.link(tgt); tgt.location=(0,4,14)
cd=bpy.data.cameras.new('Cam'); cd.lens=60; cd.clip_start=1; cd.clip_end=5000
cam=bpy.data.objects.new('Cam',cd); sc.collection.objects.link(cam); sc.camera=cam
c=cam.constraints.new('TRACK_TO'); c.target=tgt; c.track_axis='TRACK_NEGATIVE_Z'; c.up_axis='UP_Y'
def place(elev,azim,dist,target=(0,4,14),lens=60):
    tgt.location=target; cd.lens=lens; e=math.radians(elev); a=math.radians(azim)
    cam.location=(target[0]+dist*math.cos(e)*math.cos(a), target[1]+dist*math.cos(e)*math.sin(a), target[2]+dist*math.sin(e))
def setlit(on, s=2.5):
    M_pipe.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=s if on else 0.0
    M_ledsrc.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=(40.0 if on else 0.0)
def shot(name,res=(1280,960),samples=64):
    sc.render.resolution_x,sc.render.resolution_y=res; sc.cycles.samples=samples
    for on in (False,True):
        setlit(on); sc.render.filepath=os.path.join(OUT,f'{name}_{"lit" if on else "off"}.png'); bpy.ops.render.render(write_still=True)
    # pixel position of the cap centre
    from bpy_extras.object_utils import world_to_camera_view
    co=world_to_camera_view(sc,cam,mathutils.Vector((P['led'][0],P['led'][1],LID_TOP+P['cap_proud'])))
    return [co.x*res[0],(1-co.y)*res[1]]
meta={}
if JOB=='stills':
    place(36,-118,190); meta['hero']=shot('hero')
    place(89.0,-90,170,target=(0,0,14)); meta['top']=shot('top')
    place(12,-60,175,target=(0,0,12)); meta['low']=shot('low')
    place(48,-110,70,target=(0,20,28),lens=70); meta['closeup']=shot('closeup')
    # exploded: lid +26 mm, light pipe +14 mm above it
    lid.location.z=26; pipe.location.z=40
    place(22,-118,240,target=(0,4,30)); meta['exploded']=shot('exploded')
    lid.location.z=0; pipe.location.z=0
    # cutaway through the light-pipe axis (plane x = 0), viewed from -x
    bpy.ops.mesh.primitive_cube_add(size=300,location=(-150,0,0)); cutter=bpy.context.object; cutter.hide_render=True; cutter.hide_viewport=True
    for o in [base,lid,pipe]+[o for o in pcb if o.type=='MESH']:
        bb=[o.matrix_world@mathutils.Vector(c) for c in o.bound_box]; mx=max(v.x for v in bb); mn=min(v.x for v in bb)
        if mx<0.2 and o not in (base,lid,pipe): o.hide_render=True; continue
        if mn<0:
            m=o.modifiers.new('cut','BOOLEAN'); m.operation='DIFFERENCE'; m.object=cutter; m.solver='EXACT' if o in (base,lid,pipe) else 'FLOAT'
    place(18,-168,150,target=(0,10,16),lens=55); meta['cutaway']=shot('cutaway')
else:
    n=int(argv[2]) if len(argv)>2 else 72
    for i in range(n):
        a=-118+360*i/n; place(30,a,200); meta[f'tt_{i:03d}']=shot(f'tt_{i:03d}',res=(960,720),samples=40)
json.dump(meta,open(os.path.join(OUT,f'meta_{JOB}.json'),'w'),indent=1)
print('DONE',JOB)
