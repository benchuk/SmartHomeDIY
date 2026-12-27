
"""Rev C step F: set up enclosure-revC (copy of enclosure-revB) for the module at the -Y wall.
- pcb-input.json: new outline + moved component centres from the final Rev C board
- parameters.json: USB opening now sized for a straight USB-C plug overmold at the relocated receptacle
- macro: module envelopes follow U1 with a realistic socket stack (8.5 mm female header + 2.5 mm male-pin spacer),
  and a small support post under the PCB tab that carries the module."""
import json, math, re, shutil, hashlib, sys
sys.path.insert(0,'/workspace/ir360-review/rev-c-usb-edge/scripts')
import pcbmodel as P
src='/workspace/ir360-review/rev-b-tsop-move/enclosure-revB'; dst='/workspace/ir360-review/rev-c-usb-edge/enclosure-revC'
shutil.copytree(src,dst,dirs_exist_ok=True,ignore=shutil.ignore_patterns('*.FCBak','build.log'))
B=P.Board('/workspace/ir360-review/rev-c-usb-edge/stages/11_final.kicad_pcb')
d=json.load(open(dst+'/pcb-input.json'))
g=json.load(open('/workspace/ir360-review/rev-c-usb-edge/stages/revC_geometry.json'))
d['outline']=[{'x':round(x,4),'y':round(y,4)} for x,y in g['outline_board']]
for c in d['components']:
    ref=c['reference']
    if ref in B.fps:
        fx,fy,fr=B.fps[ref]['at']; old=dict(c['center'])
        c['center']={**c['center'],'x':round(fx-100,4),'y':round(100-fy,4)}
        if 'rotation' in c: c['rotation']=fr
        if abs(old['x']-c['center']['x'])>1e-3 or abs(old['y']-c['center']['y'])>1e-3: print('moved',ref,old,'->',c['center'])
d['pcb_sha256']=hashlib.sha256(open('/workspace/ir360-review/rev-c-usb-edge/stages/11_final.kicad_pcb','rb').read()).hexdigest()
json.dump(d,open(dst+'/pcb-input.json','w'),indent=2)
p=json.load(open(dst+'/parameters.json'))
p['usb_exit_width']=14.0; p['usb_exit_height']=10.6; p['usb_exit_center_height']=23.4
p['module_socket_height']=8.5; p['module_spacer_height']=2.5; p['module_pcb_thickness']=1.0
json.dump(p,open(dst+'/parameters.json','w'),indent=2)
m=open(dst+'/build_enclosure.FCMacro').read()
old_env=re.search(r"    refbox\('SuperMiniEnvelope'.*?\n    refbox\('ESP32Envelope'[^\n]*\n",m,re.S).group(0)
new_env='''    # Rev C: module envelopes follow U1 (moved to the -Y wall). Stack: 8.5 mm female header + 2.5 mm male-pin spacer,
    # module PCB 1.0 mm, USB-C receptacle 8.94 x 7.35 x 3.26 mm overhanging the module end by 1.35 mm.
    u1=components['U1']['center'];uy=u1['y'];sh=P.get('module_socket_height',8.5);sp=P.get('module_spacer_height',2.5);mt=P.get('module_pcb_thickness',1.0)
    mb=top+sh+sp
    refbox('SuperMiniEnvelope',(18,22.52,mt),(0,uy,mb+mt/2),(.05,.17,.19))
    for i,x in enumerate([-7.62,7.62],1):
        refbox(f'ModuleSocket{i}',(2.54,20.32,sh),(x,uy,top+sh/2),(.08,.08,.08))
        refbox(f'ModulePinSpacer{i}',(2.54,20.32,sp),(x,uy,top+sh+sp/2),(.12,.12,.12))
    refbox('USBSocketEnvelope',(8.94,7.35,3.26),(0,uy-12.6+7.35/2,mb+mt+1.63),(.7,.71,.74))
    refbox('AntennaEnvelope',(3.2,5,1.2),(0,uy+9,mb+mt+0.6),(.8,.65,.4))
    refbox('ESP32Envelope',(5,5,1.2),(0,uy,mb+mt+0.6),(.12,.12,.12))
'''
m=m.replace(old_env,new_env)
# support post under the module tab (plastic touches only the bottom GND pour)
m=m.replace("    components={p['reference']:p for p in PCB['components']}\n",
"""    components={p['reference']:p for p in PCB['components']}
    _u1=components['U1']['center']
    supports.append(cylinder('USBTabSupport',2.0,P['pcb_standoff_height']+.05,(0,_u1['y']-7.5,P['floor_thickness']-.05)))
""",1)
open(dst+'/build_enclosure.FCMacro','w').write(m)
print('patched', 'USBTabSupport' in m, 'ModulePinSpacer' in m)
