"""Post hoc comparison to the length and collinearity objective in villa's InpaintSurface.cpp.
Independent SciPy implementation. Does not execute VC3D or reproduce Ceres termination.
"""
import csv,json
import numpy as np
from pathlib import Path
from scipy.optimize import least_squares
from evaluate import region
from threadline import interpolate,normals

def geometry(grid,hole):
    start=interpolate(grid,hole,'harmonic')
    idx=np.arange(hole.size).reshape(hole.shape)
    edges=np.vstack([np.column_stack([g[:,:-1].ravel(),g[:,1:].ravel()]) for g in (idx,idx.T)])
    triples=np.vstack([np.column_stack([g[:,:-2].ravel(),g[:,1:-1].ravel(),g[:,2:].ravel()]) for g in (idx,idx.T)])
    active=hole.ravel()[edges].any(1)
    pts=start.reshape(-1,3).copy()
    lengths=np.linalg.norm(pts[edges[~active,1]]-pts[edges[~active,0]],axis=1)
    unit=np.sort(lengths)[len(lengths)//2]
    a,b=edges[active].T
    i,j,k=triples[hole.ravel()[triples].any(1)].T
    mask=hole.ravel()
    def parts(x):
        pts[mask]=x.reshape(-1,3)
        d=pts[b]-pts[a]
        u=pts[j]-pts[i]
        v=pts[k]-pts[j]
        L,M,N=(np.maximum(1e-12,np.linalg.norm(t,axis=1)) for t in (d,u,v))
        u=u/M[:,None];v=v/N[:,None]
        dot=np.sum(u*v,axis=1)
        return L,M,N,d,u,v,dot
    def fun(x):
        L,_,_,_,_,_,dot=parts(x)
        return np.r_[np.maximum(unit/L,L/unit)-1,1-dot]
    def jac(x):
        L,M,N,d,u,v,dot=parts(x)
        dl=d*(np.where(L<unit,-unit/L**2,1/unit)/L)[:,None]
        du=(v-dot[:,None]*u)/M[:,None]
        dv=(u-dot[:,None]*v)/N[:,None]
        rows=np.arange(len(a)); t=len(a)+np.arange(len(i))
        out=np.zeros((len(a)+len(i),len(pts),3))
        out[rows,a]=-dl;out[rows,b]=dl
        out[t,i]=du;out[t,j]=dv-du;out[t,k]=-dv
        return out[:,mask].reshape(len(out),-1)
    res=least_squares(fun,start[hole].ravel(),jac=jac,method='lm',max_nfev=2000)
    start[hole]=res.x.reshape(-1,3)
    return start,res.success,res.nfev

if __name__=='__main__':
    sites=json.loads(Path('sites.json').read_text())
    out=[]
    for row in sites:
        t,g,h,*_=region(row)
        p,ok,n=geometry(g,h)
        diff=p[h]-t[h]
        err=np.abs((diff*normals(t)[h]).sum(1))
        out.append([*row[:3],float(err.mean()),int((err>4).sum()),float(np.linalg.norm(diff,axis=1).mean()),int(ok),n])
    with open('geometry.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['id','row','col','geometry','geometry_over4','geometry_xyz','success','calls']);w.writerows(out)
    s=[r for r in out if r[0] not in 'AB']
    print(len(s),'cases',np.mean([r[3] for r in s]),sum(r[4] for r in s),sum(r[6] for r in s),'converged')
