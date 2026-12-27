
"""Rev D process images D09-D16 (new lid, toned-down glow) + refreshed state stills."""
import sys, os, csv, json, numpy as np
sys.path.insert(0,'/workspace/ir360-review/rev-d-status-led/simulation')
import glow
from PIL import Image, ImageDraw, ImageFont
W=glow.W; PR=W+'/process'; BL=glow.BL; V=W+'/simulation/videos'
FB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34); FS=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22); FM=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26)
def cap(im,title,sub=None):
    im=im.convert('RGB'); w,h=im.size; band=90 if sub else 60
    c=Image.new('RGB',(w,h+band),(18,19,24)); c.paste(im,(0,band)); d=ImageDraw.Draw(c)
    d.text((20,10),title,font=FB,fill=(240,240,245))
    if sub: d.text((20,52),sub,font=FS,fill=(180,180,190))
    return c
def save(n,im): im.save(f'{PR}/{n}.png',optimize=True); print(n,im.size)
def off(v): return Image.open(f'{BL}/{v}_off.png').convert('RGB')
def gl(v,rgb,size=(1280,960)): return Image.fromarray(glow.comp(glow.load(v,size),rgb))
BLUE=(3,14,39); CYAN=(0,50,50); ORANGE=(64,22,0); PURPLE=(38,0,64); RED=(64,0,0)
# D09 lid window: top view off + lit standby
a=off('top'); b=gl('top',BLUE); both=Image.new('RGB',(a.width*2+20,a.height),(18,19,24)); both.paste(a,(0,0)); both.paste(b,(a.width+20,0))
d=ImageDraw.Draw(both); d.text((30,20),'LED off',font=FB,fill=(255,255,255)); d.text((a.width+50,20),'Standby blue',font=FB,fill=(255,255,255))
save('D09_lid_window_top',cap(both,'9. Lid light-pipe window, top view','Through hole 5.4 mm + counterbore 8.4 x 0.8 mm at board (0, 22); translucent PETG light pipe, cap 0.45 mm proud; vents shortened to 9 mm'))
# D10 exploded
a=off('exploded'); b=gl('exploded',PURPLE); both=Image.new('RGB',(a.width*2+20,a.height),(18,19,24)); both.paste(a,(0,0)); both.paste(b,(a.width+20,0))
save('D10_enclosure_exploded',cap(both,'10. Exploded enclosure','Light pipe lifted above the lid; WS2812B D9 on the board below the window (right: learn-mode purple)'))
# D11 cutaway
a=gl('cutaway',CYAN); save('D11_cutaway_light_pipe',cap(a,'11. Cutaway through the light-pipe axis','Light pipe from 0.4 mm above D9 up to the lid window; line of sight LED -> window: 4000/4000 rays clear'))
# D12 assembled glow grid, 6 states
rows=list(csv.DictReader(open(W+'/firmware/host-sim/led_timeline_clips.csv')))
def peak(seq,state):
    rs=[r for r in rows if r['sequence']==seq and r['state']==state]
    r=max(rs,key=lambda r:int(r['r'])+int(r['g'])+int(r['b'])); return (int(r['r']),int(r['g']),int(r['b']))
states=[('BOOT',peak('boot_clip','BOOT')),('STANDBY',peak('tx_clip','STANDBY')),('IR RECEIVE',peak('rx_clip','IR RECEIVE')),
        ('IR TRANSMIT',peak('tx_clip','IR TRANSMIT')),('LEARN MODE',peak('learn_clip','LEARN MODE')),('ERROR',peak('error_clip','ERROR'))]
tw,th=640,480; grid=Image.new('RGB',(tw*3,th*2),(18,19,24))
for i,(name,rgb) in enumerate(states):
    im=gl('hero',rgb,(tw,th)); dd=ImageDraw.Draw(im); dd.rectangle([0,th-44,tw,th],fill=(12,13,17))
    dd.text((14,th-37),f'{name}   RGB ({rgb[0]},{rgb[1]},{rgb[2]})',font=FM,fill=(240,240,245))
    grid.paste(im,((i%3)*tw,(i//3)*th))
save('D12_glow_states_grid',cap(grid,'12. Status colours through the light pipe','Peak of each animation, firmware brightness cap 64/255, simulation from the firmware state machine'))
# D13/D14 spice
save('D13_spice_status_led_on_5V',cap(Image.open(W+'/verification/spice/revD_status_led_on_5V.png'),'13. SPICE: WS2812B PWM current on the 5 V rail','V5, TSOP supply ripple and IR LED current, with and without the status LED'))
save('D14_spice_data_edge',cap(Image.open(W+'/verification/spice/revD_led_data_edge.png'),'14. SPICE: LED data edge','AHCT buffer at 5 V + 330 ohm vs direct 3.3 V vs diode-dropped VDD'))
# D15/D16 timelines
save('D15_timeline_per_state',cap(Image.open(V+'/timeline_per_state.png'),'15. Brightness over time per animation'))
save('D16_timeline_demo',cap(Image.open(V+'/timeline_demo.png'),'16. Combined demo sequence timeline'))
# refreshed stills in the breathing-video style
for name,t in [('boot',0.8),('ir_receive',3.1),('ir_transmit',3.6),('learn',4.0),('error',2.6)]:
    src={'boot':'01_boot','ir_receive':'03_ir_receive','ir_transmit':'04_ir_transmit','learn':'05_learn_mode','error':'06_error'}[name]
    os.system(f'ffmpeg -v error -y -ss {t} -i {V}/{src}.mp4 -frames:v 1 {V}/still_{name}.png')
print('stills refreshed')
