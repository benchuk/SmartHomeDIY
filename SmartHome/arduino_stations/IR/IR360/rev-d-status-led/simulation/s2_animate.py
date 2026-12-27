
"""Rev D simulation, step 2: drive the Blender off/lit renders with the LED colours produced by the real firmware state
machine (firmware/host-sim -> led_timeline.csv). Linear-light composite: frame = off + c*(lit-off) + bloom.
Outputs per-state MP4+GIF, a combined labelled demo MP4+GIF, and brightness timeline charts."""
import numpy as np, csv, json, subprocess, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
W='/workspace/ir360-review/rev-d-status-led'; BL=W+'/simulation/blender'; OUT=W+'/simulation/videos'; os.makedirs(OUT,exist_ok=True)
CAP=64.0; FPS=50
rows=list(csv.DictReader(open(W+'/firmware/host-sim/led_timeline.csv')))
seqs={}
for r in rows: seqs.setdefault(r['sequence'],[]).append((float(r['t']),int(r['r']),int(r['g']),int(r['b']),r['state']))
def lin(a): a=a/255.0; return np.where(a<=0.04045,a/12.92,((a+0.055)/1.055)**2.4)
def srgb(l): l=np.clip(l,0,1); return np.where(l<=0.0031308,l*12.92,1.055*l**(1/2.4)-0.055)
def load(view,size):
    off=np.asarray(Image.open(f'{BL}/{view}_off.png').convert('RGB').resize(size,Image.LANCZOS)).astype(np.float32)
    lit=np.asarray(Image.open(f'{BL}/{view}_lit.png').convert('RGB').resize(size,Image.LANCZOS)).astype(np.float32)
    lo,ll=lin(off),lin(lit); D=np.clip(ll-lo,0,None).mean(axis=2,keepdims=True)   # white emission => grey difference
    Dimg=Image.fromarray((np.clip(D[...,0]*4,0,1)*255).astype(np.uint8))
    bloom=np.asarray(Dimg.filter(ImageFilter.GaussianBlur(size[0]/45)),dtype=np.float32)[...,None]/255/4
    wide=np.asarray(Dimg.filter(ImageFilter.GaussianBlur(size[0]/14)),dtype=np.float32)[...,None]/255/4
    return lo,D,bloom,wide
def comp(V,rgb,gain=1.0):
    lo,D,bloom,wide=V; c=np.array(rgb,dtype=np.float32)/CAP*gain   # firmware cap = full exposure
    c=np.power(np.clip(c,0,None),1.0)   # values are already gamma-shaped by the firmware
    img=lo+D*c*2.2+bloom*c*3.0+wide*c*1.2
    return (srgb(img)*255).astype(np.uint8)
try: F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30); F2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',19); F3=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
except Exception: F=F2=F3=ImageFont.load_default()
DESC={'BOOT':'Hue sweep + white flash (1.5 s)','STANDBY':'Breathing, 4 s raised-cosine with gamma 2.2','IR RECEIVE':'Cyan blip + echo ripple on every decoded IR frame',
      'IR TRANSMIT':'Orange/red burst chase while the IR LEDs fire','LEARN MODE':'Purple heartbeat while waiting for a remote','ERROR':'Three red blinks, pause, repeat'}
SIZE=(1280,960); HERO=load('hero',SIZE); CLOSE=load('closeup',(400,300))
def frame(i,seq,data,label=True):
    t,r,g,b,st=data[i]
    im=Image.fromarray(comp(HERO,(r,g,b))); d=ImageDraw.Draw(im)
    ci=Image.fromarray(comp(CLOSE,(r,g,b))); im.paste(ci,(SIZE[0]-420,20)); d.rectangle([SIZE[0]-421,19,SIZE[0]-19,321],outline=(200,200,210),width=2)
    d.text((SIZE[0]-410,290),'light-pipe close-up',font=F3,fill=(220,220,230))
    if label:
        d.rectangle([0,SIZE[1]-150,SIZE[0],SIZE[1]],fill=(12,13,17))
        d.text((30,SIZE[1]-138),st,font=F,fill=(240,240,245)); d.text((30,SIZE[1]-96),DESC.get(st,''),font=F2,fill=(190,190,200))
        d.text((30,SIZE[1]-64),f'IR360 Rev D status LED  |  WS2812B on GPIO10  |  t = {t:5.2f} s  |  RGB = ({r},{g},{b}) of cap {int(CAP)}',font=F3,fill=(150,150,160))
        # live strip chart of the last 3 s
        x0,y0,w,h=SIZE[0]-470,SIZE[1]-140,440,120; d.rectangle([x0,y0,x0+w,y0+h],outline=(70,70,80))
        j0=max(0,i-150)
        for ch,col in ((1,(255,80,80)),(2,(80,255,120)),(3,(90,150,255))):
            pts=[(x0+w-(i-j)*w/150, y0+h-2-data[j][ch]/CAP*(h-6)) for j in range(j0,i+1)]
            if len(pts)>1: d.line(pts,fill=col,width=2)
        d.text((x0+6,y0+4),'R G B drive, last 3 s',font=F3,fill=(150,150,160))
        d.rectangle([SIZE[0]-520,SIZE[1]-140,SIZE[0]-485,SIZE[1]-105],fill=tuple(int(min(255,v/CAP*255)) for v in (r,g,b)),outline=(120,120,130))
    return im
