"""Produce a separate review-only TIFXYZ candidate for one enclosed missing component."""
from itertools import product
from concurrent.futures import ThreadPoolExecutor
import argparse, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from sources import ROOT,SAMPLES,mesh,getchunk,verify
from threadline import read_grid,interpolate,bridge,normals,Tensor,tf

def locate(g,row,col):
    if not (0<=row<g.shape[0] and 0<=col<g.shape[1]):raise ValueError('Seed outside grid')
    missing=(g==-1).all(2)
    if not missing[row,col]:raise ValueError('Choose a missing vertex')
    lab,_=nd.label(missing,np.ones((3,3)))
    mask=lab==lab[row,col]
    if not 1<=mask.sum()<=160:raise ValueError('Component too large or exterior')
    y,x=np.where(mask)
    if min(y.min(),x.min(),len(g)-1-y.max(),g.shape[1]-1-x.max())<2:
        raise ValueError('Need two known rows on every side')
    box=np.s_[y.min()-2:y.max()+3,x.min()-2:x.max()+3]
    if not np.all(g[box][~mask[box]]>0):raise ValueError('Incomplete rim')
    return box,mask[box]

def crop(i,plate,hole):
    points=plate[nd.binary_dilation(hole)]
    lo=np.floor((points.min(0)-40)/2).astype(int)
    hi=np.ceil((points.max(0)+40)/2).astype(int)+1
    if min(lo)<0 or max(hi-lo)>256: raise ValueError('Unusable CT bounds')
    keys=list(product(*(range(l//128,(h-1)//128+1) for l,h in zip(lo[::-1],hi[::-1]))))
    if len(keys)>16:raise ValueError('CT request exceeds 16 chunks')
    out=np.zeros(tuple((hi-lo)[::-1]),np.uint8)
    with ThreadPoolExecutor(3) as pool:
        for key,chunk in zip(keys,pool.map(lambda pos:getchunk(i,pos),keys)):
            start=np.array(key)*128
            l=np.maximum(start,lo[::-1]);h=np.minimum(start+128,hi[::-1])
            src=tuple(slice(a,b) for a,b in zip(l-start,h-start))
            dst=tuple(slice(a,b) for a,b in zip(l-lo[::-1],h-lo[::-1]))
            out[dst]=chunk[src]
    return out,lo*2+.5

def propose(i,row,col,path):
    if path.exists():raise FileExistsError('Choose a new output directory')
    verify(i)
    full=mesh(i)
    box,hole=locate(full,row,col)
    grid=full[box]
    plate=interpolate(grid,hole)
    ct,org=crop(i,plate,hole)
    candidate=bridge(grid,hole,Tensor(ct,org))
    shift=np.linalg.norm((candidate-plate)[hole],axis=-1)
    lengths=[]
    for axis in [0,1]:
        lengths.extend(np.linalg.norm(np.diff(candidate,axis=axis),axis=-1)[
            np.diff(hole.astype(int),axis=axis)!=0].tolist())
    if (not np.isfinite(candidate).all() or np.max(shift)>=9.99 or min(lengths)<8
            or max(lengths)>34 or (normals(plate)*normals(candidate)).sum(2)[hole].min()<.7):
        raise ValueError('Geometry check failed. Leave the hole unchanged.')
    altered=np.zeros(full.shape[:2],bool)
    altered[box]=hole
    before=full.astype('f')
    result=before.copy()
    result[altered]=candidate[hole]
    meta=json.loads((ROOT/'data'/i/'meta.json').read_text())
    meta.pop('area_vx2',None)
    meta['uuid']=path.name
    meta['bbox']=[reduce(result[(result>0).all(-1)],axis=0).tolist() for reduce in (np.min,np.max)]
    path.mkdir(parents=True)
    for k,c in enumerate('xyz'):tf.imwrite(path/(c+'.tif'),result[:,:,k])
    tf.imwrite(path/'proposed.tif',altered.astype('u1'))
    (path/'meta.json').write_text(json.dumps(meta,indent=2))
    check=read_grid(path)
    if not np.array_equal(check[~altered],before[~altered]):raise RuntimeError('Input vertex changed')
    report=dict(source=SAMPLES[i],seed=[row,col],status='unverified proposal for human review',
                vertices=int(hole.sum()),max_shift_from_plate=float(shift.max()),
                unchanged_known=int((before>0).all(-1).sum()),unchanged_elsewhere=True)
    (path/'review.json').write_text(json.dumps(report,indent=2))
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('scan',choices=SAMPLES)
    p.add_argument('row',type=int)
    p.add_argument('col',type=int)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    print(propose(a.scan,a.row,a.col,a.output))
