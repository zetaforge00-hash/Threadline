"""CT support and topology gate. All decisions use the source acquisition alone."""
import numpy as np
from scipy import ndimage as nd

_OFF=np.mgrid[-4:5:2,-4:5:2,-4:5:2].reshape(3,-1).T
_OFF=_OFF[np.linalg.norm(_OFF,axis=1)<=4]
REASONS={1:'weak point',2:'weak edge',4:'edge length',8:'face orientation',16:'unattached',32:'invalid rim'}
def peak(ct,org,xyz):
    q=((xyz[:,None,:]+_OFF[None,:,:]-np.array(org))/2)[...,::-1]
    if not np.isfinite(q).all() or (q<0).any() or (q>np.array(ct.shape)-1).any():
        raise ValueError('Incomplete CT coverage')
    return nd.map_coordinates(ct,np.moveaxis(q,-1,0),order=1,output=np.float32).max(1)
def quads(valid):
    return valid[:-1,:-1]&valid[1:,:-1]&valid[:-1,1:]&valid[1:,1:]
def anchored(h,ok):
    q=quads(~h|ok)
    reached=nd.binary_propagation(quads(~h),mask=q)
    covered=np.zeros_like(h)
    for a,b in [(0,0),(0,1),(1,0),(1,1)]:
        covered[a:a+len(q),b:b+q.shape[1]]|=reached
    return h&ok&covered
def decide(p,t,h,ct,org):
    t=np.asarray(t,dtype=np.float64)
    p=np.asarray(p,dtype=np.float64)
    h=np.asarray(h,bool)
    if t.shape!=h.shape+(3,) or p.shape!=t.shape or not h.any() or not np.all(t>0) or not np.isfinite(t).all() or not np.isfinite(p).all() or not np.array_equal(p[~h],t[~h]):
        raise ValueError('Invalid geometry or changed measured coordinates')
    if h[:2].any() or h[-2:].any() or h[:,:2].any() or h[:,-2:].any():
        raise ValueError('Two measured cells required around the gap')
    r=nd.binary_dilation(h,np.ones((3,3)))&~h
    score=peak(ct,org,np.vstack([t[h],p[r]]))
    n=int(h.sum())
    cut=float(np.quantile(score[n:],.05))
    flags=np.zeros_like(h,dtype='u1')
    flags[h]=(score[:n]<cut)
    if cut<=0 or np.ptp(score[n:])<1e-6:
        flags[h]|=32
    for axis in (0,1):
        x,y=((slice(None,-1),slice(None)),(slice(1,None),slice(None))) if axis==0 else ((slice(None),slice(None,-1)),(slice(None),slice(1,None)))
        m=h[x]|h[y]
        v,u=t[x][m],t[y][m]
        length=np.linalg.norm(v-u,axis=1)
        mid=v[:,None,:]*np.array([.25,.5,.75])[None,:,None]+u[:,None,:]*np.array([.75,.5,.25])[None,:,None]
        weak=peak(ct,org,mid.reshape(-1,3)).reshape(-1,3).min(1)<cut
        codes=weak.astype('u1')*2+((length<8)|(length>34)).astype('u1')*4
        for sl in (x,y):flags[sl][m]|=codes
    corners=[(slice(None,-1),slice(None,-1)),(slice(1,None),slice(None,-1)),(slice(1,None),slice(1,None)),(slice(None,-1),slice(1,None))]
    for j in range(4):
        u,v,b=corners[j],corners[(j+1)%4],corners[(j+2)%4]
        face=lambda q:np.cross(q[v]-q[u],q[b]-q[u])
        m0,m1=face(p),face(t)
        length=np.linalg.norm(m0,axis=2)*np.linalg.norm(m1,axis=2)
        bad=((m0*m1).sum(2)<.70*length)|(length<1e-8)
        for xy in corners:flags[xy][bad]|=8
    ok=h&(flags==0)
    keep=anchored(h,ok)
    flags[ok&~keep]|=16
    assert np.array_equal(anchored(h,keep),keep)
    return dict(keep=keep[h],flags=flags[h],peak=score,cut=np.array(cut))
