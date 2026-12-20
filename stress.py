"""Unseen locations with a real, irregular hole outline transplanted into intact areas."""
import json, csv
from pathlib import Path
from scipy.spatial import cKDTree
from scipy import ndimage as nd
import numpy as np
from sources import mesh, SAMPLES, verify, getchunk, ThreadPoolExecutor
from propose import locate
from threadline import normals, Tensor, bridge, interpolate

def stencil():
    return locate(mesh('B'),51,831)[1]

def select():
    old=json.loads(Path('sites.json').read_text())
    mask=stencil()
    chosen=[]
    for i in 'DEHIJ':
        a=mesh(i)
        y,x=np.where(nd.minimum_filter((a>0).all(-1),size=13,mode='constant'))
        prev=np.array([a[u,v] for k,u,v,_ in old if i==k])
        keep=(np.abs(a[y,x]%256-128).max(1)<52)&(cKDTree(prev).query(a[y,x])[0]>300)
        picks=[]
        for index in np.random.default_rng(803+ord(i)).permutation(np.flatnonzero(keep)):
            u,v=int(y[index]),int(x[index])
            center=a[u,v]
            if any(np.linalg.norm(center-p)<300 for p in picks):continue
            block=center//256
            patch=a[u-6:u+6,v-5:v+5].copy()
            patch[mask]=-1
            init=interpolate(patch,mask)
            extent=init[nd.binary_dilation(mask)]
            # Allow room for the second update and CT interpolation within one block.
            if np.max(np.abs(extent-block*256-128))>106:continue
            picks.append(center)
            chosen.append([i,u,v,block[::-1].astype(int).tolist()])
            if len(picks)==10:break
    return chosen

def get_grid(row):
    i,u,v,pos=row
    t=mesh(i)[u-6:u+6,v-5:v+5].copy()
    h=stencil()
    a=t.copy()
    a[h]=-1
    return t,a,h

def evaluate(row):
    t,g,h=get_grid(row)
    ct=getchunk(row[0],row[3])
    p=interpolate(g,h)
    q=bridge(g,h,Tensor(ct,np.array(row[3][::-1])*256+.5))
    out=list(row[:3])
    for surface in (p,q):
        assert np.array_equal(surface[~h],t[~h])
        err=np.abs(((surface[h]-t[h])*normals(t)[h]).sum(1))
        out.extend([float(err.mean()),int((err>4).sum())])
    return out

if __name__=='__main__':
    for i in 'BDEHIJ':verify(i)
    rows=select()
    Path('stress-sites.json').write_text(json.dumps(rows,indent=1))
    print('Held out locations:',len(rows),flush=True)
    with ThreadPoolExecutor(3) as pool:
        results=list(pool.map(evaluate,rows))
    with open('stress.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['id','row','col','plate','plate_over4','threadline','threadline_over4']);w.writerows(results)
    print('Mean normal error',np.mean([r[3:] for r in results],axis=0))
