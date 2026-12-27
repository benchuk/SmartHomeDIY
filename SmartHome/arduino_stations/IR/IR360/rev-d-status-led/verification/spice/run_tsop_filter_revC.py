# Rev C: receiver supply filter re-check after moving the SuperMini (longer/shorter 3.3 V feed). Filter parts unchanged.
import numpy as np, subprocess, os, json, sys
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,"/workspace/ir360-review/simulation-and-power/spice-full")
SRC=open("/workspace/ir360-review/simulation-and-power/spice-full/run_spice_full.py").read()
# reuse board()/env helpers from the earlier script without re-running its plots
ns={}
exec(SRC.split("R={}")[0].replace('os.chdir(os.path.dirname(os.path.abspath(__file__)))',''), ns)
board, env_pwl, VECS = ns["board"], ns["env_pwl"], ns["VECS"]
L=json.load(open("../filter_path_lengths_revC.json"))
NH_PER_MM=0.8          # approx. inductance of a narrow PCB track, nH/mm
R_PER_MM=1.7e-3        # 0.3 mm track, 1 oz copper, ohm/mm
def seg(name,a,b,mm,k=1.0):
    return f"R{name} {a} {name}x {max(mm*R_PER_MM,1e-6):.6g}\nL{name} {name}x {b} {max(mm*NH_PER_MM*k,1e-4):.6g}n\n"
def filt(case, gnd_k=1.0, nh=NH_PER_MM):
    global NH_PER_MM
    old=NH_PER_MM; NH_PER_MM=nh
    if case=="earlier":
        s="""R13 v3v3 vs 100
C4 vs c4n 4.7u IC=3.265
Resr4 c4n 0 20m
C5 vs 0 100n IC=3.265
"""
    elif case=="before":   # chain C4 - R13 - C5 - U2
        d=L["before"]; k1=[k for k in d if k.endswith("R13.2->C4.1")][0]; k2=[k for k in d if k.endswith("R13.2->C5.1")][0]; k3=[k for k in d if k.endswith("C5.1->U2.3")][0]
        s="R13 v3v3 r13b 100\n"+seg("a","r13b","c4p",d[k1])+seg("b","r13b","c5p",d[k2])+seg("c","c5p","vs",d[k3])
        s+="C4 c4p c4n 4.7u IC=3.265\nResr4 c4n c4g 20m\n"+seg("g4","c4g","gndref",d["GND C4.2->U2.2"],gnd_k)
        s+="C5 c5p c5n 100n IC=3.265\n"+seg("g5","c5n","gndref",d["GND C5.2->U2.2"],gnd_k)
        s+="Rgndref gndref 0 1u\n"
    elif case=="revB":     # chain R13 - C5 - U2 - C4
        d=L["revB"]; k1=[k for k in d if k.endswith("R13.2->C5.1")][0]; k2=[k for k in d if k.endswith("C5.1->U2.3")][0]; k3=[k for k in d if k.endswith("U2.3->C4.1")][0]
        s=seg("f","v3v3","r13in",d["V3V3 U1.14->R13.1"])+"R13 r13in r13b 100\n"+seg("a","r13b","c5p",d[k1])+seg("b","c5p","vs",d[k2])+seg("c","vs","c4p",d[k3])
        s+="C4 c4p c4n 4.7u IC=3.265\nResr4 c4n c4g 20m\n"+seg("g4","c4g","gndref",d["GND C4.2->U2.2"],gnd_k)
        s+="C5 c5p c5n 100n IC=3.265\n"+seg("g5","c5n","gndref",d["GND C5.2->U2.2"],gnd_k)
        s+="Rgndref gndref 0 1u\n"
    elif case=="revC":     # same filter chain; 3.3 V feed from the moved module
        d=L["revC"]; k1=[k for k in d if k.endswith("R13.2->C5.1")][0]; k2=[k for k in d if k.endswith("C5.1->U2.3")][0]; k3=[k for k in d if k.endswith("U2.3->C4.1")][0]
        s=seg("f","v3v3","r13in",d["V3V3 U1.14->R13.1"])+"R13 r13in r13b 100\n"+seg("a","r13b","c5p",d[k1])+seg("b","c5p","vs",d[k2])+seg("c","vs","c4p",d[k3])
        s+="C4 c4p c4n 4.7u IC=3.265\nResr4 c4n c4g 20m\n"+seg("g4","c4g","gndref",d["GND C4.2->U2.2"],gnd_k)
        s+="C5 c5p c5n 100n IC=3.265\n"+seg("g5","c5n","gndref",d["GND C5.2->U2.2"],gnd_k)
        s+="Rgndref gndref 0 1u\n"
    NH_PER_MM=old
    return s+"Itsop vs 0 DC 0.35m\n"
