"""Finish tscircuit exports with assembly graphics, portable models and a local footprint library.
Run with KiCad's bundled Python. Electrical pads, nets and routes stay as exported.
"""
import math
import shutil
from pathlib import Path
import pcbnew as pcb
import wx

app = wx.App(False)
root = Path(__file__).resolve().parents[1]
out = root / 'manufacturing'
models = root / 'models'
models.mkdir(exist_ok=True)
board = pcb.LoadBoard(str(out / 'ir360.raw.kicad_pcb'))

# Simplified envelope models, millimetres converted to KiCad VRML units (0.1 inch).
def v(values): return ' '.join(str(round(x / 2.54, 6)) for x in values)
def box(center, size, color):
    return f'Transform {{ translation {v(center)} children [ Shape {{ appearance Appearance {{ material Material {{ diffuseColor {color} }} }} geometry Box {{ size {v(size)} }} }} ] }}\n'
def cylinder(center, radius, length, color):
    points=[]
    n=32
    for y in [-length/2,length/2]:
        for i in range(n):
            a=2*math.pi*i/n
            points.append((center[0]+radius*math.cos(a),center[1]+y,center[2]+radius*math.sin(a)))
    faces=[]
    for i in range(n): faces += [i,(i+1)%n,(i+1)%n+n,i+n,-1]
    faces += list(reversed(range(n)))+[-1]+list(range(n,2*n))+[-1]
    return 'Shape { appearance Appearance { material Material { diffuseColor '+color+' } } geometry IndexedFaceSet { solid FALSE creaseAngle 0.8 coord Coordinate { point [ '+', '.join(v(p) for p in points)+' ] } coordIndex [ '+' '.join(map(str,faces))+' ] } }\n'
module = '#VRML V2.0 utf8\n' + box((0,0,8.6),(18,22.5,1.2),'0.02 0.10 0.12')
for x in [-7.62,7.62]:
    module += box((x,0,4),(2.54,20.32,8),'0.035 0.035 0.04')
    for i in range(8): module += box((x,8.89-i*2.54,8.6),(.55,.55,2),'0.72 0.67 0.40')
module += box((0,-9,10.5),(8.8,7.2,2.6),'0.65 0.68 0.72')
module += box((0,-12.65,10.5),(7,0.2,1.6),'0.02 0.025 0.03')
module += box((0,0,9.8),(5,5,1.2),'0.08 0.08 0.09')
module += box((0,9.0,9.8),(3.2,5,1.2),'0.75 0.62 0.41')
module += box((-4,-6,9.9),(3,3,1.4),'0.65 0.65 0.65')
module += box((4,-6,9.9),(3,3,1.4),'0.65 0.65 0.65')
(models/'SuperMini-envelope.wrl').write_text(module)
led = '#VRML V2.0 utf8\n'
for x in [-1.27,1.27]:
    led += box((x,0,1.75),(.5,.5,3.5),'0.65 0.65 0.67')
    led += box((x,1,3.5),(.5,2,.5),'0.65 0.65 0.67')
