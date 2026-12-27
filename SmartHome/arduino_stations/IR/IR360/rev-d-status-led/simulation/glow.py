
"""Rev D glow compositor (toned down): Blender off/lit pairs -> frames driven by firmware LED colours.
The Blender 'lit' pass is clipped to white on the light-pipe cap, and in the hero view the cap is already clipped in the
'off' pass. So: the cap is segmented, its clipped emission is replaced by a flat dome level taken from the halo just
outside the cap, an over-bright off cap is darkened to frosted grey, and a soft shoulder keeps highlights coloured."""
import numpy as np, json
from PIL import Image
from scipy import ndimage
W='/workspace/ir360-review/rev-d-status-led'; BL=W+'/simulation/blender_v2'
CAP=64.0
FALLBACK_CAP={}
def lin(a): a=a/255.0; return np.where(a<=0.04045,a/12.92,((a+0.055)/1.055)**2.4)
def srgb(l): l=np.clip(l,0,1); return np.where(l<=0.0031308,l*12.92,1.055*l**(1/2.4)-0.055)
_meta=None
def meta(name='meta_stills.json'):
    return json.load(open(f'{BL}/{name}'))
def load(view,size,folder=BL,center=None):
    off=np.asarray(Image.open(f'{folder}/{view}_off.png').convert('RGB').resize(size,Image.LANCZOS)).astype(np.float32)
    lit=np.asarray(Image.open(f'{folder}/{view}_lit.png').convert('RGB').resize(size,Image.LANCZOS)).astype(np.float32)
    sx=size[0]/1280.0
    if center is None: center=meta()[view]
    cx,cy=center[0]*sx,center[1]*sx
    lo,ll=lin(off),lin(lit)
    D=np.clip(ll-lo,0,None).mean(axis=2)
    sat=(lit>=254).any(axis=2)
    # cap segmentation: region around the projected cap centre that differs from the lid
    g=off.mean(axis=2)
    m=np.zeros(g.shape,bool)
    if 0<=int(cy)<g.shape[0] and 0<=int(cx)<g.shape[1]:
        c0=np.median(g[max(0,int(cy)-3):int(cy)+4, max(0,int(cx)-3):int(cx)+4])
        cand=np.abs(g-c0)<28
        lab,n=ndimage.label(cand); cid=lab[int(cy),int(cx)]
        if cid: m=ndimage.binary_fill_holes(lab==cid)
        if m.sum()>4000 or m.sum()<20:
            # leaked into a bright lid highlight: segment by edges instead
            gm=np.hypot(ndimage.sobel(g,0),ndimage.sobel(g,1)); free=~ndimage.binary_closing(gm>40,iterations=2)
            lab2,_=ndimage.label(free); cid2=lab2[int(cy),int(cx)]; m=lab2==cid2 if cid2 else np.zeros(g.shape,bool)
            yy,xx=np.mgrid[0:g.shape[0],0:g.shape[1]]
            m&=((xx-cx)**2/(70*sx)**2+(yy-cy)**2/(50*sx)**2)<1.6
            m=ndimage.binary_fill_holes(m)
            if m.sum()>4000 or m.sum()<20: m=np.zeros(g.shape,bool)
    cap=m
    if not cap.any() and view in FALLBACK_CAP:
        src,dx,dy=FALLBACK_CAP[view]
        cap=np.zeros(g.shape,bool); sc=src
        ys,xs=np.nonzero(sc)
        ys2=np.clip(np.round(ys+dy*sx).astype(int),0,g.shape[0]-1); xs2=np.clip(np.round(xs+dx*sx).astype(int),0,g.shape[1]-1)
        cap[ys2,xs2]=True; cap=ndimage.binary_fill_holes(ndimage.binary_closing(cap,iterations=2))
    ring=ndimage.binary_dilation(cap,iterations=int(8*sx)+2)&~ndimage.binary_dilation(cap,iterations=2)&~sat
    lvl=float(np.percentile(D[ring],75)) if ring.sum()>10 else 0.3
    E=D.copy()
    E[cap]=max(lvl*2.2,0.35)
    unk=sat&~cap
    if unk.any():
        ind=ndimage.distance_transform_edt(unk,return_distances=False,return_indices=True); E[unk]=E[tuple(ind)][unk]
    E=ndimage.gaussian_filter(E,0.8)
    base=lo.copy()
    if cap.any() and off[cap].mean()>225:   # hero view: the unlit cap is blown out by the key light
        capf=ndimage.gaussian_filter(cap.astype(np.float32),1.0)[...,None]
        base=base*(1-capf)+base*0.40*capf
    bloom=ndimage.gaussian_filter(E,size[0]/70); wide=ndimage.gaussian_filter(E,size[0]/22)
    return dict(base=base,E=E,bloom=bloom,wide=wide,cap=cap,size=size,lvl=lvl)
def comp(V,rgb,gain=1.0):
    col=np.clip(np.array(rgb,dtype=np.float32)/CAP*gain,0,None)
    L=V['E']*1.0+V['bloom']*1.1+V['wide']*0.5
    img=V['base']+L[...,None]*col
    knee=0.85
    img=np.where(img>knee, knee+(1-knee)*(1-np.exp(-(img-knee)/(1-knee))), img)
    return (srgb(img)*255).astype(np.uint8)
