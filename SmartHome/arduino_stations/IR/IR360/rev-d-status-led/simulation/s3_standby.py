
"""Priority clip: standby breathing, 3 cycles (12 s), toned-down glow, English label."""
import sys, csv, subprocess, numpy as np
sys.path.insert(0,'/workspace/ir360-review/rev-d-status-led/simulation')
import glow
from PIL import Image, ImageDraw, ImageFont
W=glow.W; OUT=W+'/simulation/videos'
rows=[r for r in csv.DictReader(open(W+'/firmware/host-sim/led_timeline.csv')) if r['sequence']=='standby']
data=[(float(r['t']),int(r['r']),int(r['g']),int(r['b'])) for r in rows]
# 3 cycles: the 8 s sequence (2 cycles) + its second half shifted by 8 s (cycle 3), 50 fps
seq=data[:400]+[(t+8.0,r,g,b) for t,r,g,b in data[200:400]]
FPS=50; SIZE=(1280,960)
H=glow.load('hero',SIZE); C=glow.load('closeup',(400,300))
FB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',32); FS=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',19); FT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
lum=np.array([0.2126*r+0.7152*g+0.0722*b for _,r,g,b in seq])
def frame(i):
    t,r,g,b=seq[i]
    im=Image.fromarray(glow.comp(H,(r,g,b)))
    ci=Image.fromarray(glow.comp(C,(r,g,b))); im.paste(ci,(SIZE[0]-420,20))
    d=ImageDraw.Draw(im); d.rectangle([SIZE[0]-421,19,SIZE[0]-19,321],outline=(200,200,210),width=2)
    d.text((SIZE[0]-410,292),'light-pipe close-up',font=FT,fill=(225,225,235))
    d.rectangle([0,SIZE[1]-130,SIZE[0],SIZE[1]],fill=(12,13,17))
    d.text((30,SIZE[1]-120),'STANDBY - breathing',font=FB,fill=(240,240,245))
    d.text((30,SIZE[1]-78),'Blue 4 s breath: raised cosine with gamma 2.2, firmware brightness cap 64/255',font=FS,fill=(190,190,200))
    d.text((30,SIZE[1]-46),f'IR360 Rev D status LED, simulated from the firmware state machine  |  t = {t:5.2f} s  |  RGB = ({r},{g},{b})',font=FT,fill=(150,150,160))
    x0,y0,w,h=SIZE[0]-470,SIZE[1]-120,440,100; d.rectangle([x0,y0,x0+w,y0+h],outline=(70,70,80))
    pts=[(x0+j*w/(len(seq)-1), y0+h-3-lum[j]/max(lum.max(),1)*(h-8)) for j in range(len(seq))]
    d.line(pts,fill=(90,150,255),width=2)
    cx=x0+i*w/(len(seq)-1); d.line([(cx,y0),(cx,y0+h)],fill=(230,230,230),width=1)
    d.ellipse([cx-4,y0+h-3-lum[i]/max(lum.max(),1)*(h-8)-4,cx+4,y0+h-3-lum[i]/max(lum.max(),1)*(h-8)+4],fill=(255,255,255))
    d.text((x0+6,y0+3),'brightness, 3 breathing cycles',font=FT,fill=(150,150,160))
    return im
mp4=f'{OUT}/02_standby_breathing.mp4'
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x960','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-preset','slow','-movflags','+faststart',mp4],stdin=subprocess.PIPE)
for i in range(len(seq)): p.stdin.write(frame(i).tobytes())
p.stdin.close(); p.wait()
pk=int(np.argmax(lum[:200])); frame(pk).save(f'{OUT}/still_standby.png')
print(len(seq), 'frames', 'peak idx', pk, seq[pk])
