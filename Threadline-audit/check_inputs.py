from prepare import *
from itertools import product
import hashlib
def inputs():
 for i in 'BJD':
  for d in sorted((ROOT/'survey'/i).iterdir()):
   if (d/'z.tif').exists() and 'copy' not in d.name:
    for f in ['meta.json','x.tif','y.tif','z.tif']:yield d/f
  yield ROOT/'chunks'/volume(i)/'.zarray'
 for r in records():
  i=r[0];g,h,p=get(r)
  points=p[nd.binary_dilation(h)]
  lo=np.floor((points.min(0)-40)/2).astype(int)
  hi=np.ceil((points.max(0)+40)/2).astype(int)+1
  keys=list(product(*(range(l//128,(b-1)//128+1) for l,b in zip(lo[::-1],hi[::-1]))))
  if len(keys)>16 or max(hi-lo)>256:print('outside bounds',r)
  for k in keys:yield ROOT/'chunks'/volume(i)/'/'.join(map(str,k))
if __name__=='__main__':
 files=sorted(set(inputs()))
 missing=[p for p in files if not p.is_file()]
 print('inputs',len(files),'missing',len(missing))
 excluded=[ROOT/'chunks'/volume('D')/('/'.join(map(str,k))) for k in sparse_chunks.missing]
 if missing==excluded:
  for k in sparse_chunks.missing:assert not sparse_chunks.sparse_chunk('D',k).any()
  files=[p for p in files if p not in missing]
  missing=[]
 if not missing:
  Path('inputs.sha256').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(ROOT).as_posix()+'\n' for p in files))
