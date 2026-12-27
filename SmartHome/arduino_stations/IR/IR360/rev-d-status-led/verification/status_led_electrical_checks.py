
"""Rev D: status-LED electrical checks (current budget, VBUS drop, CC, logic levels, timing, thermal, brightness limit)."""
import json, csv, numpy as np
W='/workspace/ir360-review/rev-d-status-led'
sp=json.load(open(W+'/verification/spice/revD_status_led_spice_results.json'))
rows=list(csv.DictReader(open(W+'/firmware/host-sim/led_timeline.csv')))
CAP=64; I_CH_FULL=20.0   # mA per colour channel at 255 (WS2812B datasheet: ~12-20 mA per channel; 20 used as worst case)
def cur(r): return (int(r['r'])+int(r['g'])+int(r['b']))/255*I_CH_FULL+1.0   # +1 mA quiescent (datasheet ~0.7-1 mA)
per={}
for seq in ['boot','standby','ir_receive','ir_transmit','learn','error','demo']:
    I=np.array([cur(r) for r in rows if r['sequence']==seq]); per[seq]={'avg_mA':round(float(I.mean()),2),'peak_mA':round(float(I.max()),2)}
ir_led=(5.0-1.5)/56*1000
A=sp['A_status_led_on_5V']
res={
 'current_budget_5V':{
   'IR_LEDs_8x_peak_mA':round(8*65.1,0),'IR_LED_each_mA_spice':A['revC_no_status_led']['IR_LED_on_current_mean_mA'],'IR_LED_each_mA_hand_calc':round(ir_led,1),
   'ESP32C3_wifi_tx_peak_mA':350,'ESP32C3_typ_mA':80,'TSOP38438_mA':0.35,'SN74AHCT1G125_mA':0.01,
   'status_LED_full_white_uncapped_mA':61,'status_LED_full_white_capped_mA':round(3*CAP/255*I_CH_FULL+1,1),
   'status_LED_per_animation_mA':per,
   'worst_case_total_uncapped_mA':round(8*65.1+350+61+0.4),'worst_case_total_capped_mA':round(8*65.1+350+3*CAP/255*I_CH_FULL+1+0.4),
   'status_LED_share_of_worst_case_capped_pct':round((3*CAP/255*I_CH_FULL+1)/(8*65.1+350+3*CAP/255*I_CH_FULL+1)*100,1),
   'note':'IR bursts are milliseconds long (38 kHz carrier, ~33 % duty within marks), so the average draw is far lower; the 220 uF C1 covers the burst peaks.'},
 'vbus':{'V5_min_revC_V':A['revC_no_status_led']['V5_min_V'],'V5_min_revD_full_white_V':A['revD_led_full_white_60mA']['V5_min_V'],
   'V5_min_revD_capped_V':A['revD_led_firmware_cap_15mA']['V5_min_V'],'extra_drop_full_white_mV':A['_deltas_full_white_vs_revC']['V5_min_change_mV'],
   'WS2812B_VDD_range_V':[3.5,5.3],'model':'5.1 V source, cable 0.25 ohm + 1 uH, routed board track, IR burst + Wi-Fi base load'},
 'usb_c_cc':{'note':'The ESP32-C3 SuperMini already has 5.1 kOhm pull-downs on CC1 and CC2, so any USB-C source (incl. C-to-C chargers) turns on VBUS. No extra CC resistors on the IR360 carrier. Without PD the sink may only assume USB default current (500 mA USB2 / 900 mA USB3) unless the source advertises 1.5 A or 3.0 A via its Rp; most phone chargers advertise 1.5-3 A. The SuperMini 5V pin is VBUS (before the BAT60J diode), so the status LED and IR LEDs see full VBUS.',
   'default_usb2_limit_mA':500,'worst_case_peak_capped_mA':round(8*65.1+350+16),'verdict':'Use a charger that advertises >= 1.5 A (any modern USB-C charger). A laptop USB-A port at 500 mA is marginal only during full IR bursts with Wi-Fi TX; the bulk capacitor rides through the ms-long peaks.'},
 'logic_levels':{
   'ESP32C3_VOH_typ_V':3.3,'ESP32C3_VOH_min_V':round(0.8*3.3,2),
   'WS2812B_VIH_at_5V_V':3.5,'direct_3V3_margin_V':round(3.3-3.5,2),'direct_3V3_verdict':'FAIL (below 0.7*VDD; works on many parts by luck, not by spec)',
   'diode_trick_VDD_V':4.3,'diode_trick_VIH_V':round(0.7*4.3,2),'diode_trick_margin_typ_V':round(3.3-0.7*4.3,2),'diode_trick_margin_worst_V':round(2.64-0.7*4.3,2),
   'AHCT_VIH_V':2.0,'AHCT_margin_typ_V':1.3,'AHCT_margin_worst_V':round(2.64-2.0,2),'AHCT_VOH_at_5V_V':'>=3.8 V at -8 mA (4.5 V supply); ~5.0 V into the LED input',
   'AHCT_output_margin_over_WS2812B_VIH_V':sp['B_data_edge']['edge_ahct_330']['margin_V'],
   'choice':'SN74AHCT1G125 at 5 V (U3), OE tied to GND, 330 ohm series (R14) at the output'},
 'timing':{'bit_period_us':1.25,'T0H_us':'0.40 +/- 0.15','T1H_us':'0.80 +/- 0.15','AHCT_tpd_max_ns':8.5,'rise_10_90_at_DIN_ns':sp['B_data_edge']['edge_ahct_330']['rise_10_90_ns'],
   'delay_to_VIH_ns':sp['B_data_edge']['edge_ahct_330']['delay_to_VIH_ns'],'worst_pulse_width_distortion_ns':round(8.5+sp['B_data_edge']['edge_ahct_330']['rise_10_90_ns'],1),
   'tolerance_used_pct':round((8.5+sp['B_data_edge']['edge_ahct_330']['rise_10_90_ns'])/150*100,1),'RMT_driver':'Adafruit_NeoPixel on ESP32-C3 uses the RMT peripheral (hardware timed, no Wi-Fi jitter)'},
 'thermal':{'assumption_Rth_ja_C_per_W':150,'P_full_white_mW':round(5.0*61,0),'dT_full_white_C':round(5.0*0.061*150,1),
   'P_capped_full_white_mW':round(5.0*(3*CAP/255*I_CH_FULL+1),0),'dT_capped_C':round(5.0*(3*CAP/255*I_CH_FULL+1)/1000*150,1),
   'P_standby_breathing_avg_mW':round(5.0*per['standby']['avg_mA'],1),'dT_standby_C':round(5.0*per['standby']['avg_mA']/1000*150,2),
   'note':'WS2812B datasheet allows up to ~+70..85 C ambient; capped worst case adds ~12 C, typical breathing adds about 2 C.'},
 'brightness_limit':{'STATUS_LED_MAX_BRIGHTNESS':CAP,'cap_pct':round(CAP/255*100,1),'why':'Current (15.1 mA vs 61 mA full white), heat and glare in a dark room; the light pipe makes 25 % look bright. Raise to 128 if the lid is in a bright room.'},
 'data_resistor':{'R14_ohm':330,'purpose':'Damps ringing/overshoot on the short trace, limits current into the LED input ESD diodes when the LED is unpowered or VBUS sags','power_mW':round(5**2/330*0.5*0.01,4)},
 'decoupling':{'C6':'100 nF at D9 VDD/VSS, < 3 mm from the pins','C7':'100 nF at U3 VCC'}
}
json.dump(res,open(W+'/verification/status_led_electrical_checks.json','w'),indent=1)
print(json.dumps({k:res[k] for k in ['current_budget_5V','vbus','thermal']},indent=0)[:3000])
