
"""Rev D step A (pcbnew on the Mac): add the status LED group.
D9 WS2812B-5050 (top, under the lid light pipe), U3 SN74AHCT1G125 3.3V->5V buffer, R14 330R data resistor, C6/C7 100nF."""
import sys, os
import pcbnew as pcb
src,dst=sys.argv[1],sys.argv[2]
FP='/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints'
b=pcb.LoadBoard(src); mm=pcb.FromMM
def P(x,y): return pcb.VECTOR2I(mm(x),mm(y))
def net(name):
    n=b.FindNet(name)
    if n is None or n.GetNetCode()<=0:
        n=pcb.NETINFO_ITEM(b,name); b.Add(n)
    return n
# board frame (y up) -> KiCad (y down): kx=100+x, ky=100-y
parts=[('D9','LED_SMD','LED_WS2812B_PLCC4_5.0x5.0mm_P3.2mm','WS2812B-B/W',(0.0,22.0),0,{'1':'V5','2':'','3':'GND','4':'LED_DIN'},{'LCSC':'C114586','MPN':'WS2812B-B/W'}),
       ('U3','Package_TO_SOT_SMD','SOT-23-5','SN74AHCT1G125DBVR',(4.2,15.6),0,{'1':'GND','2':'LED_DATA_3V3','3':'GND','4':'LED_DATA_5V','5':'V5'},{'LCSC':'C7484','MPN':'SN74AHCT1G125DBVR'}),
       ('R14','Resistor_SMD','R_0805_2012Metric','330',(5.2,20.6),90,{'1':'LED_DATA_5V','2':'LED_DIN'},{'LCSC':'C17630','MPN':'0805W8F3300T5E'}),
       ('C6','Capacitor_SMD','C_0805_2012Metric','100nF',(-5.0,21.8),90,{'1':'V5','2':'GND'},{'LCSC':'C1711','MPN':'CL21B104KBCNNNC'}),
       ('C7','Capacitor_SMD','C_0805_2012Metric','100nF',(0.2,15.6),90,{'1':'V5','2':'GND'},{'LCSC':'C1711','MPN':'CL21B104KBCNNNC'})]
for ref,lib,name,val,(x,y),rot,pads,fields in parts:
    f=pcb.FootprintLoad(FP+'/'+lib+'.pretty',name)
    f.SetReference(ref); f.SetValue(val)
    f.SetFPID(pcb.LIB_ID('IR360',ref))
    b.Add(f)
    f.SetPosition(P(100+x,100-y)); f.SetOrientationDegrees(rot)
    for k,v in fields.items(): f.SetField(k,v)
    for p in f.Pads():
        n=pads.get(p.GetNumber(),None)
        if n: p.SetNet(net(n))
        elif n=='' : p.SetNet(net('unconnected-(D9-DOUT-Pad2)'))
    print(ref,name,'pads',[(p.GetNumber(),p.GetNetname()) for p in f.Pads()])
u1=b.FindFootprintByReference('U1')
for p in u1.Pads():
    if p.GetNumber()=='3': p.SetNet(net('LED_DATA_3V3')); print('U1.3 ->',p.GetNetname())
pcb.SaveBoard(dst,b); print('saved')
