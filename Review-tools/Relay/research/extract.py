from vertex import *
from pathlib import Path
import sys
d=Path(__file__).resolve().parent
work=d.parent
out=work.parents[1]/'outputs'
sys.path.insert(0,str(work/'flux'))
from local_data import read
ext=dict(np.load(out/'Threadline Saddle/other-meshes.npz'))
for j in range(80):
    ct=read(j,'volume')
    tab=np.load(work/f'flux/tab{j}.npy')
    v,pairs=vertex(ct,tab)
    np.savez(d/f'v{j}.npz',v=v,pairs=pairs)
    if j%5==0:print(j,v.shape,flush=True)
    for m in np.unique(ext['mesh'][ext['cube']==j]):
        i=np.flatnonzero((ext['mesh']==m)&(ext['cube']==j))
        v,pairs=vertex(ct,ext['tab'][i])
        np.savez(d/f'e{j}_{m}.npz',v=v,pairs=pairs,i=i)
