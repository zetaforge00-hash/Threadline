"""No annotation or reference inputs. Native unit is one full-res voxel."""
import numpy as np
from scipy.ndimage import binary_dilation,map_coordinates
def links(h):
    return np.vstack([np.c_[p,p+step] for p,step in [(np.argwhere(h[1:]|h[:-1]),[1,0]),(np.argwhere(h[:,1:]|h[:,:-1]),[0,1])]])
def profile(ct,o,g,h):
    h=np.asarray(h,bool)
    if ct.dtype!=np.uint8 or ct.ndim!=3 or g.shape!=(*h.shape,3) or not np.isfinite(g).all() or g.min()<=0 or not h.any() or h[:,[0,-1]].any() or h[[0,-1]].any():raise ValueError('Need a filled, positive XYZ grid with enclosed omission and half-resolution uint8 CT')
    loc=links(h);a=g[tuple(loc[:,:2].T)];b=g[tuple(loc[:,2:].T)]
    pts=a[:,None]+np.array([.25,.5,.75])[None,:,None]*(b-a)[:,None]
    rim=g[binary_dilation(h,np.ones((3,3)))&~h]
    local=(np.vstack([pts.reshape(-1,3),rim])-o)/2
    off=np.mgrid[-2:3,-2:3,-2:3].reshape(3,-1).T
    off=off[np.linalg.norm(off,axis=1)<=2]
    features=[]
    for scale in [1.,2.]:
        if scale==1:
            volume=ct;x=local
        else:
            shape=np.array(ct.shape)//2
            volume=ct[:2*shape[0],:2*shape[1],:2*shape[2]].reshape(*(i for n in shape for i in [n,2])).mean((1,3,5),dtype='f')
            x=(local-.5)/2
        coord=(x[:,None]+off/scale)[...,::-1]
        if not np.isfinite(coord).all() or (coord<0).any() or (coord>np.array(volume.shape)-1).any():raise ValueError('Need more scan context')
        vals=map_coordinates(volume,np.moveaxis(coord,-1,0),order=1,output='f').max(1)
        rimvals=vals[3*len(loc):]
        low,med=np.quantile(rimvals,[.05,.50])
        if med<=0:raise ValueError('Empty rim')
        features.append((low-vals[:3*len(loc)].reshape(-1,3).min(1))/med)
    return loc,np.stack(features,1)
