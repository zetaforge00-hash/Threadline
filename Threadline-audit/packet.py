"""Generate a standalone, method-blinded review. Never send the answer key with the review."""
from score import *
from inspect_gap import cuts
from PIL import Image
import io,base64,random
def selected():
 rows=records()
 return [j for i in 'BJD' for a in [.25,.5,.9] for ids in [sorted([k for k,r in enumerate(rows) if r[0]==i],key=lambda k:rows[k][4])] for j in [ids[round((len(ids)-1)*a)]]]
def png(a):
 buf=io.BytesIO()
 Image.fromarray(np.uint8(np.clip(a,0,255))).save(buf,'PNG')
 return base64.b64encode(buf.getvalue()).decode()
def make(k,r,data,order):
 g,h,p,v,t,ct,org=data
 alts=dict(native=v,threadline=t,plate=p)
 methods=[alts[m] for m in order]
 mid=p[h].mean(0)
 lo,hi=np.percentile(ct,[1,99.6])
 norm=lambda a:(a.astype(float)-lo)*255/max(hi-lo,1)
 def uv(a):
  # Subdivide each quad along the same diagonal as the XY overlays.
  rows,cols=h.shape
  u,w=np.mgrid[0:rows-1:.1,0:cols-1:.1]
  y,x=u.astype(int),w.astype(int)
  r=(u-y)[...,None];s=(w-x)[...,None]
  q=a[y,x]*(1-np.maximum(r,s))+a[y+1,x+1]*np.minimum(r,s)+a[y+1,x]*np.maximum(r-s,0)+a[y,x+1]*np.maximum(s-r,0)
  vals=nd.map_coordinates(ct,np.moveaxis(((q-org)*.5)[...,::-1],-1,0),order=1,mode='nearest')
  return png(norm(vals))
 def overlay(a,z):
  return [[*np.round((line-org[:2])/2,3).flatten().tolist(),int(miss)] for line,miss in cuts(a,h,z)]
 rng=(p[h,2]-org[2])/2
 levels=np.unique(np.round(np.linspace(max(0,rng.min()-3),min(len(ct)-1,rng.max()+3),17)).astype(int))
 frames=[]
 for z in levels:
  zz=float(org[2]+z*2)
  frames.append(dict(z=zz,img=png(norm(ct[z])),lines=[overlay(a,zz) for a in methods]))
 return dict(id=k,scan=SAMPLES[r[0]][0],n=int(h.sum()),xy=np.round(mid[:2]).astype(int).tolist(),frames=frames,uv=[uv(a) for a in methods],mask=png(h*255))
def build():
 rows=records()
 ids=selected()
 cards=[];key={}
 rng=random.SystemRandom()
 with open('filled.bin','rb') as f:
  for j,r in enumerate(rows):
   if j not in ids:
    g,h,p=get(r)
    read_native(f,g,h);continue
   data=predict(r,f)
   order=['plate','native','threadline'];rng.shuffle(order)
   cards.append(make(j+1,r,data,order));key[str(j+1)]=order
 rng.shuffle(cards)
 serial=json.dumps(cards,separators=(',',':'))
 import hashlib
 code=hashlib.sha256(serial.encode()).hexdigest()[:12]
 keyfile=ROOT/('private-key-'+code+'.json')
 keyfile.write_text(json.dumps(key))
 html=Path('template.html').read_text(encoding='utf8').replace('__CARDS__',serial).replace('__CODE__',code)
 Path('Blind-review.html').write_text(html,encoding='utf8')
 print(code,len(html),ids)
if __name__=='__main__':build()
