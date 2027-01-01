"""Resample a CT crop at shifted lattice origins to estimate sensitivity to alignment."""
import numpy as np,itertools
from scipy.ndimage import binary_dilation,map_coordinates
from support import links
def phase(ct,o,g,h):
    if ct.dtype!=np.uint8 or ct.ndim!=3 or g.shape!=(*h.shape,3) or not np.isfinite(g).all() or g.min()<=0 or not h.any() or h[:,[0,-1]].any() or h[[0,-1]].any():raise ValueError('Need enclosed omission, filled XYZ and half resolution scan')
    loc=links(h);a=g[tuple(loc[:,:2].T)];b=g[tuple(loc[:,2:].T)]
    pts=a[:,None]+np.array([.25,.5,.75])[None,:,None]*(b-a)[:,None]
    rim=g[binary_dilation(h,np.ones((3,3)))&~h]
    local=(np.vstack([pts.reshape(-1,3),rim])-o)/2
    off=np.mgrid[-2:3,-2:3,-2:3].reshape(3,-1).T
    off=off[np.linalg.norm(off,axis=1)<=2]
    out=[]
    for shift in [None]+list(itertools.product([0,1],repeat=3)):
        if shift is None:volume=ct;pos=local
        else:
            z,y,x=shift;v=ct[z:,y:,x:]
            shape=np.array(v.shape)//2
            volume=v[:2*shape[0],:2*shape[1],:2*shape[2]].reshape(*(i for n in shape for i in [n,2])).mean((1,3,5),dtype='f')
            pos=(local-.5-np.array(shift[::-1]))/2
        q=(pos[:,None]+off/(2 if shift is not None else 1))[...,::-1]
        if (q<0).any() or (q>np.array(volume.shape)-1).any():raise ValueError('Insufficient context')
        vals=map_coordinates(volume,np.moveaxis(q,-1,0),order=1,output='f').max(1)
        r=vals[3*len(loc):]
        low,med=np.quantile(r,[.05,.5])
        if med<=0:raise ValueError('Empty rim')
        out.append((low-vals[:3*len(loc)].reshape(-1,3).min(1))/med)
    return loc,np.column_stack(out)
