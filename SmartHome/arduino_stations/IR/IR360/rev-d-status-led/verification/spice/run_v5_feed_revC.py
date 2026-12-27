
"""Rev C: 5 V feed check. The USB 5 V now enters at the moved module (U1.16) and travels farther to the bulk cap C1 and the
LED resistors. Model: cable -> module pin node 'mod5' (LDO input, C2, C3 there) -> board track (R, L from routed length) -> V5 (C1, LED bank)."""
import json, subprocess, numpy as np, re, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
L=json.load(open('../filter_path_lengths_revC.json'))
base=open('revC_A.cir').read()
R_MM=1.0e-3; L_MM=0.7   # 0.5 mm wide 1 oz track: ~1 mOhm/mm, ~0.7 nH/mm
res={}
for rev in ('revB','revC'):
    d=L[rev]; lc1=d['V5 U1.16->C1.1']; lr=np.mean([d[f'V5 U1.16->R{i}.1'] for i in range(1,9)])
    n=base.replace('Lcable nL V5 1u','Lcable nL mod5 1u\nRtrk mod5 trk %.6g\nLtrk trk V5 %.6gn'%(lr*R_MM,lr*L_MM))
    n=n.replace('C2 V5 c2n','C2 mod5 c2n').replace('C3 V5 0','C3 mod5 0')
    n=n.replace('Bldo lin 0 V=min(3.3+0.003*(V(V5)-5.0), V(V5)-0.25)','Bldo lin 0 V=min(3.3+0.003*(V(mod5)-5.0), V(mod5)-0.25)').replace('Bin V5 0 I=','Bin mod5 0 I=')
    n=re.sub(r'wrdata (\S+)\.dat[^\n]*', 'wrdata v5_%s.dat time v(V5) v(mod5) v(v3v3)'%rev, n)
    open(f'v5_{rev}.cir','w').write(n)
    o=subprocess.run(['ngspice','-b',f'v5_{rev}.cir'],capture_output=True,text=True); open(f'v5_{rev}.log','w').write(o.stdout+o.stderr)
    hdr=open(f'v5_{rev}.dat').readline().split(); a=np.loadtxt(f'v5_{rev}.dat',skiprows=1); D={h:a[:,k] for k,h in enumerate(hdr)}
    t=D['time']*1e3; burst=(t>1.0)&(t<2.4)
    res[rev]={'avg_track_len_to_LED_resistors_mm':round(lr,1),'track_len_to_C1_mm':lc1,
              'V5_leds_min_V':round(float(D['v(V5)'][t>0.2].min()),4),'V5_leds_ripple_mVpp':round(float((D['v(V5)'][burst].max()-D['v(V5)'][burst].min())*1e3),2),
              'V5_module_pin_min_V':round(float(D['v(mod5)'][t>0.2].min()),4),'V3V3_ripple_mVpp':round(float((D['v(v3v3)'][burst].max()-D['v(v3v3)'][burst].min())*1e3),3)}
res['_assumptions']={'track_ohm_per_mm':R_MM,'track_nH_per_mm':L_MM,'cable':'0.25 ohm + 1 uH (as earlier model)','load':'8 LED channels, 56 ohm, IR burst envelope from the earlier model'}
json.dump(res,open('v5_feed_revC_results.json','w'),indent=1); print(json.dumps(res,indent=1))
