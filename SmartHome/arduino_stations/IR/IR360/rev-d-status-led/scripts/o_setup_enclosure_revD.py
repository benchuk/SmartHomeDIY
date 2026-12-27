
"""Rev D step E: enclosure-revD = enclosure-revC + status-LED light pipe through the lid.
Lid: through hole d5.4 at the LED (board x 0, y 22) + top counterbore d8.4 x 0.8 for the light-pipe cap.
Light pipe (separate print, translucent/clear PETG): rod d5.0 from 0.4 mm above the LED to the lid, cap d8.0 x 1.2 (0.4 proud of the lid)."""
import json, re, shutil, hashlib, sys, copy
sys.path.insert(0,'/workspace/ir360-review/rev-d-status-led/scripts'); import pcbmodel as P
W='/workspace/ir360-review/rev-d-status-led'; src=W+'/enclosure-revC'; dst=W+'/enclosure-revD'
if not __import__('os').path.exists(dst): shutil.move(src,dst)
B=P.Board(W+'/stages/D05_final_revD.kicad_pcb')
d=json.load(open(dst+'/pcb-input.json'))
have={c['reference'] for c in d['components']}
tmpl=d['components'][0]
for ref in ['D9','U3','R14','C6','C7']:
    if ref in have: continue
    fx,fy,fr=B.fps[ref]['at']; c=copy.deepcopy(tmpl); c['reference']=ref
    c['center']={**tmpl['center'],'x':round(fx-100,4),'y':round(100-fy,4)}
    if 'rotation' in c: c['rotation']=fr
    for k in list(c):
        if k in ('value','footprint','pads','size'): c.pop(k)
    d['components'].append(c)
d['pcb_sha256']=hashlib.sha256(open(W+'/stages/D05_final_revD.kicad_pcb','rb').read()).hexdigest()
json.dump(d,open(dst+'/pcb-input.json','w'),indent=2)
p=json.load(open(dst+'/parameters.json'))
p.update({'status_led_x':0.0,'status_led_y':22.0,'status_led_height':1.6,'status_window_diameter':5.4,'status_counterbore_diameter':8.4,'status_counterbore_depth':0.8,
          'light_pipe_rod_diameter':5.0,'light_pipe_gap_above_led':0.4,'light_pipe_cap_diameter':8.0,'light_pipe_cap_height':1.2,'light_pipe_cap_proud':0.4})
json.dump(p,open(dst+'/parameters.json','w'),indent=2)
m=open(dst+'/build_enclosure.FCMacro').read()
if 'LidStatusWindow' not in m:
    m=m.replace("    lid_blank=union('LidBlank',[roof,lip])",
"""    # Rev D: status-LED window (through hole + counterbore for the light-pipe cap)
    sx,sy=P['status_led_x'],P['status_led_y']
    lidtools.append(cylinder('LidStatusWindow',P['status_window_diameter']/2,P['lid_thickness']+.4,(sx,sy,P['base_height']-.2)))
    lidtools.append(cylinder('LidStatusCounterbore',P['status_counterbore_diameter']/2,P['status_counterbore_depth']+.1,(sx,sy,values['lid_top']-P['status_counterbore_depth'])))
    lid_blank=union('LidBlank',[roof,lip])""",1)
    m=m.replace("    refbox('ESP32Envelope'","""    # Rev D: WS2812B status LED and the light pipe (separate translucent print) as reference parts
    refbox('StatusLEDEnvelope',(5.0,5.0,P['status_led_height']),(P['status_led_x'],P['status_led_y'],top+P['status_led_height']/2),(.95,.95,.95))
    _z0=top+P['status_led_height']+P['light_pipe_gap_above_led']; _zc=values['lid_top']-P['status_counterbore_depth']+0.05
    _rod=Part.makeCylinder(P['light_pipe_rod_diameter']/2,_zc-_z0,V(P['status_led_x'],P['status_led_y'],_z0))
    _cap=Part.makeCylinder(P['light_pipe_cap_diameter']/2,P['light_pipe_cap_height'],V(P['status_led_x'],P['status_led_y'],_zc))
    _pipe=_rod.fuse(_cap); feature('StatusLightPipe',_pipe,refs,(.85,.92,1.0)); critical.append(_pipe)
    refbox('ESP32Envelope'""",1)
open(dst+'/build_enclosure.FCMacro','w').write(m)
print('patched','LidStatusWindow' in m,'StatusLightPipe' in m, len(d['components']))
