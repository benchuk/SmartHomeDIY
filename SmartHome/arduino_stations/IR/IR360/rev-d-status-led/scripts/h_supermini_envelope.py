
"""Rev C: SuperMini envelope with the real socket stack (8.5 mm female header + 2.5 mm male-pin spacer, 1.0 mm module PCB,
USB-C receptacle 8.94 x 7.35 x 3.26 mm overhanging the module end by 1.35 mm). VRML units = 0.1 inch. Model +y = KiCad -y."""
def v(values): return ' '.join(str(round(x / 2.54, 6)) for x in values)
def box(center, size, color):
    return f'Transform {{ translation {v(center)} children [ Shape {{ appearance Appearance {{ material Material {{ diffuseColor {color} }} }} geometry Box {{ size {v(size)} }} }} ] }}\n'
SH,SP,MT=8.5,2.5,1.0; mb=SH+SP; mt=mb+MT
m='#VRML V2.0 utf8\n'+box((0,0,mb+MT/2),(18,22.52,MT),'0.02 0.10 0.12')
for x in (-7.62,7.62):
    m+=box((x,0,SH/2),(2.54,20.32,SH),'0.035 0.035 0.04')
    m+=box((x,0,SH+SP/2),(2.54,20.32,SP),'0.10 0.10 0.11')
    for i in range(8): m+=box((x,8.89-i*2.54,mt+0.5),(.6,.6,1.0),'0.72 0.67 0.40')
m+=box((0,-12.6+7.35/2,mt+1.63),(8.94,7.35,3.26),'0.70 0.72 0.76')
m+=box((0,-12.62,mt+1.63),(7.0,0.05,1.8),'0.02 0.025 0.03')
m+=box((0,0,mt+0.6),(5,5,1.2),'0.08 0.08 0.09')
m+=box((0,9.0,mt+0.6),(3.2,5,1.2),'0.75 0.62 0.41')
m+=box((-4,-6,mt+0.7),(3,3,1.4),'0.65 0.65 0.65')
m+=box((4,-6,mt+0.7),(3,3,1.4),'0.65 0.65 0.65')
open('/workspace/ir360-review/rev-c-usb-edge/models/SuperMini-envelope.wrl','w').write(m); print(len(m))