led += cylinder((0,5.5,3.5),2.5,8,'0.12 0.15 0.23')
led += cylinder((0,1.6,3.5),2.9,.5,'0.10 0.12 0.18')
(models/'TSAL6400-bent-envelope.wrl').write_text(led)
receiver = '#VRML V2.0 utf8\n'
for x in [-2.54,0,2.54]: receiver += box((x,0,1.5),(.5,.5,3),'0.65 0.65 0.65')
receiver += box((0,-1,6.5),(6.8,4.8,7),'0.06 0.04 0.06')
(models/'TSOP38438-envelope.wrl').write_text(receiver)
lib = Path('/Applications/KiCad/KiCad.app/Contents/SharedSupport/3dmodels')
stock = {
    'R1210': 'Resistor_SMD.3dshapes/R_1210_3225Metric.step',
    'R0805': 'Resistor_SMD.3dshapes/R_0805_2012Metric.step',
    'C0805': 'Capacitor_SMD.3dshapes/C_0805_2012Metric.step',
    'SOT23': 'Package_TO_SOT_SMD.3dshapes/SOT-23.step',
    'BULK': 'Capacitor_THT.3dshapes/CP_Radial_D6.3mm_P2.50mm.step',
}
for name,path in stock.items(): shutil.copy2(lib/path, models/(name+'.step'))
positions = {
'U1':(100,96),'U2':(100,125.5),'Q1':(87,102),'Q2':(113,102),
'R1':(117,90.5),'R2':(114.8,78.5),'R3':(85.2,78.5),'R4':(83,90.5),
'R5':(81,105),'R6':(91,116),'R7':(109,116),'R8':(119,105),
'R9':(84.5,109),'R10':(115.5,109),'R11':(88,114.6),'R12':(115.5,112),
'R13':(101,115.9),'C1':(83,118),'C2':(108,108),'C3':(108,111),
'C4':(94.9,121),'C5':(104.8,124.4),
}
hole_index=0
for footprint in list(board.GetFootprints()):
    if not footprint.GetReference():
        if list(footprint.Pads()):
            hole_index+=1
            footprint.SetReference(f'H{hole_index}')
        else:
            board.Remove(footprint)
            continue
    ref = footprint.GetReference()
    # Keep package envelopes on fabrication layers, including LED overhang and antenna.
    for item in footprint.GraphicalItems():
        if item.GetLayer()==pcb.F_SilkS: item.SetLayer(pcb.F_Fab)
        elif item.GetLayer()==pcb.B_SilkS: item.SetLayer(pcb.B_Fab)
    footprint.Value().SetVisible(False)
    text=footprint.Reference()
    text.SetVisible(True)
    text.SetTextSize(pcb.VECTOR2I(pcb.FromMM(1),pcb.FromMM(1)))
    text.SetTextThickness(pcb.FromMM(.15))
    text.SetTextAngle(pcb.EDA_ANGLE(0,pcb.DEGREES_T))
    text.SetLayer(pcb.F_SilkS)
    if ref.startswith('D'):
        i=int(ref[1:])-1; a=math.radians(22.5+45*i)
        sx=1.2*math.copysign(1,math.cos(a)) if math.sin(a)>.85 else 0
        pos=(100+25.5*math.cos(a)+sx,100-25.5*math.sin(a))
    elif ref.startswith('H'):
        pos=(pcb.ToMM(footprint.GetPosition().x),pcb.ToMM(footprint.GetPosition().y)+3)
    elif ref.startswith('TP'):
        text.SetLayer(pcb.B_SilkS);text.SetMirrored(True)
        pos=(pcb.ToMM(footprint.GetPosition().x),104)
    else:pos=positions[ref]
    text.SetPosition(pcb.VECTOR2I(pcb.FromMM(pos[0]),pcb.FromMM(pos[1])))
    if ref=='U1': model='SuperMini-envelope.wrl'
    elif ref=='U2':model='TSOP38438-envelope.wrl'
    elif ref.startswith('D'):model='TSAL6400-bent-envelope.wrl'
    elif ref.startswith('Q'):model='SOT23.step'
    elif ref=='C1':model='BULK.step'
    elif ref.startswith('C'):model='C0805.step'
    elif ref.startswith('R'):model='R1210.step' if int(ref[1:])<=8 else 'R0805.step'
    else:model=None
    if model:
        m=pcb.FP_3DMODEL();m.m_Filename='${KIPRJMOD}/../models/'+model
        if ref=='C1':m.m_Offset.x=-1.25
        footprint.Models().push_back(m)
    # Each generated footprint gets its own retained library entry.
    footprint.SetFPID(pcb.LIB_ID('IR360',ref))
    if any(p.GetAttribute() in (pcb.PAD_ATTRIB_PTH,pcb.PAD_ATTRIB_NPTH) for p in footprint.Pads()):
        footprint.SetAttributes(pcb.FP_THROUGH_HOLE)
    else:footprint.SetAttributes(pcb.FP_SMD)
    if ref.startswith(("TP","H")):
        footprint.SetAttributes(footprint.GetAttributes() | pcb.FP_EXCLUDE_FROM_BOM | pcb.FP_EXCLUDE_FROM_POS_FILES)
    fpdir=out/'IR360.pretty';fpdir.mkdir(exist_ok=True)
    pcb.PCB_IO_MGR.FindPlugin(pcb.PCB_IO_MGR.KICAD_SEXP).FootprintSave(str(fpdir),footprint)
(out/'fp-lib-table').write_text('(fp_lib_table\n (lib (name "IR360")(type "KiCad")(uri "${KIPRJMOD}/IR360.pretty")(options "")(descr "IR360 generated project footprints"))\n)\n')
for item in board.GetDrawings():
    if item.GetLayer()==pcb.F_SilkS:
        item.SetLayer(pcb.F_Fab)
# Backside legends stay readable during probing, outside exposed test pads.
for text,y in [('IR 360 - REV A',93),('5V USB / 1A MIN',96),('TP1 5V  TP2 GND',108),('TP3 TX  TP4 RX',111)]:
    t=pcb.PCB_TEXT(board);t.SetText(text);t.SetLayer(pcb.B_SilkS);t.SetMirrored(True)
    t.SetTextSize(pcb.VECTOR2I(pcb.FromMM(1),pcb.FromMM(1)))
    t.SetTextThickness(pcb.FromMM(.15));t.SetPosition(pcb.VECTOR2I(pcb.FromMM(100),pcb.FromMM(y)))
    board.Add(t)
pcb.SaveBoard(str(out/'ir360.kicad_pcb'),board)
print('Finished KiCad board; retained all exported copper and nets.')
