
"""Rev D SPICE (ngspice):
 A) WS2812B PWM current on the 5 V rail (V5): effect on V5, the ESP32 3V3, the TSOP38438 supply (VS) and the IR LED current.
 B) LED data edge: SN74AHCT1G125 (5 V) -> 330 ohm -> trace -> WS2812B DIN, versus direct 3.3 V GPIO and the diode-dropped-VDD trick."""
import json, subprocess, numpy as np, re, os
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
os.chdir(os.path.dirname(os.path.abspath(__file__)))
base=open('v5_revC.cir').read()
def run(name, net, vecs):
    net=re.sub(r'wrdata \S+\.dat[^\n]*','wrdata %s.dat %s'%(name,' '.join(vecs)),net)
    open(name+'.cir','w').write(net)
    o=subprocess.run(['ngspice','-b',name+'.cir'],capture_output=True,text=True); open(name+'.log','w').write(o.stdout+o.stderr)
    hdr=open(name+'.dat').readline().split(); a=np.loadtxt(name+'.dat',skiprows=1); return {h:a[:,k] for k,h in enumerate(hdr)}
# ---------- A: status LED PWM load on V5 ----------
F_PWM=2000.0  # WS2812B internal PWM ~ 1-2 kHz; 2 kHz worst case for ripple frequency
cases={'revC_no_status_led':None,'revD_led_full_white_60mA':60e-3,'revD_led_firmware_cap_15mA':15e-3}
A={}; plotA={}
for k,I in cases.items():
    n=base
    if I is not None:
        T=1/F_PWM
        n=n.replace('* TSOP38438 supply filter',
          '* Rev D WS2812B (D9) on V5 with C6 100n local; PWM current, 50%% duty (worst ripple), + 1 mA quiescent\n'
          'Rled V5 ledv 0.03\nLled ledv ledv2 15n\nC6 ledv2 0 100n IC=5.1\n'
          'Ileds ledv2 0 PULSE(1m %g 0.1m 200n 200n %g %g)\n* TSOP38438 supply filter'%(I+1e-3,T/2,T))
    D=run('revD_led_'+k, n, ['time','v(V5)','v(mod5)','v(v3v3)','v(vs)','@r1[i]'])
    t=D['time']*1e3; quiet=((t>0.15)&(t<0.5))|((t>2.6)&(t<3.0)); burst=(t>0.6)&(t<2.45)
    on=burst&(D['@r1[i]']>5e-3)
    A[k]={'V5_min_V':round(float(D['v(V5)'][t>0.15].min()),4),
          'V5_ripple_quiet_mVpp':round(float(np.ptp(D['v(V5)'][quiet])*1e3),2),
          'V5_ripple_during_IR_burst_mVpp':round(float(np.ptp(D['v(V5)'][burst])*1e3),2),
          'V3V3_ripple_mVpp':round(float(np.ptp(D['v(v3v3)'][t>0.15])*1e3),3),
          'TSOP_VS_ripple_quiet_mVpp':round(float(np.ptp(D['v(vs)'][quiet])*1e3),3),
          'TSOP_VS_ripple_total_mVpp':round(float(np.ptp(D['v(vs)'][t>0.15])*1e3),3),
          'IR_LED_on_current_mean_mA':round(float(D['@r1[i]'][on].mean()*1e3),2),
          'IR_LED_on_current_min_mA':round(float(D['@r1[i]'][on].min()*1e3),2)}
    plotA[k]=D
b=A['revC_no_status_led']; f=A['revD_led_full_white_60mA']
A['_deltas_full_white_vs_revC']={'IR_LED_current_change_pct':round((f['IR_LED_on_current_mean_mA']/b['IR_LED_on_current_mean_mA']-1)*100,3),
   'TSOP_VS_extra_ripple_mVpp':round(f['TSOP_VS_ripple_total_mVpp']-b['TSOP_VS_ripple_total_mVpp'],3),
   'V5_min_change_mV':round((f['V5_min_V']-b['V5_min_V'])*1e3,2)}
A['_assumptions']={'pwm_freq_Hz':F_PWM,'duty':0.5,'cable':'0.25 ohm + 1 uH','board_feed':'routed Rev C track model','status_led_track':'30 mOhm + 15 nH','IR_burst':'38 kHz carrier, 0.5-2.5 ms envelope, 8 x TSAL6400 with 56 ohm'}
fig,ax=plt.subplots(3,1,figsize=(11,9),sharex=True)
col={'revC_no_status_led':'#888','revD_led_full_white_60mA':'#d62728','revD_led_firmware_cap_15mA':'#1f77b4'}
lab={'revC_no_status_led':'Rev C (no status LED)','revD_led_full_white_60mA':'Rev D, LED full white 60 mA PWM','revD_led_firmware_cap_15mA':'Rev D, firmware cap 15 mA'}
for k,D in plotA.items():
    t=D['time']*1e3
    ax[0].plot(t,D['v(V5)'],col[k],lw=.8,label=lab[k]); ax[1].plot(t,(D['v(vs)']-D['v(vs)'][t>0.15].mean())*1e3,col[k],lw=.8); ax[2].plot(t,D['@r1[i]']*1e3,col[k],lw=.6)
