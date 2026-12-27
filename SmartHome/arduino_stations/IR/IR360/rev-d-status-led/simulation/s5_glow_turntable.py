
"""Glow turntable: 72 Blender frames (new lid), LED colour cycling through the status colours, toned-down glow."""
import glow, json, subprocess, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
F=glow.BL+'/turntable'; OUT=glow.W+'/simulation/videos'
meta=json.load(open(F+'/meta_turntable.json'))
FB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26); FT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
PAL=[('Standby blue',(3,14,39)),('IR receive cyan',(0,50,50)),('IR transmit orange',(64,22,0)),('Learn purple',(38,0,64)),('Error red',(64,0,0))]
N=72; REPS=2
frames=[]
c70=[x*1280/960 for x in meta['tt_070']]
V70=glow.load('tt_070',(960,720),folder=F,center=c70)
glow.FALLBACK_CAP['tt_071']=(V70['cap'],meta['tt_071'][0]-meta['tt_070'][0],meta['tt_071'][1]-meta['tt_070'][1])
for i in range(N):
    v=f'tt_{i:03d}'; c=[x*1280/960 for x in meta[v]]
    V=glow.load(v,(960,720),folder=F,center=c)
    k=int(i/(N/len(PAL))); name,col=PAL[k]
    im=Image.fromarray(glow.comp(V,col)); d=ImageDraw.Draw(im)
    d.rectangle([0,672,960,720],fill=(12,13,17))
    d.text((16,680),'IR360 Rev D - status LED glowing through the lid light pipe',font=FB,fill=(240,240,245))
    d.text((700,690),name,font=FT,fill=(200,200,210))
    frames.append(im)
    if i%15==0: print(v,int(V['cap'].sum()))
mp4=OUT+'/glow_turntable_revD.mp4'
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','960x720','-r','12','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','19','-preset','slow','-movflags','+faststart',mp4],stdin=subprocess.PIPE)
for r in range(REPS):
    for f in frames: p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',mp4,'-vf','fps=12,scale=480:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse',OUT+'/glow_turntable_revD.gif'],check=True)
print(os.path.getsize(mp4))
