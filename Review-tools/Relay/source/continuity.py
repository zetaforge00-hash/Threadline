"""Iterative square consistency. Alternative paths can raise or lower a link score."""
import numpy as np
def paths(loc):
    edges={tuple(k):i for i,k in enumerate(loc.tolist())}
    if len(edges)!=len(loc):raise ValueError('Non-unique grid positions')
    out=np.full((len(loc),2,3),-1,dtype='i4')
    for (r,c,h),i in edges.items():
        for direction,j in enumerate((-1,1)):
            if h:alt=[(r+j,c,1),(min(r,r+j),c,0),(min(r,r+j),c+1,0)]
            else:alt=[(r,c+j,0),(r,min(c,c+j),1),(r+1,min(c,c+j),1)]
            if all(k in edges for k in alt):out[i,direction]=[edges[k] for k in alt]
    return out
def chain(adj,score,steps=4,mix=.5,mode='symmetric'):
    s=score.astype(float).copy()
    for _ in range(steps):
        values=np.r_[s,np.inf][adj].max(2).min(1)
        if mode=='cap':values=np.minimum(s,values)
        s=np.where(np.isfinite(values),(1-mix)*s+mix*values,s)
    return s

