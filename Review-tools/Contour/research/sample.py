import numpy as np,json
from pathlib import Path
from scipy.spatial import cKDTree
D=Path(__file__).resolve().parent
w=D.parent/'sheet-test'
names=(w/'cubes.txt').read_text().splitlines()
rows=[r for r in json.loads((w/'mesh-sizes.json').read_text()) if sum(r['files'].get(x+'.tif',0) for x in 'xyz')<=256*1024**2]
orig=np.array([list(map(int,n.split('_')))[::-1] for n in names])
old=np.load(D.parent/'flux/all.npy')
foreign=np.load(D.parent/'saddle/foreign.npy')[:,1:]
used=np.vstack([old[:,:7],foreign[:,:7]])
prev=np.load(D.parent/"relay/unseen.npz")
blocked=set(prev["mesh"].tolist())
used=np.vstack([used,np.c_[prev["cube"],prev["tab"][:,:6]]])
prev2=np.load(D.parent/"span/unseen.npz")
blocked.update(prev2["mesh"].tolist())
used=np.vstack([used,np.c_[prev2["cube"],prev2["tab"][:,:6]]])
prev3=np.load(D.parent/"spancheck/unseen.npz")
blocked.update(prev3["mesh"].tolist())
used=np.vstack([used,np.c_[prev3["cube"],prev3["tab"][:,:6]]])
tree=cKDTree((used[:,1:4]+used[:,4:7])*.5+orig[used[:,0].astype(int)])
def collect():
    links=[[] for _ in names]
    for f in sorted((w/'collected').glob('*.npz'),key=lambda x:int(x.stem)):
        if int(f.stem) in blocked:continue
        with np.load(f) as z:
            for k in z.files:
                if names.index(k)>=39:links[names.index(k)].append(z[k])
    selected=[]
    for j,batches in enumerate(links):
        if not batches:continue
        arr=np.vstack(batches)
        center=(arr[:,:3]+arr[:,3:6])*.5+orig[j]
        keep=tree.query(center)[0]>5
        arr=arr[keep];center=center[keep]
        # Select one whole mesh per CT cube on the count of spatially distinct links.
        if not len(arr):continue
        m=int(np.bincount(arr[:,6].astype(int)).argmax())
        chosen=arr[arr[:,6]==m]
        selected.append((j,m,len(chosen)))
    print('regions, meshes, rows',len(selected),len(set(k[1] for k in selected)),sum(k[2] for k in selected),flush=True)
    print(selected[:7],flush=True)
    return selected
if __name__=='__main__':
    from PIL import Image; Image.MAX_IMAGE_PIXELS=100000000
    selected=collect()
    samples=[]
    for m in sorted(set(s[1] for s in selected)):
        folder=w/'meshes'/rows[m]['segment']
        a=[np.asarray(Image.open(folder/(k+'.tif'))) for k in 'xyz']
        js=[j for j,i,n in selected if i==m]
        for start in range(0,len(a[0])-1,128):
            g=np.stack([x[start:start+129] for x in a],-1)
            valid=(g>0).all(2)
            if not valid.any():continue
            mini=g[valid].min(0);maxi=g[valid].max(0)
            for j in js:
                if not ((orig[j]+247>mini)&(orig[j]+9<=maxi)).all():continue
                ok=valid&((g>=orig[j]+9)&(g<orig[j]+247)).all(2)
                for axis,pair in enumerate([ok[:-1]&ok[1:],ok[:128,:-1]&ok[:128,1:]]):
                    r,c=np.where(pair)
                    if not len(r):continue
                    p=g[r,c];q=g[r+1-axis,c+axis]
                    L=np.linalg.norm(p-q,axis=1)
                    use=(L>=8)&(L<=34)
                    samples.append(np.c_[np.full(len(r),m),np.full(len(r),j),p-orig[j],q-orig[j],start+r,c,np.full(len(r),axis)][use])
        print(m,len(samples),flush=True)
    tab=np.vstack(samples)
    dist=tree.query((tab[:,2:5]+tab[:,5:8])*.5+orig[tab[:,1].astype(int)])[0]
    assert sum(dist>5)==sum(k[2] for k in selected) and not (set(tab[:,0].astype(int)) & blocked)
    np.savez(D/'unseen.npz',tab=tab[:,2:],cube=tab[:,1].astype(int),mesh=tab[:,0].astype(int),dist=dist)
    print('all',tab.shape,'evaluated',sum(dist>5),flush=True)

