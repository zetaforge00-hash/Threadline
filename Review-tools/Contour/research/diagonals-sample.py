from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
D=Path(__file__).resolve().parent;w=D.parent
orig=np.array([list(map(int,n.split('_')))[::-1] for n in (w/'sheet-test/cubes.txt').read_text().splitlines()])
old=np.load(w/'flux/all.npy')
used=[old[:,:7],np.load(w/'saddle/foreign.npy')[:,1:8]]
for path in ['relay','span','spancheck','contour']:
    z=np.load(w/path/'unseen.npz')
    used.append(np.c_[z['cube'],z['tab'][:,:6]])
used=np.vstack(used);tree=cKDTree((used[:,1:4]+used[:,4:7])*.5+orig[used[:,0].astype(int)])
a=np.load(w/'relay/unseen.npz')
records=[]
for c in np.unique(a['cube']):
 m=a['cube']==c
 assert len(np.unique(a['mesh'][m]))==1
 loc={}
 for row in a['tab'][m]:
    r,l,h=map(int,row[6:])
    loc[r,l]=row[:3];loc[r+1-h,l+h]=row[3:6]
 for (r,l),p in sorted(loc.items()):
    if (r+l)%2:continue
    for axis,delta in [(0,1),(1,-1)]:
        if (r+1,l+delta) not in loc or (r,l+delta) not in loc or (r+1,l) not in loc:continue
        q=loc[r+1,l+delta]
        if 8<=np.linalg.norm(p-q)<=34:
            records.append([c,a['mesh'][m][0],*p,*q,(r+l)//2,100000+(r-l)//2,axis])
t=np.array(records)
dist=tree.query(.5*(t[:,2:5]+t[:,5:8])+orig[t[:,0].astype(int)])[0]
print(len(t),sum(dist>5),len(np.unique(t[:,1])),len(np.unique(t[:,0])),flush=True)
np.savez(D/'unseen.npz',cube=t[:,0].astype(int),mesh=t[:,1].astype(int),tab=t[:,2:],dist=dist)