def spice(net,tag):
    open(tag+".cir","w").write(net)
    o=subprocess.run(["ngspice","-b",tag+".cir"],capture_output=True,text=True); open(tag+".log","w").write(o.stdout+o.stderr)
def load(fn):
    hdr=open(fn).readline().split(); d=np.loadtxt(fn,skiprows=1); return {h:d[:,k] for k,h in enumerate(hdr)}
cases={"earlier":("Earlier model (05_tsop_filter, no layout)",1.0,0.8),
       "revB":("Rev B layout + 3.3 V feed track",1.0,0.8),
       "revC":("Rev C layout + 3.3 V feed track",1.0,0.8),
       "revC_3x":("Rev C, parasitics x3 (pessimistic)",1.0,2.4)}
res={}
acs={}
for c,(lab,gk,nh) in cases.items():
    f=filt("revC" if c=="revC_3x" else c,gk,nh)
    if c=="earlier":
        f="""R13 in vs 100
C4 vs c4n 4.7u
Resr4 c4n l4 20m
L4 l4 0 1n
C5 vs c5n 100n
L5 c5n 0 0.5n
"""
        src="in"
    else: src="v3v3"
    net=f"""* TSOP filter AC ({lab})
Vin {src} 0 AC 1
{f}.control
set wr_singlescale
set wr_vecnames
ac dec 100 10 100meg
wrdata {c}_ac.dat vdb(vs)
.endc
.end
"""
    spice(net,c+"_ac"); d=load(c+"_ac.dat"); fr=list(d.values())[0]; db=list(d.values())[-1]; acs[c]=(fr,db)
    m=(fr>5e6); 
    res[c]={"label":lab,"corner_Hz":float(fr[np.argmax(db<-3)]),"atten_38kHz_dB":float(np.interp(38e3,fr,db)),
            "atten_1MHz_dB":float(np.interp(1e6,fr,db)),"atten_10MHz_dB":float(np.interp(1e7,fr,db)),
            "worst_above_5MHz_dB":float(db[m].max()),"freq_of_worst_above_5MHz_Hz":float(fr[m][np.argmax(db[m])])}
