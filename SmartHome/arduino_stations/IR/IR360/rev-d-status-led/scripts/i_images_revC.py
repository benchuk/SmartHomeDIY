
"""Rev C process images: layout change plot, enclosure USB opening, plug-inserted assembly and the USB section."""
import sys, os, json, math
sys.path.insert(0,'/workspace/ir360-review/rev-c-usb-edge/scripts')
import numpy as np, trimesh
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon as MPoly, Circle
from matplotlib.colors import ListedColormap
from shapely.geometry import Polygon
import pcbmodel as P
from render3d import Scene, setup, box, cyl, lid_assembled
W='/workspace/ir360-review/rev-c-usb-edge'; OUT=W+'/process'; os.makedirs(OUT,exist_ok=True)
E=W+'/enclosure-revC'; EB='/workspace/ir360-review/rev-b-tsop-move/enclosure-revB'
PRM=json.load(open(E+'/parameters.json')); PCB=json.load(open(E+'/pcb-input.json'))
CHK=json.load(open(W+'/verification/usb_plug_check_revC.json'))
TOP=9.0; SH,SP,MT=8.5,2.5,1.0; MB=TOP+SH+SP
B0=P.Board(W+'/stages/00_revB_final.kicad_pcb'); B1=P.Board(W+'/stages/11_final.kicad_pcb')
MOVED=['U1','D6','D7','R6','R7','C3']
def k2e(x,y): return (x-100.0,100.0-y)
# ---------------- C03 layout change plot
def draw_board(ax,B,title,hl):
    ox,oy=B.outline.exterior.xy; ax.fill([x-100 for x in ox],[100-y for y in oy],color='#0b3d1e',alpha=.18); ax.plot([x-100 for x in ox],[100-y for y in oy],color='#c9a400',lw=1.6)
    for k in B.keepouts:
        x,y=k.exterior.xy; ax.fill([a-100 for a in x],[100-b for b in y],hatch='///',fc='none',ec='#d62728',lw=1)
    for s in B.segs:
        col='#c0392b' if s['layer']=='F.Cu' else '#2471a3'
        ax.plot([s['a'][0]-100,s['b'][0]-100],[100-s['a'][1],100-s['b'][1]],color=col,lw=s['w']*2.2,solid_capstyle='round',alpha=.8)
    for v in B.vias: ax.add_patch(Circle(k2e(*v['at']),v['size']/2,color='#555'))
    for p in B.pads:
        x,y=p['geom'].exterior.xy; c='#ff8c00' if p['ref'] in hl else '#b8860b'
        ax.fill([a-100 for a in x],[100-b for b in y],color=c,alpha=.95 if p['ref'] in hl else .6,lw=0)
    for ref in hl:
        if ref in B.fps:
            x,y=k2e(*B.fps[ref]['at'][:2]); ax.text(x,y+(0 if ref!='U1' else 13.3),ref,fontsize=11,weight='bold',color='#7a0000',ha='center',va='center',bbox=dict(fc='white',ec='none',alpha=.7,pad=1))
    ax.set_xlim(-36,36); ax.set_ylim(-40,32); ax.set_aspect('equal'); ax.grid(alpha=.2); ax.set_title(title,fontsize=14)
