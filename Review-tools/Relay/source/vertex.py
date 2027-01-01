"""Local endpoint morphology. Uses only native uint8 CT and XYZ links."""
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter1d

def endpoints(tab):
    rc=tab[:,6:8].astype('i8')
    h=tab[:,8].astype('i8')
    loc=np.concatenate([rc,rc+np.c_[1-h,h]])
    _,ia,inv=np.unique(loc,axis=0,return_index=True,return_inverse=True)
    xyz=tab[:,:6].reshape(-1,2,3).transpose(1,0,2).reshape(-1,3)
    return xyz[ia],inv.reshape(2,-1).T

def field(ct,xyz):
    return map_coordinates(ct,np.moveaxis(xyz[...,::-1],-1,0),order=1,mode='reflect',output=np.float32)

def local(ct,p):
    p=p.astype('f')
    v=np.rint(p)
    offsets=np.mgrid[-3:4,-3:4,-3:4].reshape(3,-1).T.astype('f')
    o=offsets[np.linalg.norm(offsets,axis=1)<=3.1]
    a=field(ct,v[:,None]+o)
    axes=np.eye(3,dtype='f')
    d=np.vstack([axes,-axes])
    delta=field(ct,v[:,None]+d)
    center=field(ct,v)
    out=[center,field(ct,p),center-delta.mean(1),center-delta.min(1),delta.max(1)-center,delta.std(1)]
    for rad in [1.5,2.5,3.1]:
        sub=a[:,np.linalg.norm(o,axis=1)<=rad]
        out.extend([sub.mean(1),sub.min(1),sub.max(1),sub.std(1),center-sub.mean(1),np.mean(sub>center[:,None],1)])
    for scale in (1.5,3.0):
        u=p[:,None]+o[None]*scale/3
        g=field(ct,u[:,:,None]+d[None,None]*1.25)
        g=g[:,:,:3]-g[:,:,3:]
        eig,vec=np.linalg.eigh(np.einsum('nki,nkj->nij',g,g))
        n=vec[:,:,2]
        out.extend([eig[:,2]**.5,eig[:,1]**.5,(eig[:,2]-eig[:,1])/(1+eig[:,2]),abs(((v-p)*n).sum(1))])
        for ctr in (v,p):
            prof=field(ct,ctr[:,None]+n[:,None]*np.arange(-8,9,dtype='f')[None,:,None])
            prof=gaussian_filter1d(prof,.75,axis=1)
            l=prof[:,8::-1];r=prof[:,8:]
            def pair(x,y):out.extend([np.minimum(x,y),np.maximum(x,y)])
            out.extend([l[:,0],np.abs(l[:,1]-r[:,1]),np.abs(l[:,2]-r[:,2])])
            for k in (3,6,9):
                x=l[:,:k];y=r[:,:k]
                pair(x.max(1)-x[:,0],y.max(1)-y[:,0])
                pair(x[:,0]-x.min(1),y[:,0]-y.min(1))
                pair((x-np.minimum.accumulate(x,axis=1)).max(1),(y-np.minimum.accumulate(y,axis=1)).max(1))
                out.append(abs(x-y).mean(1))
    return np.column_stack(out).astype('f')

def vertex(ct,tab):
    pos,pairs=endpoints(tab)
    v=np.vstack([local(ct,pos[i:i+256]) for i in range(0,len(pos),256)])
    return v,pairs
