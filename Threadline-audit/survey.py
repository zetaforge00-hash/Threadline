import xml.etree.ElementTree as et
from sources import *
from propose import locate
def survey(i):
 s,m,v,u,_=SAMPLES[i]
 q=s+'/segments/'
 r=requests.get(BASE,params={'list-type':2,'delimiter':'/','prefix':q},timeout=20)
 r.raise_for_status()
 return [(i,j.text[len(q):-1]) for j in et.fromstring(r.content).findall('.//{*}CommonPrefixes/{*}Prefix') if j.text[len(q)].isdigit()]
def path(i,m):
 s,_,v,u,_=SAMPLES[i]
 return f'{s}/segments/{m}/mesh/{m[:14]}-on-{v}-{u.rstrip("0")}um.tifxyz/'
def grab(pair):
 i,m=pair
 dest=ROOT/'survey'/i/m
 try:
  for f in ['meta.json','x.tif','y.tif','z.tif']:fetch(path(i,m)+f,dest/f)
  g=read_grid(dest)
  print(i,m,g.shape[:2],len(list(holes(g))),flush=True)
 except Exception as e:print('error',m,str(e)[:70])
def holes(g):
 lab,n=nd.label((g==-1).all(2),np.ones((3,3)))
 for k,b in enumerate(nd.find_objects(lab),1):
  idx=np.argwhere(lab[b]==k)
  if 1<=len(idx)<=160:
   y,x=idx[0]+[s.start for s in b]
   try:box,h=locate(g,y,x)
   except ValueError:continue
   yield int(y),int(x),g[box].astype(float),h
if __name__=='__main__':
 with ThreadPoolExecutor(5) as p:
  rows=sum(p.map(survey,'BJD'),[])
  list(p.map(grab,rows))
