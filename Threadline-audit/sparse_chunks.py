"""Read only three known missing chunks as Zarr fill. Keep separate from downloaded data."""
import propose
from sources import *
missing=[(25,7,x) for x in (7,8,9)]
def sparse_chunk(i,pos):
 if i=='D' and tuple(pos) in missing:
  key=volume(i)+'/'.join(map(str,pos))
  if (ROOT/'chunks'/key).exists():return getchunk(i,pos)
  meta=json.loads((ROOT/'chunks'/volume(i)/'.zarray').read_text())
  if meta['fill_value']!=0 or meta['zarr_format']!=2:raise ValueError('Unexpected fill metadata')
  r=requests.get(BASE+key,timeout=40)
  if r.status_code==404 and b'NoSuchKey' in r.content:
   return np.zeros((128,128,128),dtype='u1')
  r.raise_for_status()
 return getchunk(i,pos)
propose.getchunk=sparse_chunk
