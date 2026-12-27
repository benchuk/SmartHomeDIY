import csv,re
D="/workspace/ir360-pcba-quote/"
b=list(csv.DictReader(open(D+"ir360-revD-jlcpcb-bom.csv")))
c=list(csv.DictReader(open(D+"ir360-revD-jlcpcb-cpl.csv")))
bd=[]
for r in b:
    assert not re.search(r'\w\d+\s*-\s*\w*\d+', r["Designator"]), r
    bd += [x.strip() for x in r["Designator"].split(",")]
cd=[r["Designator"] for r in c]
print("BOM designators",len(bd),"unique",len(set(bd)),"CPL",len(cd),"unique",len(set(cd)))
print("BOM-CPL",sorted(set(bd)-set(cd)),"CPL-BOM",sorted(set(cd)-set(bd)))
print("layers",set(r["Layer"] for r in c))
print("headers", list(b[0].keys()), list(c[0].keys()))
