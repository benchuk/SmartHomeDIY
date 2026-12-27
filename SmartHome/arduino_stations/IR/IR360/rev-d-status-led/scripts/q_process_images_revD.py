
"""Rev D process images (numbered) + PCB videos (turntable, before/after wipe)."""
import os, glob, subprocess, json
from PIL import Image, ImageDraw, ImageFont
W='/workspace/ir360-review/rev-d-status-led'; RD=W+'/renders'; PR=W+'/process'; V=W+'/simulation/videos'; os.makedirs(PR,exist_ok=True)
FB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34); FS=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22)
def cap(im,title,sub=None):
    im=im.convert('RGB'); w,h=im.size; band=90 if sub else 60
    c=Image.new('RGB',(w,h+band),(18,19,24)); c.paste(im,(0,band)); d=ImageDraw.Draw(c)
    d.text((20,10),title,font=FB,fill=(240,240,245))
    if sub: d.text((20,52),sub,font=FS,fill=(180,180,190))
    return c
def save(n,im): im.save(f'{PR}/{n}.png',optimize=True); print(n,im.size)
sb=Image.open(RD+'/sch_before.png'); sa=Image.open(RD+'/sch_after.png')
print('sch sizes',sb.size,sa.size)
save('D01_schematic_before_revC',cap(sb,'1. Schematic before (Rev C)','No status indicator; GPIO10 unused'))
save('D02_schematic_after_revD',cap(sa,'2. Schematic after (Rev D)','New block: D9 WS2812B, U3 SN74AHCT1G125, R14 330R, C6/C7 100nF on GPIO10'))
w,h=sa.size; z=sa.crop((int(w*0.17),int(h*0.61),int(w*0.76),int(h*0.78))); z=z.resize((z.width*2400//z.width, z.height*2400//z.width),Image.LANCZOS)
save('D03_schematic_status_led_zoom',cap(z,'3. Status-LED block','GPIO10 -> AHCT buffer (5 V) -> 330R -> WS2812B DIN; DOUT not connected'))
tb=Image.open(RD+'/revC_top_before.png'); ta=Image.open(RD+'/revD_top.png'); print('pcb sizes',tb.size,ta.size)
save('D04_pcb_before_revC_top',cap(tb,'4. PCB before (Rev C)'))
save('D05_pcb_after_revD_top',cap(ta,'5. PCB after (Rev D)','D9 at the 12 o\'clock edge, away from the TSOP (3 o\'clock); U3/R14/C6/C7 next to it'))
w,h=ta.size; cx,cy=int(w*0.5),int(h*0.19); cr=ta.crop((cx-int(w*0.17),cy-int(h*0.09),cx+int(w*0.17),cy+int(h*0.14)))
cr=cr.resize((1400,int(1400*cr.height/cr.width)),Image.LANCZOS)
save('D06_pcb_status_led_closeup',cap(cr,'6. Status-LED corner','D9 WS2812B-5050, U3 SOT-23-5, R14/C6/C7 0805, pin-1 dot on silk'))
save('D07_pcb_angled_revD',cap(Image.open(RD+'/revD_angled.png'),'7. Rev D board, angled'))
both=Image.new('RGB',(tb.width+ta.width+20,max(tb.height,ta.height)),(18,19,24)); both.paste(tb.convert('RGB'),(0,0)); both.paste(ta.convert('RGB'),(tb.width+20,0))
d=ImageDraw.Draw(both); d.text((30,20),'Rev C',font=FB,fill=(255,255,255)); d.text((tb.width+50,20),'Rev D',font=FB,fill=(255,255,255))
save('D08_pcb_before_after',cap(both,'8. Before / after','Only the status-LED block changed; IR, receiver and USB-C edge untouched'))
# videos: PCB turntable + before/after wipe
fr=sorted(glob.glob(RD+'/turntable/f*.png')); print('tt frames',len(fr))
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','12','-i',RD+'/turntable/f%03d.png','-vf','scale=720:-2:flags=lanczos,format=yuv420p','-c:v','libx264','-crf','19','-movflags','+faststart',V+'/pcb_turntable_revD.mp4'],check=True)
subprocess.run(['ffmpeg','-y','-loglevel','error','-stream_loop','1','-i',V+'/pcb_turntable_revD.mp4','-vf','fps=12,scale=480:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse',V+'/pcb_turntable_revD.gif'],check=True)
A=tb.convert('RGB').resize((1200,1200*tb.height//tb.width)); B=ta.convert('RGB').resize(A.size)
import numpy as np
a=np.asarray(A); b=np.asarray(B); H,Wd=a.shape[:2]; N=150
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{Wd}x{H}','-r','30','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','19','-movflags','+faststart',V+'/pcb_before_after_wipe.mp4'],stdin=subprocess.PIPE)
for i in range(N):
    t=i/(N-1); s=0 if t<0.2 else (1 if t>0.8 else (0.5-0.5*np.cos(np.pi*(t-0.2)/0.6)))
    x=int(s*Wd); f=a.copy(); f[:,:x]=b[:,:x]
    im=Image.fromarray(f); d=ImageDraw.Draw(im)
    if x>2: d.line([(x,0),(x,H)],fill=(255,200,40),width=4)
    d.text((Wd-180,20),'Rev C',font=FB,fill=(255,255,255)); d.text((20,20),'Rev D' if x>140 else '',font=FB,fill=(255,255,255))
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); print('videos ok')
