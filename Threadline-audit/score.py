"""Real mesh gaps. Compare against separate traces, never treat them as physical truth."""
import csv,inspect
from prepare import *
from threadline import bridge,Tensor
assert inspect.signature(bridge).parameters['weight'].default==1.
@lru_cache(maxsize=4)
def reference(i,m):
 return Surface(ROOT/'survey'/i/m)
def evaluate_guard(p,t,h):
 lengths=np.hstack([np.linalg.norm(np.diff(t,axis=a),axis=2)[np.diff(h.astype(int),axis=a)!=0] for a in (0,1)])
 return bool(np.isfinite(t).all() and np.linalg.norm((t-p)[h],axis=1).max()<9.99 and lengths.min()>=8 and lengths.max()<=34 and (normals(p)*normals(t)).sum(2)[h].min()>=.7)
def read_native(f,g,h):
 count,=struct.unpack('<i',f.read(4))
 v=np.frombuffer(f.read(4*g.size),dtype='<f4').reshape(g.shape).astype(float)
 assert count==h.sum() and np.array_equal(v[~h],g[~h]) and np.isfinite(v).all() and (v[h]>0).all()
 return v
def predict(r,f):
 i,m,y,x,size,ref,q,maxdelta=r
 g,h,p=get(r)
 v=read_native(f,g,h)
 ct,org=crop(i,p,h)
 t=bridge(g,h,Tensor(ct,org))
 assert np.array_equal(t[~h],g[~h])
 return g,h,p,v,t,ct,org
def run():
 out=[];allrefs=[]
 with open('filled.bin','rb') as f:
  for k,r in enumerate(records(),1):
   i,m,y,x,size,ref,q,maxdelta=r
   g,h,p,v,t,ct,org=predict(r,f)
   n=normals(p)[h]
   shift=lambda a:((a[h]-p[h])*n).sum(1)
   dv=shift(v);dt=shift(t)
   item=dict(case=k,scroll=SAMPLES[i][0],source=m,row=y,col=x,size=size,reference=ref,rim_p90=q,passes_guard=evaluate_guard(p,t,h))
   for other in matches[i]:
    if other[:4]!=r[:4]:continue
    dist=reference(i,other[5]).offsets(p[h],n)
    assert abs(max(abs(dist))-other[7])<1e-5
    scores={}
    for name,est in [('native',dv),('plate',0),('threadline',dt)]:
     err=abs(est-dist)
     scores[name]=float(err.mean())
     scores[name+'_over4']=int((err>4).sum())
    allrefs.append(dict(case=k,reference=other[5],rim_p90=other[6],**scores))
    if ref==other[5]:
     item.update(scores)
     # Sensitivity to the native solver's tangential motion. Use the same reference surface.
     near=reference(i,ref).offsets(v[h],n)
     item['native_recast']=float(np.mean(abs(near))) if near is not None and np.isfinite(near).all() else ''
   assert 'threadline' in item
   out.append(item)
   print(k,item['scroll'],item['passes_guard'],*(round(item[c],3) for c in ['native','plate','threadline']),flush=True)
  assert f.read(1)==b''
 for path,data in [('real.csv',out),('all-refs.csv',allrefs)]:
  with open(path,'w',newline='') as f:
   w=csv.DictWriter(f,data[0]);w.writeheader();w.writerows(data)
if __name__=='__main__':
 matches={i:json.loads(Path(i+'-matches.json').read_text()) for i in 'BJD'}
 run()
