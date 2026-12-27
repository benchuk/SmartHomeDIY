import csv
src="/workspace/ir360-review/rev-d-status-led/kicad-project-revD/assembly/smd-placement.csv"
rows=list(csv.DictReader(open(src,encoding="utf-8")))
lines=["Designator,Mid X,Mid Y,Layer,Rotation"]
for r in rows:
    assert r["Side"]=="top"
    lines.append(f'{r["Ref"]},{float(r["PosX"]):.4f}mm,{float(r["PosY"]):.4f}mm,Top,{float(r["Rot"]):.4f}')
open("/workspace/ir360-pcba-quote/ir360-revD-jlcpcb-cpl.csv","w").write("\n".join(lines)+"\n")
bom='''Comment,Designator,Footprint,LCSC Part #
10uF 25V X5R 0805,C2,C_0805_2012Metric,C15850
100nF 50V X7R 0805,"C3,C5,C6,C7",C_0805_2012Metric,C49678
4.7uF 25V X5R 0805,C4,C_0805_2012Metric,C1779
WS2812B-B-V6 5050 RGB LED,D9,LED_WS2812B_PLCC4_5.0x5.0mm_P3.2mm,C52941391
AO3400A N-MOSFET,"Q1,Q2",SOT-23,C20917
56R 1% 0.5W 1210,"R1,R2,R3,R4,R5,R6,R7,R8",R_1210_3225Metric,C606195
100R 1% 0805,"R9,R10,R13",R_0805_2012Metric,C17408
100k 1% 0805,"R11,R12",R_0805_2012Metric,C149504
330R 1% 0805,R14,R_0805_2012Metric,C17630
SN74AHCT1G125DBVR,U3,SOT-23-5,C7484
'''
open("/workspace/ir360-pcba-quote/ir360-revD-jlcpcb-bom.csv","w").write(bom)
