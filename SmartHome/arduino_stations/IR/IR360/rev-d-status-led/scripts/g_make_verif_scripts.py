
import re
RB='/workspace/ir360-review/rev-b-tsop-move/verification'; R='/workspace/ir360-review/rev-c-usb-edge'
pl=open(RB+'/path_lengths.py').read()
pl=pl.replace("# Shortest copper path lengths between receiver-filter pads, before vs Rev B.","# Rev C: shortest copper path lengths, Rev B final vs Rev C final (filter loop, 3.3 V feed, IR lines, 5 V feed).")
pl=pl.replace("""for name,f in (("before","../stages/00_before.kicad_pcb"),("revB","../stages/05_gnd_pour.kicad_pcb")):""","""for name,f in (("revB","../stages/00_revB_final.kicad_pcb"),("revC","../stages/11_final.kicad_pcb")):""")
pl=pl.replace("""    res[name]=r""","""    gt=graph(b,"IR_TX"); r["IR_TX pads"]=sorted(f"{p['ref']}.{p['num']}" for p in b.pads if p['net']=="IR_TX")
    for q in r["IR_TX pads"]:
        if q!="U1.13": r[f"IR_TX U1.13->{q}"]=dist(gt,"U1.13",q)
    g5=graph(b,"V5")
    for q in sorted(f"{p['ref']}.{p['num']}" for p in b.pads if p['net']=="V5"):
        if q!="U1.16": r[f"V5 U1.16->{q}"]=dist(g5,"U1.16",q)
    res[name]=r""")
pl=pl.replace('open("filter_path_lengths.json","w")','open("filter_path_lengths_revC.json","w")')
open(R+'/verification/path_lengths_revC.py','w').write(pl)
sp=open(RB+'/spice/run_tsop_filter_revB.py').read()
sp=sp.replace('L=json.load(open("../filter_path_lengths.json"))','L=json.load(open("../filter_path_lengths_revC.json"))')
blk=re.search(r'    elif case=="revB":.*?s\+="Rgndref gndref 0 1u\\n"\n',sp,re.S).group(0)
newb=blk.replace('s="R13 v3v3 r13b 100\\n"','s=seg("f","v3v3","r13in",d["V3V3 U1.14->R13.1"])+"R13 r13in r13b 100\\n"')
assert newb!=blk
newc=newb.replace('elif case=="revB":     # chain R13 - C5 - U2 - C4','elif case=="revC":     # same filter chain; 3.3 V feed from the moved module').replace('d=L["revB"]','d=L["revC"]')
sp=sp.replace(blk,newb+newc)
# drop the old "before" branch usage: cases
sp=re.sub(r'cases=\{.*?\}\n',"""cases={"earlier":("Earlier model (05_tsop_filter, no layout)",1.0,0.8),
       "revB":("Rev B layout + 3.3 V feed track",1.0,0.8),
       "revC":("Rev C layout + 3.3 V feed track",1.0,0.8),
       "revC_3x":("Rev C, parasitics x3 (pessimistic)",1.0,2.4)}
""",sp,count=1,flags=re.S)
sp=sp.replace('filt(c if c!="revB_pour" and c!="revB_3x" else "revB",gk,nh)','filt("revC" if c=="revC_3x" else c,gk,nh)')
sp=sp.replace('filt(c if c not in("revB_pour","revB_3x") else "revB", gk, nh)','filt("revC" if c=="revC_3x" else c, gk, nh)')
sp=sp.replace('cols={"earlier":"k","before":"tab:blue","revB":"tab:green","revB_pour":"tab:orange","revB_3x":"tab:red"}','cols={"earlier":"k","revB":"tab:blue","revC":"tab:green","revC_3x":"tab:red"}')
sp=sp.replace('lw=2 if c=="revB" else 1.2,ls="--" if c in("earlier","revB_3x")','lw=2 if c=="revC" else 1.2,ls="--" if c in("earlier","revC_3x")')
sp=sp.replace('for c in ("earlier","before","revB"):','for c in ("earlier","revB","revC"):')
sp=sp.replace('B=trs["revB_B"]','B=trs["revC_B"]').replace('(Rev B run)','(Rev C run)')
sp=sp.replace('SPICE check of the Rev B layout','SPICE check after the Rev C module move')
sp=sp.replace('"topology_before":"C4 - R13 - C5 - U2","topology_revB":"R13 - C5 - U2 - C4"','"topology_revB_revC":"V3V3 feed - R13 - C5 - U2 - C4 (filter parts unchanged in Rev C)"')
sp=sp.replace('tsop_filter_revB_results.json','tsop_filter_revC_results.json').replace('tsop_filter_revB_comparison.png','tsop_filter_revC_comparison.png')
sp=sp.replace('# Receiver supply filter (R13 100R, C4 4.7uF, C5 100nF): earlier model vs layout parasitics of the old and the Rev B layout.','# Rev C: receiver supply filter re-check after moving the SuperMini (longer/shorter 3.3 V feed). Filter parts unchanged.')
open(R+'/verification/spice/run_tsop_filter_revC.py','w').write(sp)
print('ok', sp.count('revB_pour'), sp.count('"before"'))