# ---- transients: IR burst only (A) and IR burst + Wi-Fi spikes (B)
ON,OFF=0.5e-3,2.5e-3; envA=env_pwl(ON,OFF)
WIFI="Iwifi v3v3 0 PULSE(0 270m 1.0m 5u 5u 0.6m 10m)\nIwifi2 v3v3 0 PULSE(0 270m 2.7m 5u 5u 0.25m 10m)"
trs={}
for c,(lab,gk,nh) in cases.items():
    for kind,wifi in (("A",""),("B",WIFI)):
        net=board(envA,wifi=wifi)
        base="""R13 v3v3 vs 100
C4 vs c4n 4.7u IC=3.265
Resr4 c4n 0 20m
C5 vs 0 100n IC=3.265
Itsop vs 0 DC 0.35m
"""
        assert base in net
        net=net.replace(base, filt("revC" if c=="revC_3x" else c, gk, nh))
        tag=f"{c}_{kind}"
        net=net.replace(".end",f""".control
set wr_singlescale
set wr_vecnames
tran 50e-9 3e-3 0 50e-9 uic
linearize
wrdata {tag}.dat time v(v3v3) v(vs)
.endc
.end
""")
        spice(net,tag); trs[tag]=load(tag+".dat")
    A=trs[c+"_A"]; B=trs[c+"_B"]
    t=A["time"]*1e3; burst=(t>1.0)&(t<2.4)
    tb=B["time"]*1e3; wb=tb>0.15
    r=res[c]
    r["vs_dc_V"]=float(A["v(vs)"][t<0.4].mean())
    r["vs_ripple_tx_only_mVpp"]=float((A["v(vs)"][burst].max()-A["v(vs)"][burst].min())*1e3)
    r["v33_ripple_tx_only_mVpp"]=float((A["v(v3v3)"][burst].max()-A["v(v3v3)"][burst].min())*1e3)
    r["vs_min_wifi_V"]=float(B["v(vs)"][wb].min())
    r["vs_dip_wifi_mV"]=float((B["v(vs)"][(tb>0.2)&(tb<0.45)].mean()-B["v(vs)"][wb].min())*1e3)
    r["v33_dip_wifi_mV"]=float((3.3-B["v(v3v3)"][wb].min())*1e3)
res["_assumptions"]={"track_inductance_nH_per_mm":0.8,"track_resistance_ohm_per_mm":R_PER_MM,"pour_GND_inductance_factor":0.3,"path_lengths_mm":L,
  "topology_revB_revC":"V3V3 feed - R13 - C5 - U2 - C4 (filter parts unchanged in Rev C)"}
json.dump(res,open("tsop_filter_revC_results.json","w"),indent=1)
print(json.dumps({k:{kk:(round(vv,3) if isinstance(vv,float) else vv) for kk,vv in v.items()} for k,v in res.items() if not k.startswith("_")},indent=1))
# ---- plot
fig,ax=plt.subplots(1,2,figsize=(15,5.6))
cols={"earlier":"k","revB":"tab:blue","revC":"tab:green","revC_3x":"tab:red"}
for c,(lab,*_) in cases.items():
    fr,db=acs[c]; ax[0].semilogx(fr,db,color=cols[c],lw=2 if c=="revC" else 1.2,ls="--" if c in("earlier","revC_3x") else "-",label=f"{lab}: {res[c]['atten_38kHz_dB']:.1f} dB @ 38 kHz")
ax[0].axvline(38e3,color="tab:red",ls=":"); ax[0].set_ylim(-90,5); ax[0].set_xlim(10,1e8)
ax[0].set_xlabel("frequency (Hz)"); ax[0].set_ylabel("noise reaching the receiver VS pin (dB)"); ax[0].set_title("Filter response: earlier model vs layouts"); ax[0].grid(alpha=.3,which="both"); ax[0].legend(fontsize=8.5,loc="lower left")
for c in ("earlier","revB","revC"):
    B=trs[c+"_B"]; tb=B["time"]*1e3
    ax[1].plot(tb,B["v(vs)"],color=cols[c],lw=1.1,label=f"{cases[c][0]}: VS dip {res[c]['vs_dip_wifi_mV']:.1f} mV")
B=trs["revC_B"]; ax[1].plot(B["time"]*1e3,B["v(v3v3)"],color="0.6",lw=0.8,label="3.3 V rail (Rev C run)")
ax[1].set_xlabel("time (ms)"); ax[1].set_ylabel("voltage (V)"); ax[1].set_title("IR burst + Wi-Fi current spikes"); ax[1].grid(alpha=.3); ax[1].legend(fontsize=8.5,loc="lower left")
fig.suptitle("IR360 receiver supply filter: SPICE check after the Rev C module move",fontsize=14,weight="bold"); fig.tight_layout()
fig.savefig("tsop_filter_revC_comparison.png",dpi=120)