fig,ax=plt.subplots(1,2,figsize=(18,9.6))
draw_board(ax[0],B0,'Rev B (before): module in the centre, USB-C ~13 mm inside the PCB edge',MOVED)
draw_board(ax[1],B1,'Rev C (after): module on a new PCB tab at the −y edge',MOVED)
ax[1].annotate('USB-C receptacle face\ny = −36.65 mm (inner wall −37.0)',xy=(0,-36.6),xytext=(14,-38.5),fontsize=11,arrowprops=dict(arrowstyle='->',color='k'))
ax[1].annotate('antenna keep-out\n(moved under the module antenna)',xy=(0,-14),xytext=(-33,-4),fontsize=10,color='#d62728',arrowprops=dict(arrowstyle='->',color='#d62728'))
fig.text(0.5,0.015,'Orange = moved parts (U1 sockets, D6, D7, R6, R7, C3). Red = top copper, blue = bottom copper (bottom GND pour not drawn). KiCad DRC 0 · unconnected 0 · parity 0 · ERC 0.',ha='center',fontsize=12)
fig.suptitle('C03 · PCB LAYOUT: SuperMini moved to the −y edge (rotation 0°, same pins)',fontsize=18,weight='bold')
fig.subplots_adjust(left=.04,right=.98,top=.9,bottom=.07,wspace=.08)
fig.savefig(OUT+'/C03_layout_before_after.png',dpi=90); plt.close(fig)
# ---------------- parts for 3D
uy=[c for c in PCB['components'] if c['reference']=='U1'][0]['center']['y']
REC_FACE=uy-12.6; REC_Z=MB+MT+1.63; FACE=REC_FACE-0.15
def parts(B, revc=True):
    out=[]
    if revc:
        brd=trimesh.creation.extrude_polygon(Polygon([(q['x'],q['y']) for q in PCB['outline']]),1.6); brd.apply_translation((0,0,TOP-1.6))
    else: brd=cyl(27.5,1.6,(0,0,TOP-0.8),sections=128)
    out.append(('pcb',brd,(0.05,0.35,0.15)))
    for ref,f in B.fps.items():
        kx,ky,rot=f['at']; x,y=k2e(kx,ky)
        if ref.startswith(('TP','H')): continue
        if ref=='U1':
            for sx in (-7.62,7.62):
                out.append(('hdr',box(x+sx-1.27,x+sx+1.27,y-10.16,y+10.16,TOP,TOP+SH),(0.08,0.08,0.09)))
                out.append(('spacer',box(x+sx-1.27,x+sx+1.27,y-10.16,y+10.16,TOP+SH,MB),(0.18,0.18,0.2)))
            out.append(('module',box(x-9,x+9,y-11.26,y+11.26,MB,MB+MT),(0.05,0.2,0.35)))
            out.append(('usb',box(-4.47,4.47,y-12.6,y-12.6+7.35,MB+MT,MB+MT+3.26),(0.78,0.78,0.8)))
            out.append(('chip',box(x-2.5,x+2.5,y-2.5,y+2.5,MB+MT,MB+MT+1.2),(0.1,0.1,0.1)))
            out.append(('ant',box(x-1.6,x+1.6,y+6.5,y+11.5,MB+MT,MB+MT+1.2),(0.8,0.65,0.4)))
        elif ref=='U2':
            out.append(('U2',box(x+1.0-2.4,x+1.0+2.4,y-3.4,y+3.4,TOP+3.0,TOP+10.0),(0.12,0.08,0.12)))
        elif ref=='C1': out.append(('C1',cyl(3.15,11.2,(x,y,TOP+5.6)),(0.1,0.35,0.75)))
        elif ref[0]=='D':
            i=int(ref[1:]); a=math.radians(22.5+45*(i-1)); d=np.array((math.cos(a),math.sin(a),0))
            out.append((ref,cyl(2.5,8,np.array([x,y,TOP+3.5])+d*(1.5+4),axis=d,sections=32),(0.06,0.06,0.07)))
        elif ref[0]=='Q': out.append((ref,box(x-1.5,x+1.5,y-.7,y+.7,TOP,TOP+1.1),(0.1,0.1,0.1)))
        else:
            big=ref[0]=='R' and int(ref[1:])<=8; sx,sy=(3.2,1.6) if big else (2.0,1.25)
            if abs(math.sin(math.radians(rot)))>0.7: sx,sy=sy,sx
            out.append((ref,box(x-sx/2,x+sx/2,y-sy/2,y+sy/2,TOP,TOP+0.8),(0.15,0.12,0.1)))
    return out
