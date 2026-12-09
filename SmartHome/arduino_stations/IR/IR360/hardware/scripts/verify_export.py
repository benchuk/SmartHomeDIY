"""Compare raw/final copper and write an inspectable geometry audit plus BOM."""
import csv
import json
from pathlib import Path
from collections import Counter
import pcbnew as p
root=Path(__file__).resolve().parents[1]
a=p.LoadBoard(str(root/'manufacturing/ir360.raw.kicad_pcb'))
b=p.LoadBoard(str(root/'manufacturing/ir360.kicad_pcb'))
def point(x):return (x.x,x.y)
def pads(board):
    return Counter((point(x.GetPosition()),point(x.GetSize()),point(x.GetDrillSize()),x.GetNetname(),x.GetNumber()) for f in board.GetFootprints() for x in f.Pads())
def tracks(board):
    return Counter((x.GetClass(),point(x.GetStart()),point(x.GetEnd()),x.GetWidth(),x.GetLayer(),x.GetNetname(),x.GetDrillValue() if isinstance(x,p.PCB_VIA) else 0) for x in board.GetTracks())
assert pads(a)==pads(b), 'Finishing changed pads/nets/drills'
assert tracks(a)==tracks(b), 'Finishing changed copper'
assert sum(x.GetAttribute()==p.PAD_ATTRIB_NPTH for f in b.GetFootprints() for x in f.Pads())==2
# Deliberate physical pin mapping independent of tscircuit aliases.
f={x.GetReference():x for x in b.GetFootprints()}
def net(ref,pin):return next(x.GetNetname() for x in f[ref].Pads() if x.GetNumber()==str(pin))
assert [net('U1',x) for x in [12,13,14,15,16]]==['IR_RX','IR_TX','V3V3','GND','V5']
for i in [1,2]:
    assert net(f'Q{i}',2)=='GND'
    assert net(f'Q{i}',3)==('DRAIN_A' if i==1 else 'DRAIN_B')
    assert net(f'Q{i}',1)==net(f'R{i+8}',2)==net(f'R{i+10}',1)
for i in range(1,9):
    assert net(f'D{i}',1)==net(f'R{i}',2)
    assert net(f'R{i}',1)=='V5'
    assert net(f'D{i}',2)==('DRAIN_A' if i<=4 else 'DRAIN_B')
assert net('U2',1)=='IR_RX' and net('U2',2)=='GND'
assert net('U2',3)==net('C4',1)==net('C5',1)==net('R13',2)
assert net('C1',1)=='V5' and net('C1',2)=='GND'
report={'pads_identical_to_tscircuit':True,'tracks_and_vias_identical_to_tscircuit':True,'mounting_holes_retained':2,
    'physical_pin_mapping_assertions':'passed','pad_count':sum(pads(b).values()),'track_and_via_count':sum(tracks(b).values()),
    'tscircuit_version':'0.0.2959','kicad_version':p.GetBuildVersion(),
    'hardware_bench_tested':False,'RF_tested':False,'optical_coverage_tested':False}
(root.parent/'docs/evidence/geometry-audit.json').write_text(json.dumps(report,indent=2)+'\n')
rows=[['U1',1,'ESP32-C3 SuperMini','Supplier-specific: verify purchased board','18x22.5 mm; 15.24 mm rows','Manual','USB south; antenna north'],
['U1 sockets',2,'1x8 female 2.54 mm','8 mm tall mating sockets','1x8 P2.54','Manual','Verify socket height and module dimensions'],
['D1 D2 D3 D4 D5 D6 D7 D8',8,'IR 940 nm','TSAL6400','5 mm THT, bent outward','Manual','Carrier pin1=A pin2=K; see assembly drawing'],
['Q1 Q2',2,'N-MOSFET','AO3400A','SOT-23','SMD','1=G 2=S 3=D'],
['R1 R2 R3 R4 R5 R6 R7 R8',8,'56 ohm 1% 0.5W','RC1210FR-0756RL','1210','SMD','Do not substitute lower power rating'],
['R9 R10 R13',3,'100 ohm 1%','RC0805FR-07100RL','0805','SMD','Gate/supply filter'],
['R11 R12',2,'100 kohm 1%','RC0805FR-07100KL','0805','SMD','Gate pulldown'],
['C1',1,'220uF 10V','EEU-FR1A221','D6.3 mm P2.5 mm radial','Manual','Polarized: pin1 positive'],
['C2',1,'10uF 10V X5R','GRM21BR61A106KE19L','0805','SMD','Verify stock and DC-bias capacitance'],
['C3 C5',2,'100nF 16V X7R','GRM21BR71C104KA01L','0805','SMD',''],
['C4',1,'4.7uF 10V X5R','GRM21BR61A475KA73L','0805','SMD',''],
['U2',1,'38kHz receiver','TSOP38438','Minicast P2.54 mm','Manual','1=OUT 2=GND 3=VS'],
]
with (root/'manufacturing/bom.csv').open('w',newline='') as file:
    w=csv.writer(file);w.writerow(['References','Quantity','Value','Manufacturer part number','Package','Assembly','Notes']);w.writerows(rows)
print(json.dumps(report,indent=2))