ax[0].set_ylabel('V5 at LED bank [V]'); ax[0].legend(fontsize=8,loc='lower right'); ax[0].set_title('Rev D SPICE: WS2812B PWM current on the 5 V rail (IR burst 0.5-2.5 ms)')
ax[1].set_ylabel('TSOP VS ripple [mV, mean removed]'); ax[2].set_ylabel('IR LED D1 current [mA]'); ax[2].set_xlabel('time [ms]')
for a in ax: a.grid(alpha=.3); a.set_xlim(0.1,3.0)
plt.tight_layout(); plt.savefig('revD_status_led_on_5V.png',dpi=130); plt.close()
# ---------- B: data edge ----------
bits='10110010'  # one byte, 800 kHz
T=1.25e-6; pts=[(0,0)]
for i,bv in enumerate(bits):
    t0=i*T+0.2e-6; th=0.8e-6 if bv=='1' else 0.4e-6
    pts+= [(t0,0),(t0+3e-9,1),(t0+th,1),(t0+th+3e-9,0)]
pwl=' '.join('%g %g'%p for p in pts)
def edge(name,vsrc,rsrc,rser,vih,label):
    n=f"""* {label}
Vb b 0 PWL({pwl})
Bdrv d 0 V={vsrc}*V(b)
Rsrc d o {rsrc}
Rser o s {rser}
Ltr s s2 4n
Ctr s2 0 1p
Rpin s2 din 0.5
Cdin din 0 6p
.control
set wr_singlescale
set wr_vecnames
tran 0.2n 10.6u
linearize
wrdata {name}.dat time v(o) v(din)
.endc
.end
"""
    open(name+'.cir','w').write(n); o=subprocess.run(['ngspice','-b',name+'.cir'],capture_output=True,text=True); open(name+'.log','w').write(o.stdout+o.stderr)
    hdr=open(name+'.dat').readline().split(); a=np.loadtxt(name+'.dat',skiprows=1); D={h:a[:,k] for k,h in enumerate(hdr)}
    t=D['time']; v=D['v(din)']; vmax=v.max()
    i1=np.argmax(t>0.2e-6); seg=slice(i1,np.argmax(t>1.0e-6))
    tt=t[seg]; vv=v[seg]
    def cross(x): j=np.argmax(vv>=x); return tt[j] if vv[j]>=x else None
    r10,r90=cross(0.1*vmax),cross(0.9*vmax); tv=cross(vih)
    return D,{'label':label,'V_high_at_DIN_V':round(float(vmax),3),'VIH_V':round(vih,3),'margin_V':round(float(vmax-vih),3),
              'rise_10_90_ns':round((r90-r10)*1e9,2) if r90 else None,'delay_to_VIH_ns':round((tv-0.2e-6)*1e9,2) if tv else None,'passes':bool(vmax>vih+0.3)}
B={}; plotB={}
for name,vs,rs,rser,vih,label in [
  ('edge_ahct_330','5.0',12,330,0.7*5.0,'SN74AHCT1G125 at 5 V -> 330R -> DIN, LED VDD 5.0 V (Rev D)'),
  ('edge_direct_3v3','3.3',40,330,0.7*5.0,'ESP32-C3 GPIO 3.3 V direct -> 330R -> DIN, LED VDD 5.0 V'),
  ('edge_direct_3v3_vbuslow','3.3',40,330,0.7*4.75,'GPIO 3.3 V direct, VBUS low 4.75 V'),
  ('edge_diode_vdd','3.3',40,330,0.7*(5.0-0.7),'GPIO 3.3 V, LED VDD via diode 4.3 V (VIH 3.01 V)'),
  ('edge_diode_vdd_vbushigh','3.3',40,330,0.7*(5.25-0.6),'GPIO 3.3 V, diode trick at VBUS 5.25 V (VIH 3.26 V)'),
  ('edge_diode_vdd_gpio_min','2.64',40,330,0.7*(5.0-0.7),'GPIO at spec minimum VOH 0.8*VDD = 2.64 V, diode trick')]:
    D,r=edge(name,vs,rs,rser,vih,label); B[name]=r; plotB[name]=(D,vih)
fig,ax=plt.subplots(2,1,figsize=(11,7.5))
for nm,c in [('edge_ahct_330','#2ca02c'),('edge_direct_3v3','#d62728'),('edge_diode_vdd','#ff7f0e')]:
    D,vih=plotB[nm]; ax[0].plot(D['time']*1e6,D['v(din)'],c,lw=1.1,label=B[nm]['label']); ax[0].axhline(vih,color=c,ls='--',lw=.7)
ax[0].set_xlim(0,10.2); ax[0].set_xlabel('time [us]'); ax[0].set_ylabel('V at WS2812B DIN'); ax[0].set_title('Rev D SPICE: data byte 0xB2 at 800 kHz (dashed = VIH 0.7*VDD of each option)'); ax[0].legend(fontsize=7.5,loc='upper right'); ax[0].grid(alpha=.3); ax[0].set_ylim(-.3,6.2)
for nm,c in [('edge_ahct_330','#2ca02c'),('edge_direct_3v3','#d62728'),('edge_diode_vdd','#ff7f0e')]:
    D,vih=plotB[nm]; ax[1].plot((D['time']-0.2e-6)*1e9,D['v(din)'],c,lw=1.3); ax[1].plot((D['time']-0.2e-6)*1e9,D['v(o)'],c,lw=.7,ls=':')
ax[1].set_xlim(-5,40); ax[1].set_ylabel('V'); ax[1].set_xlabel('ns after the driver edge (dotted = driver side of 330R)'); ax[1].set_title('First rising edge zoom'); ax[1].grid(alpha=.3)
plt.tight_layout(); plt.savefig('revD_led_data_edge.png',dpi=130); plt.close()
json.dump({'A_status_led_on_5V':A,'B_data_edge':B},open('revD_status_led_spice_results.json','w'),indent=1)
print(json.dumps({'A':A,'B':B},indent=1))
