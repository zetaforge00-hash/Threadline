"""Exchange masked patches with the upstream C++ solver. Run prepare, pipe, then score."""
import argparse, struct, json, csv
from pathlib import Path
import numpy as np
from stress import get_grid
from evaluate import region
from threadline import normals

def cases():
    for label,filename in [('disk','sites.json'),('stress','stress-sites.json')]:
        for r in json.loads(Path(filename).read_text()):
            t,g,h=get_grid(r) if label=='stress' else region(r)[:3]
            yield label, r, t, g, h

def prepare(path):
    with path.open('xb') as f:
        for _,_,_,g,_ in cases():
            f.write(struct.pack('<ii',*g.shape[:2]))
            f.write(g.astype('<f4').tobytes())

def score(path):
    out=[]
    with path.open('rb') as f:
        for label,r,t,g,h in cases():
            count,=struct.unpack('<i',f.read(4))
            assert count==int(h.sum())
            p=np.frombuffer(f.read(4*g.size),dtype='<f4').reshape(g.shape)
            assert np.isfinite(p).all() and np.array_equal(p[~h],g[~h]) and (p[h]>0).all()
            err=np.abs(((p[h]-t[h])*normals(t)[h]).sum(1))
            out.append([label,*r[:3],count,float(err.mean()),int((err>4).sum()),float(np.linalg.norm(p[h]-t[h],axis=1).mean())])
        assert f.read(1)==b''
    with open('native.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['mask','id','row','col','vertices','native','native_over4','native_xyz']);w.writerows(out)
    for label in ['disk','stress']:
        sub=[row for row in out if row[0]==label and row[1] not in 'AB']
        print(label,len(sub),np.mean([s[5] for s in sub]),sum(s[6] for s in sub))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=['prepare','score'])
    parser.add_argument('path',type=Path)
    args=parser.parse_args()
    (prepare if args.command=='prepare' else score)(args.path)
