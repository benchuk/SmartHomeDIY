
"""Clip renderer in the style of 02_standby_breathing: hero view + close-up inset + English label + timeline.
usage: s4_clip.py <sequence in led_timeline_clips.csv or led_timeline.csv> <outname> <title> <subtitle>"""
import sys, csv, subprocess, numpy as np, os
sys.path.insert(0,'/workspace/ir360-review/rev-d-status-led/simulation')
import glow
from PIL import Image, ImageDraw, ImageFont
W=glow.W; OUT=W+'/simulation/videos'
seqname,outname,title,subtitle=sys.argv[1:5]
gif=len(sys.argv)>5 and sys.argv[5]=='gif'
src=W+'/firmware/host-sim/led_timeline_clips.csv'
rows=[r for r in csv.DictReader(open(src)) if r['sequence']==seqname]
if not rows: rows=[r for r in csv.DictReader(open(W+'/firmware/host-sim/led_timeline.csv')) if r['sequence']==seqname]
seq=[(float(r['t']),int(r['r']),int(r['g']),int(r['b']),r['state']) for r in rows]
FPS=50; SIZE=(1280,960)
H=glow.load('hero',SIZE); C=glow.load('closeup',(400,300))
FB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',32); FS=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',19); FT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
DESC={'BOOT':'Hue sweep + white flash (1.5 s)','STANDBY':'Blue breathing, 4 s raised cosine with gamma 2.2','IR RECEIVE':'Cyan blip + echo ripple on every decoded IR frame',
      'IR TRANSMIT':'Orange/red burst chase while the IR LEDs fire','LEARN MODE':'Purple heartbeat while waiting for a remote','ERROR':'Three red blinks, pause, repeat'}
R_=np.array([s[1] for s in seq]); G_=np.array([s[2] for s in seq]); B_=np.array([s[3] for s in seq])
def frame(i):
    t,r,g,b,st=seq[i]
    im=Image.fromarray(glow.comp(H,(r,g,b)))
    ci=Image.fromarray(glow.comp(C,(r,g,b))); im.paste(ci,(SIZE[0]-420,20))
    d=ImageDraw.Draw(im); d.rectangle([SIZE[0]-421,19,SIZE[0]-19,321],outline=(200,200,210),width=2)
    d.text((SIZE[0]-410,292),'light-pipe close-up',font=FT,fill=(225,225,235))
    d.rectangle([0,SIZE[1]-130,SIZE[0],SIZE[1]],fill=(12,13,17))
    d.text((30,SIZE[1]-120),title if title!='STATE' else st,font=FB,fill=(240,240,245))
    d.text((30,SIZE[1]-78),subtitle if subtitle!='STATE' else DESC.get(st,''),font=FS,fill=(190,190,200))
    d.text((30,SIZE[1]-46),f'IR360 Rev D status LED, simulated from the firmware state machine  |  t = {t:5.2f} s  |  RGB = ({r},{g},{b})',font=FT,fill=(150,150,160))
    x0,y0,w,h=SIZE[0]-470,SIZE[1]-120,440,100; d.rectangle([x0,y0,x0+w,y0+h],outline=(70,70,80))
    n=len(seq)
    # shade transmit/other state spans
    for j in range(n-1):
        if seq[j][4]!='STANDBY' and seq[j][4]!='BOOT':
            xa=x0+j*w/(n-1); xb=x0+(j+1)*w/(n-1); d.rectangle([xa,y0+1,xb,y0+h-1],fill=(40,32,24) if seq[j][4]=='IR TRANSMIT' else (28,36,40))
    for arr,col in ((R_,(255,80,80)),(G_,(80,255,120)),(B_,(90,150,255))):
        d.line([(x0+j*w/(n-1), y0+h-3-arr[j]/64*(h-8)) for j in range(n)],fill=col,width=2)
    cx=x0+i*w/(n-1); d.line([(cx,y0),(cx,y0+h)],fill=(230,230,230),width=1)
    d.rectangle([SIZE[0]-520,SIZE[1]-120,SIZE[0]-485,SIZE[1]-85],fill=tuple(int(min(255,v/64*255)) for v in (r,g,b)),outline=(120,120,130))
    d.text((x0+6,y0+3),'R G B drive, whole clip',font=FT,fill=(170,170,180))
    return im
mp4=f'{OUT}/{outname}.mp4'
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x960','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-preset','slow','-movflags','+faststart',mp4],stdin=subprocess.PIPE)
for i in range(len(seq)): p.stdin.write(frame(i).tobytes())
p.stdin.close(); p.wait()
if gif:
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',mp4,'-vf','fps=20,scale=560:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=bayer:bayer_scale=4',f'{OUT}/{outname}.gif'],check=True)
print(outname,len(seq),'frames', os.path.getsize(mp4))
