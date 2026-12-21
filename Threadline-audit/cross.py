"""Find naturally missing components with a separately stored surface spanning the same rim."""
from survey import *
from scipy.spatial import cKDTree
from threadline import interpolate,normals
import sys
def components(g):
 lab,n=nd.label((g==-1).all(2),np.ones((3,3)))
 for k,b in enumerate(nd.find_objects(lab),1):
  idx=np.argwhere(lab[b]==k)
  if not 1<=len(idx)<=160:continue
  y,x=idx[0]+[s.start for s in b]
  if any(t.start<2 or t.stop+2>d for t,d in zip(b,lab.shape)):continue
  box=tuple(slice(t.start-2,t.stop+2) for t in b)
  h=lab[box]==k
  if (g[box][~h]>0).all():yield int(y),int(x),g[box].astype(float),h
class Surface:
 def __init__(self,d):
  self.d=d
  self.g=g=read_grid(d)
  self.idx=np.argwhere((g>0).all(-1))
  self.tree=cKDTree(g[tuple(self.idx.T)])
 def offsets(self,points,axes):
  # Cast along local source normals through both triangles of each nearby cell.
  idx=self.tree.query_ball_point(points,40)
  counts=np.array(list(map(len,idx)))
  if not counts.all():return None
  src=np.repeat(np.arange(len(points)),counts)
  r,c=self.idx[np.concatenate(idx).astype(int)].T
  out=np.full(len(points),np.inf)
  for x,y in [(1,0),(0,1)]:
   ok=(r<len(self.g)-1)&(c<self.g.shape[1]-1)
   a,b=r[ok],c[ok]; j=src[ok]
   t=self.g[a,b].astype(float); u=self.g[a+x,b+y]; v=self.g[a+1,b+1]
   valid=(np.minimum(np.minimum(t,u),v)>0).all(1)
   e=u-t; f=v-t; n=np.cross(e,f); dot=lambda a,b:(a*b).sum(1)
   den=dot(n,axes[j])
   valid &= (abs(den)>.8*np.linalg.norm(n,axis=1)) & (np.linalg.norm(f,axis=1)<60)
   with np.errstate(divide='ignore',invalid='ignore'):
    dist=dot(n,t-points[j])/den
    rel=points[j]+dist[:,None]*axes[j]-t
    s=dot(np.cross(rel,f),n)/dot(n,n);w=dot(np.cross(e,rel),n)/dot(n,n)
   valid &= (s>=-1e-6)&(w>=-1e-6)&(s+w<=1.000001)
   # retain nearest signed crossing in the event of multiple layers
   a=np.where(valid)[0]
   if not len(a):continue
   order=a[np.argsort(abs(dist[a]))]
   _,ix=np.unique(j[order],return_index=True)
   choice=order[ix]
   use=choice[abs(dist[choice])<abs(out[j[choice]])]
   out[j[use]]=dist[use]
  return out
def scan(i):
 srcs=[Surface(d) for d in sorted((ROOT/'survey'/i).iterdir()) if (d/'z.tif').exists() and 'copy' not in d.name]
 rows=[];cases=[]
 for src in srcs:
  for y,x,g,h in components(src.g):
   rim=nd.binary_dilation(h,np.ones((3,3)))&~h
   mark=[i,src.d.name,y,x,int(h.sum())];cases.append(mark)
   for ref in srcs:
    if src is ref:continue
    dis=ref.tree.query(g[rim])[0]
    if dis.max()>26 or np.median(dis)<.1:continue
    p=interpolate(g,h);n=normals(p)
    ring=ref.offsets(p[rim],n[rim])
    if ring is None or not np.isfinite(ring).all():continue
    q90=float(np.quantile(abs(ring),.9))
    if q90>5 or max(abs(ring))>10:continue
    delta=ref.offsets(p[h],n[h])
    if delta is None or not np.isfinite(delta).all():continue
    rows.append([*mark,ref.d.name,q90,float(max(abs(delta)))])
 print(i,len(srcs),len(cases),len(rows),'matches',flush=True)
 Path(i+'-matches.json').write_text(json.dumps(rows,indent=1))
 Path(i+'-census.json').write_text(json.dumps(cases))
if __name__=='__main__':
 for i in sys.argv[1:]:scan(i)