def plug(w=12.5,h=7.0):
    return [box(-w/2,w/2,FACE-20,FACE,REC_Z-h/2,REC_Z+h/2),cyl(2.4,8,(0,FACE-24,REC_Z),axis=(0,1,0),sections=32),
            cyl(1.9,22,(0,FACE-39,REC_Z),axis=(0,1,0),sections=24)], box(-4.125,4.125,FACE,FACE+6.65,REC_Z-1.2,REC_Z+1.2)
baseC=trimesh.load(E+'/exports/ir360-base.stl'); lidC=lid_assembled(E+'/exports/ir360-lid.stl')
baseB=trimesh.load(EB+'/exports/ir360-base.stl'); lidB=lid_assembled(EB+'/exports/ir360-lid.stl')
# ---------------- C05 enclosure USB opening (before/after)
def wall_view(ax,base,lid,lim=(-24,24),zl=(-1,32)):
    us=np.arange(lim[0],lim[1],0.12); zs=np.arange(zl[0],zl[1],0.12); U,Z=np.meshgrid(us,zs)
    org=np.c_[U.ravel(),np.full(U.size,-60.0),Z.ravel()]; d=np.tile([0,1,0],(U.size,1))
    img=np.zeros(U.size)
    for val,mesh in [(2,lid),(1,base)]:
        loc,idx,_=mesh.ray.intersects_location(org,d,multiple_hits=False); hit=np.zeros(U.size,bool); hit[idx[loc[:,1]<0]]=True; img[hit]=val
    ax.imshow(img.reshape(U.shape),origin='lower',extent=(us[0],us[-1],zs[0],zs[-1]),cmap=ListedColormap(['#ffffff','#5c6b7a','#b9c6d2']),vmin=0,vmax=2,interpolation='nearest')
    ax.set_aspect('equal'); ax.set_xlabel('x (mm)'); ax.set_ylabel('height above table z (mm)')
fig=plt.figure(figsize=(18,15))
for k,(bm,ttl) in enumerate([(baseB,'Rev B base: USB cable slot z 20.0–28 (module port 13 mm inside)'),(baseC,'Rev C base: USB-C opening at the receptacle, z 18.1–28')]):
    ax=fig.add_subplot(2,2,k+1,projection='3d'); s=Scene(); s.add(bm,(0.55,0.62,0.70),ambient=0.35)
    if k==1:
        for n,m,c in parts(B1): 
            if n in ('module','usb','hdr','spacer','pcb'): s.add(m,c,ambient=0.4)
    s.draw(ax); setup(ax,16,-90,lim=42,zlim=(0,30)); ax.set_title(ttl,fontsize=14)
for k,(bm,lm,ttl) in enumerate([(baseB,lidB,'Rev B −y wall from outside, lid on'),(baseC,lidC,'Rev C −y wall from outside, lid on')]):
    ax=fig.add_subplot(2,2,k+3); wall_view(ax,bm,lm); ax.set_title(ttl,fontsize=14)
    if k==1:
        ax.add_patch(Rectangle((-4.47,REC_Z-1.63),8.94,3.26,fill=True,fc='#e0e0e0',ec='k',lw=1.5)); ax.text(0,REC_Z,'USB-C\nreceptacle',ha='center',va='center',fontsize=8)
        ax.add_patch(Rectangle((-6.25,REC_Z-3.5),12.5,7,fill=False,ec='#d62728',lw=2,ls='--'))
        ax.text(-23,30.5,'Opening 14.0 mm wide, from z 18.1 to the lid roof (z 28.0)\nRed dashed: 12.5 × 7 mm plug overmold at full insertion\nSide gap 0.75 mm each, 1.03 mm below, 1.87 mm to the lid roof',fontsize=11,va='top',bbox=dict(fc='white',ec='0.5',alpha=.92))
    else:
        ax.text(-23,30.5,'Rev B: 14 × 8 mm slot above the module;\nthe USB-C port sat 13 mm inside the case',fontsize=11,va='top',bbox=dict(fc='white',ec='0.5',alpha=.92))
