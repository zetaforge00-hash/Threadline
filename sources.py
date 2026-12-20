"""Download only the selected public meshes and uncompressed level-one CT chunks."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import os
import numpy as np
import requests
from scipy import ndimage as nd
from threadline import read_grid

BASE = 'https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/'
ROOT = Path(os.environ.get('THREADLINE_CACHE','cache'))
SAMPLES = {
 'A':('PHerc0139','20260115000000-w044_2026011522','20250728140407','9.362','113'),
 'B':('PHerc0814','20250925161630-auto_grown_20250925161630635','20250804134230','9.362','113'),
 'D':('PHerc0500P2','20250611132918-z_dbg_gen_00302_inp_hr','20250820143440','9.362','113'),
 'E':('PHerc0211','20261028201525-crop1711-lines123-v9','20250821151803','9.362','113'),
 'H':('PHerc0841','20260220214732-auto_grown_20260220144552896','20250821151531','9.366','113'),
 'I':('PHerc0343','20261007213123-concat_w047-w048_R5B2_z9500-11000','20250521140437','8.640','116'),
 'J':('PHerc0009B','20250919064353-auto_grown_20250918234353791','20250521125136','8.640','116')}

def fetch(key,path):
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        for attempt in range(3):
            try:
                r=requests.get(BASE+key,timeout=40)
                r.raise_for_status()
                temp=path.with_suffix(path.suffix+'.part')
                temp.write_bytes(r.content)
                temp.replace(path)
                break
            except requests.RequestException:
                if attempt==2: raise
    return path

def mesh(i):
    s,m,v,u,_=SAMPLES[i]
    folder=ROOT/'data'/i
    prefix=f'{s}/segments/{m}/mesh/{m[:14]}-on-{v}-{u.rstrip("0")}um.tifxyz/'
    for f in ('meta.json','x.tif','y.tif','z.tif'):
        fetch(prefix+f,folder/f)
    return read_grid(folder).astype(float)

def volume(i):
    s,_,v,u,e=SAMPLES[i]
    return f'{s}/volumes/{v}-{u}um-1.2m-{e}keV-masked.zarr/1/'

def verify(i):
    key=volume(i)+'.zarray'
    a=json.loads(fetch(key,ROOT/'chunks'/key).read_text())
    if not (a['chunks']==[128]*3 and a['dtype']=='|u1' and a['compressor'] is None
            and a['dimension_separator']=='/' and a['order']=='C' and not a['filters']):
        raise ValueError(f'Unsupported Zarr metadata for {i}')

def getchunk(i,pos):
    key=volume(i)+'/'.join(map(str,pos))
    return np.fromfile(fetch(key,ROOT/'chunks'/key),dtype='u1').reshape(128,128,128)

def records(i,n=12):
    a=mesh(i)
    y,x=np.where(nd.minimum_filter((a>0).all(-1),size=11,mode='constant'))
    b=a[y,x]
    d=np.abs(b%256-128).max(axis=1)
    rng=np.random.default_rng(20261+ord(i))
    taken=[]
    for k in rng.permutation(np.where(d<38)[0]):
        if any(np.linalg.norm(b[k]-pt)<410 for pt in taken): continue
        taken.append(b[k])
        yield i,int(y[k]),int(x[k]),(b[k,::-1]//256).astype(int).tolist()
        if len(taken)>=n: break

def prepare(i):
    verify(i)
    rows=list(records(i))
    print(i,len(rows),'patches',flush=True)
    for _,_,_,pos in rows: getchunk(i,pos)
    return rows

if __name__=='__main__':
    with ThreadPoolExecutor(4) as pool:
        rows=[r for group in pool.map(prepare,SAMPLES) for r in group]
    Path('sites.json').write_text(json.dumps(rows,indent=1))