def encode(name,frames_fn,n):
    mp4=f'{OUT}/{name}.mp4'
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{SIZE[0]}x{SIZE[1]}','-r',str(FPS),'-i','-',
        '-c:v','libx264','-pix_fmt','yuv420p','-crf','19','-preset','medium','-movflags','+faststart',mp4],stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(frames_fn(i).tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',mp4,'-vf','fps=20,scale=560:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=bayer:bayer_scale=4',f'{OUT}/{name}.gif'],check=True)
only=sys.argv[1:] or ['boot','standby','ir_receive','ir_transmit','learn','error','demo']
for k,s in enumerate(['boot','standby','ir_receive','ir_transmit','learn','error','demo']):
    if s not in only: continue
    data=seqs[s]; encode(f'{k+1:02d}_{s}' if s!='demo' else '00_demo_all_states',lambda i:frame(i,s,data),len(data)); print('video',s,len(data))
# stills per state at the most representative frame (max brightness)
for s in ['standby','ir_receive','ir_transmit','learn','error']:
    data=seqs[s]; i=max(range(len(data)),key=lambda j:sum(data[j][1:4])); frame(i,s,data).save(f'{OUT}/still_{s}.png')
# timeline charts
fig,axs=plt.subplots(3,2,figsize=(13,10)); NAMES={'boot':'Boot','standby':'Standby breathing','ir_receive':'IR receive (frames at 0.8 s and 2.3 s)','ir_transmit':'IR transmit (0.6-2.1 s)','learn':'Learn mode','error':'Error'}
for ax,s in zip(axs.flat,['boot','standby','ir_receive','ir_transmit','learn','error']):
    d=np.array([x[:4] for x in seqs[s]]); ax.plot(d[:,0],d[:,1],'#e33',lw=1.4,label='R'); ax.plot(d[:,0],d[:,2],'#2a2',lw=1.4,label='G'); ax.plot(d[:,0],d[:,3],'#36f',lw=1.4,label='B')
    lum=(0.2126*d[:,1]+0.7152*d[:,2]+0.0722*d[:,3]); ax.fill_between(d[:,0],0,lum,color='k',alpha=.08,label='relative luminance')
    ax.set_title(NAMES[s]); ax.set_ylim(0,CAP+4); ax.set_xlabel('time [s]'); ax.set_ylabel('PWM value (cap 64)'); ax.grid(alpha=.3)
axs[0,0].legend(fontsize=8)
fig.suptitle('IR360 Rev D status LED - brightness over time per animation (from the real firmware state machine)',fontsize=12); plt.tight_layout(); plt.savefig(OUT+'/timeline_per_state.png',dpi=120); plt.close()
d=np.array([x[:4] for x in seqs['demo']]); st=[x[4] for x in seqs['demo']]
fig,ax=plt.subplots(figsize=(14,4.2)); ax.plot(d[:,0],d[:,1],'#e33',lw=1.2); ax.plot(d[:,0],d[:,2],'#2a2',lw=1.2); ax.plot(d[:,0],d[:,3],'#36f',lw=1.2)
prev=None
for t,s in zip(d[:,0],st):
    if s!=prev: ax.axvline(t,color='#999',lw=.6,ls='--'); ax.text(t+0.05,CAP+1,s,fontsize=8,rotation=0); prev=s
ax.set_ylim(0,CAP+8); ax.set_xlabel('time [s]'); ax.set_ylabel('PWM value'); ax.set_title('Combined demo sequence (same as 00_demo_all_states.mp4)'); ax.grid(alpha=.3)
plt.tight_layout(); plt.savefig(OUT+'/timeline_demo.png',dpi=120); plt.close()
print('done')
