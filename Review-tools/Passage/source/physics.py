"""Native-resolution CT features. No annotations or absolute location as predictors."""
import numpy as np
from scipy.ndimage import map_coordinates
def pix(ct,x):
    return map_coordinates(ct,np.moveaxis(x[...,::-1],-1,0),order=1,output=np.float32,mode='reflect')
def batch(ct,p,q):
    step=q-p
    t=np.linspace(0,1,9,dtype='f')
    line=p[:,None]+step[:,None]*t[None,:,None]
    out=[]
    def stats(v):
        left,right=v[:,0],v[:,-1]
        out.extend([np.minimum(left,right),np.maximum(left,right),v[:,1:-1].mean(1),v.min(1),v.max(1),v.std(1),abs(left-right)])
    raw=pix(ct,line)
    stats(raw);stats(abs(np.diff(raw,axis=1)))
    for scale in (2.,4.):
        eye=np.eye(3,dtype='f')
        center=np.vstack([np.zeros((1,3),'f'),eye,-eye,np.mgrid[-1:2:2,-1:2:2,-1:2:2].reshape(3,-1).T.astype('f')*.65])*scale
        dx=np.vstack([eye,-eye])*max(1.,scale*.55)
        g=pix(ct,line[:,:,None,None]+center[None,None,:,None]+dx[None,None,None])
        v=g[...,:3]-g[...,3:]
        e,u=np.linalg.eigh(np.einsum('ntki,ntkj->ntij',v,v))
        n=u[:,:,:,2];conf=(e[:,:,2]-e[:,:,1])/(e[:,:,2]+1)
        dot=(n[:,1:]*n[:,:-1]).sum(-1)
        n[:,1:]*=np.where(dot<0,-1,1).cumprod(1)[:,:,None]
        delta=(n*step[:,None]).sum(-1)
        flux=(delta[:,1:]+delta[:,:-1])/16
        cumulative=np.column_stack([np.zeros(len(p)),flux.cumsum(1)])
        disp=(conf*delta).mean(1)
        out.extend([abs(disp),abs(flux.sum(1)),abs(flux).sum(1),np.ptp(cumulative,axis=1),np.abs(n[:,0]*n[:,-1]).sum(1)])
        for z in [conf,abs(dot),abs(delta),abs(delta)*conf]:stats(z)
        # signed sub-surface offset estimated by local peak mass at each point
        axis=np.arange(-6,7,dtype='f')
        v=pix(ct,line[:,:,None]+n[:,:,None]*axis[None,None,:,None])
        mass=np.exp((v-v.max(2,keepdims=True))/22-(axis/4)**2)
        shift=(mass*axis).sum(2)/mass.sum(2)
        slip=flux+np.diff(shift,axis=1)
        for z in [abs(shift),v.max(2)-raw,v.mean(2),v.std(2),abs(slip)]:stats(z)
        out.extend([abs(slip.sum(1)),np.ptp(cumulative+shift,axis=1),abs(shift[:,0]-shift[:,-1])])
        diff=v[:,0]-v[:,-1]
        out.extend([np.mean(abs(diff),1),np.std(diff,1),np.max(abs(diff),1)])
    return np.column_stack(out).astype('f')
def native(ct,p,q):
    if ct.ndim!=3 or ct.dtype!=np.uint8 or p.shape!=q.shape or p.ndim!=2 or p.shape[1]!=3 or len(p)==0:raise ValueError('Expected XYZ links and uint8 CT')
    for v in (p,q):
        if not np.isfinite(v).all() or (v<8).any() or (v>np.asarray(ct.shape[::-1])-8).any():raise ValueError('Need scan margin')
    return np.vstack([batch(ct,p[j:j+256].astype('f'),q[j:j+256].astype('f')) for j in range(0,len(p),256)])
