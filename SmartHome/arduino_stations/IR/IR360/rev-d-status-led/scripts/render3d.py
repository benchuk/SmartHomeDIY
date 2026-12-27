# Simple shaded 3D renderer (matplotlib) for enclosure / assembly process images.
import numpy as np, trimesh, math
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
def shade(mesh, color, light=(-0.4,-0.6,0.8), alpha=1.0, ambient=0.45):
    n=mesh.face_normals; L=np.array(light,float); L/=np.linalg.norm(L)
    d=np.clip(n@L,0,1); c=np.array(color[:3])
    cols=ambient*c+(1-ambient)*d[:,None]*c
    return np.clip(cols,0,1), alpha
class Scene:
    def __init__(self): self.items=[]
    def add(self, mesh, color, alpha=1.0, ambient=0.45):
        self.items.append((mesh,color,alpha,ambient))
    def draw(self, ax):
        tris=[]; cols=[]
        for mesh,color,alpha,ambient in self.items:
            c,_=shade(mesh,color,alpha=alpha,ambient=ambient)
            tris.append(mesh.triangles); cols.append(np.c_[c,np.full(len(c),alpha)])
        T=np.concatenate(tris); C=np.concatenate(cols)
        pc=Poly3DCollection(T, facecolors=C, edgecolors='none', linewidths=0)
        ax.add_collection3d(pc)
def box(x0,x1,y0,y1,z0,z1):
    b=trimesh.creation.box(extents=(x1-x0,y1-y0,z1-z0)); b.apply_translation(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)); return b
def cyl(r,h,center,axis=(0,0,1),sections=48):
    c=trimesh.creation.cylinder(radius=r,height=h,sections=sections)
    c.apply_transform(trimesh.geometry.align_vectors([0,0,1],axis)); c.apply_translation(center); return c
def setup(ax, elev, azim, lim=44, zlim=(0,34)):
    ax.set_xlim(-lim,lim); ax.set_ylim(-lim,lim); ax.set_zlim(*zlim)
    ax.set_box_aspect((2*lim,2*lim,zlim[1]-zlim[0]))
    ax.view_init(elev=elev, azim=azim); ax.set_axis_off()
def lid_assembled(path, lid_top=30.4):
    m=trimesh.load(path); T=np.eye(4); T[1,1]=-1; T[2,2]=-1; T[2,3]=lid_top; m.apply_transform(T); return m