fig.suptitle('C05 · ENCLOSURE: new USB-C opening exactly at the relocated receptacle',fontsize=19,weight='bold'); fig.tight_layout(rect=(0,0,1,0.96))
fig.savefig(OUT+'/C05_enclosure_usb_opening.png',dpi=85); plt.close(fig)
# ---------------- C06 assembly with plug inserted
pl,shell=plug()
def scene(cut=None, lid=False):
    s=Scene(); b=baseC
    if cut is not None: b=trimesh.boolean.difference([baseC,cut],engine='manifold')
    s.add(b,(0.55,0.62,0.70),ambient=0.35)
    for n,m,c in parts(B1):
        if cut is not None and n=='usb': continue
        s.add(m,c,ambient=0.42)
    for m in pl: s.add(m,(0.15,0.15,0.17),ambient=0.5)
    if cut is not None:
        s.add(shell,(0.85,0.85,0.88),ambient=0.6)
        usb=[m for n,m,c in parts(B1) if n=='usb'][0]
        s.add(trimesh.boolean.difference([usb,box(-3,6,-100,100,-10,60)],engine='manifold'),(0.78,0.78,0.8),alpha=1,ambient=0.5)
    return s
fig=plt.figure(figsize=(20,10))
ax=fig.add_subplot(1,2,1,projection='3d'); scene().draw(ax); setup(ax,26,-65,lim=44,zlim=(0,30))
ax.set_xlim(-44,44); ax.set_ylim(-70,18); ax.set_box_aspect((88,88,30))
ax.set_title('From outside: straight USB-C plug fully inserted through the opening',fontsize=14)
ax=fig.add_subplot(1,2,2,projection='3d'); scene(cut=box(0,100,-100,100,-10,60)).draw(ax)
setup(ax,8,0,lim=20,zlim=(5,32)); ax.set_xlim(-20,20); ax.set_ylim(-60,-14); ax.set_box_aspect((40,46,27))
ax.set_title('Cutaway (half x > 0 removed): plug shell 6.5 mm inside the receptacle, overmold in the wall opening',fontsize=13)
fig.suptitle('C06 · ASSEMBLY CLOSE-UP (Rev C): socket on the opening, plug at full depth from outside',fontsize=19,weight='bold')
fig.text(0.5,0.03,'Plug model: overmold 12.5 × 7 × 20 mm + strain relief + cable; metal shell 8.25 × 2.4 × 6.65 mm. Interference 0 mm³ with base, lid, module and PCB; spare travel 1.49 mm beyond full mating.',ha='center',fontsize=12)
fig.savefig(OUT+'/C06_assembly_plug_inserted.png',dpi=95,bbox_inches='tight'); plt.close(fig)
# ---------------- C07 section through the USB axis
fig,axs=plt.subplots(1,2,figsize=(20,9))
ax=axs[0]
for mesh,col in [(baseC,'#9aa7b4'),(lidC,'#c7b9a0')]:
    s=mesh.section(plane_origin=[0,0,0],plane_normal=[1,0,0])
    if s is not None:
        for d in s.discrete: ax.fill(d[:,1],d[:,2],color=col,ec='k',lw=.6)
