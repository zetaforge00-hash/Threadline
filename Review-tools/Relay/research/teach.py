from vertex import *
from pathlib import Path
import sys,time
d=Path(__file__).resolve().parent
work=d.parent
sys.path.insert(0,str(work/'flux'))
from local_data import read
for j in range(31):
    mask=read(j,'mask')
    ct=read(j,'volume')
    tab=np.load(work/f'flux/tab{j}.npy')
    pos,pairs=endpoints(tab)
    rng=np.random.default_rng(810+j)
    def ids(p):
        delta=np.vstack([np.zeros((1,3)),np.eye(3),-np.eye(3)])
        return mask[tuple((np.rint(p)[:,None]+delta[None]).astype(int).transpose(2,0,1)[::-1])]
    def cls(v):
        a=v[:,0]
        return np.where(a>0,1+np.any((v[:,1:]>0)&(v[:,1:]!=a[:,None]),axis=1).astype(int),0)
    y=cls(ids(pos))
    observed=pos[y>0]
    if len(observed):
        q=observed[rng.integers(0,len(observed),size=14000)]+rng.normal(0,3,(14000,3))
        q=q[((q>=9)&(q<247)).all(1)]
        labels=cls(ids(q))
        ix=np.concatenate([np.flatnonzero(labels==k)[:400] for k in (2,1,0)])
        x=np.vstack([local(ct,q[i]) for i in np.array_split(ix,6)])
        np.savez(d/f't{j}.npz',y=y,extra=x,labels=labels[ix])
    else: np.savez(d/f't{j}.npz',y=y,extra=np.zeros((0,128)),labels=np.zeros(0,int))
    if j%5==0:print(j,np.bincount(y),flush=True)
