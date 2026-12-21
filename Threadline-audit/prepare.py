from cross import *
import sparse_chunks
from propose import crop
import struct
from functools import lru_cache
@lru_cache(maxsize=4)
def grid(i,m):return read_grid(ROOT/'survey'/i/m)
def get(r):
 i,m,y,x,_,ref,_,_=r
 full=grid(i,m);box,h=locate(full,y,x)
 g=full[box].astype(float)
 assert int(h.sum())==r[4]
 return g,h,interpolate(g,h)
def records(ids='BJD'):
 out={}
 for i in ids:
  for r in json.loads(Path(i+'-matches.json').read_text()):
   if r[4]<9:continue
   key=tuple(r[:4])
   if key not in out or r[6]<out[key][6]:out[key]=r
 return list(out.values())
if __name__=='__main__':
 rows=records(sys.argv[1] if len(sys.argv)>1 else 'BJD')
 print('cases',len(rows))
 with open('real.bin','wb') as f:
  for r in rows:
   g,h,p=get(r)
   f.write(struct.pack('<ii',*h.shape)); f.write(g.astype('<f4').tobytes())
 for r in rows:
  g,h,p=get(r)
  try:
   verify(r[0]);ct,org=crop(r[0],p,h); print(r[:5],ct.shape)
  except Exception as e: print('error',r[:5],str(e)[:120])