ax.add_patch(Rectangle((-34.8,TOP-1.6),34.8+20,1.6,color='#2e7d32')); ax.text(-18,TOP-1.25,'carrier PCB (tab to y −34.8)',color='white',fontsize=9)
ax.add_patch(Rectangle((uy-10.16,TOP),20.32,SH,color='#222',alpha=.35)); ax.text(uy-9,TOP+3.5,'female header 8.5 mm (behind cut)',fontsize=9)
ax.add_patch(Rectangle((uy-10.16,TOP+SH),20.32,SP,color='#555',alpha=.35)); ax.text(uy-9,TOP+SH+0.6,'pin spacer 2.5',fontsize=8)
ax.add_patch(Rectangle((uy-11.26,MB),22.52,MT,color='#123a5e')); ax.text(uy+1,MB-1.0,'SuperMini PCB',fontsize=9)
ax.add_patch(Rectangle((REC_FACE,REC_Z-1.63),7.35,3.26,color='#c8c8c8',ec='k')); ax.text(REC_FACE+0.3,REC_Z+2.0,'USB-C receptacle',fontsize=9)
ax.add_patch(Rectangle((FACE,REC_Z-1.2),6.65,2.4,color='#888',alpha=.8,ec='k'))
ax.add_patch(Rectangle((FACE-20,REC_Z-3.5),20,7,color='#333',alpha=.75)); ax.text(FACE-19,REC_Z-0.4,'plug overmold 12.5 × 7',color='white',fontsize=9)
ax.annotate('',xy=(REC_FACE,REC_Z+4.6),xytext=(REC_FACE+6.5,REC_Z+4.6),arrowprops=dict(arrowstyle='<->'))
ax.text(REC_FACE+3.25,REC_Z+5.0,'6.5 mm mating',ha='center',fontsize=10)
ax.axvline(-39,color='k',ls=':',lw=.8); ax.axvline(-37,color='k',ls=':',lw=.8)
ax.text(-39.2,1,'outer\nwall',ha='right',fontsize=9); ax.text(-36.8,1,'inner\nwall',fontsize=9)
ax.set_xlim(-60,-8); ax.set_ylim(0,32); ax.set_aspect('equal'); ax.grid(alpha=.25); ax.set_xlabel('y (mm)'); ax.set_ylabel('z (mm)')
ax.set_title('Side section at x = 0 through the USB axis',fontsize=14)
ax=axs[1]
s=baseC.section(plane_origin=[0,0,REC_Z],plane_normal=[0,0,1])
for d in s.discrete: ax.fill(d[:,0],d[:,1],color='#9aa7b4',ec='k',lw=.6)
ox=[q['x'] for q in PCB['outline']]; oy=[q['y'] for q in PCB['outline']]; ax.plot(ox+[ox[0]],oy+[oy[0]],color='#2e7d32',lw=1.2,label='PCB outline (below)')
ax.add_patch(Rectangle((-9,uy-11.26),18,22.52,fill=False,ec='#123a5e',lw=1.5)); ax.text(0,uy,'SuperMini',ha='center',fontsize=10,color='#123a5e')
ax.add_patch(Rectangle((-4.47,REC_FACE),8.94,7.35,color='#c8c8c8',ec='k'))
ax.add_patch(Rectangle((-4.125,FACE),8.25,6.65,color='#888',alpha=.7))
ax.add_patch(Rectangle((-6.25,FACE-20),12.5,20,color='#333',alpha=.7))
ax.text(9,-44,'opening 14.0 mm\nside gap 0.75 mm each',fontsize=10)
ax.text(10,-30,f"module corner to wall {CHK['module_corner_to_inner_wall_mm']} mm",fontsize=10)
ax.set_xlim(-26,26); ax.set_ylim(-60,-8); ax.set_aspect('equal'); ax.grid(alpha=.25); ax.set_xlabel('x (mm)'); ax.set_ylabel('y (mm)')
ax.set_title(f'Top section at the USB axis height z = {REC_Z:.2f} mm',fontsize=14); ax.legend(loc='lower left',fontsize=9)
fig.suptitle('C07 · USB-C SECTION: receptacle mouth 0.35 mm behind the inner wall face, plug reaches full 6.5 mm depth',fontsize=17,weight='bold')
fig.tight_layout(rect=(0,0,1,0.94)); fig.savefig(OUT+'/C07_usb_section.png',dpi=95); plt.close(fig)
print('images ok')
