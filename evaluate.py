"""Paired evaluation on concealed regions. No fitting to the reference in the solver."""
import csv, json, time, argparse
from pathlib import Path
import numpy as np
from sources import SAMPLES, mesh, getchunk, verify
from threadline import Tensor, normals, interpolate, bridge

def region(row,shape='disk'):
    i,y,x,pos=row
    truth=mesh(i)[y-5:y+6,x-5:x+6].copy()
    a,b=np.mgrid[-5:6,-5:6]
    hole=(a*a+b*b<=9) if shape=='disk' else ((abs(a)<=3)&(abs(b)<=2))
    grid=truth.copy()
    grid[hole]=-1
    ct=getchunk(i,pos)
    origin=np.array(pos[::-1])*256+.5
    return truth,grid,hole,ct,origin

def estimate(grid,hole,ct,origin):
    return {'harmonic':interpolate(grid,hole,'harmonic'),
            'plate':interpolate(grid,hole),
            'threadline':bridge(grid,hole,Tensor(ct,origin))}

def score(row,shape):
    i,y,x,pos=row
    truth,grid,hole,ct,origin=region(row,shape)
    start=time.perf_counter()
    est=estimate(grid,hole,ct,origin)
    data=dict(split='development' if i in 'AB' else 'validation',scan=SAMPLES[i][0],
              row=y,col=x,count=int(hole.sum()))
    n=normals(truth)[hole]
    assert np.all(np.linalg.norm(n,axis=-1)>.99)
    for name,p in est.items():
        assert np.array_equal(p[~hole],truth[~hole]) and np.isfinite(p).all()
        d=p[hole]-truth[hole]
        err=np.abs((d*n).sum(1))
        data[name]=err.mean()
        data[name+'_over4']=int((err>4).sum())
        data[name+'_xyz']=np.linalg.norm(d,axis=1).mean()
    return data

def summarize(rows):
    for group in [*dict.fromkeys(r['scan'] for r in rows),'development','validation']:
        sub=[r for r in rows if group in [r['scan'],r['split']]]
        if not sub: continue
        avg=lambda k:np.mean([r[k] for r in sub])
        print(group,len(sub),*[round(avg(k),3) for k in ('harmonic','plate','threadline')],
              'gain %',round(100*(1-avg('threadline')/avg('plate')),1),
              'wins',sum(r['threadline']<r['plate'] for r in sub),
              'over4',*[sum(r[k+'_over4'] for r in sub) for k in ['plate','threadline']],
              'xyz',*[round(avg(k+'_xyz'),3) for k in ['plate','threadline']],flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--shape',choices=['disk','box'],default='disk')
    args=parser.parse_args()
    sites=json.loads(Path('sites.json').read_text())
    for i in SAMPLES:verify(i)
    out=[score(r,args.shape) for r in sites]
    with open(args.shape+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    summarize(out)
