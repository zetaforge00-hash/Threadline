"""Export CT measurements and chart coordinates for local inspection."""
from evaluate import region,estimate
from threadline import normals
from pathlib import Path
from scipy import ndimage as nd
import numpy as np, json, csv, base64, io
from PIL import Image

def raster(a):
    lo,hi=np.percentile(a,[1,99])
    b=np.clip((a.astype(float)-lo)*255/max(hi-lo,1),0,255).astype('u1')
    f=io.BytesIO()
    Image.fromarray(b).save(f,format='PNG')
    return base64.b64encode(f.getvalue()).decode('ascii')

def xy_intersection(g,z,org):
    pts=(g-org)/2
    lines=[]
    for t in [np.stack((pts[:-1,:-1],pts[1:,:-1],pts[1:,1:]),axis=2),
              np.stack((pts[:-1,:-1],pts[:-1,1:],pts[1:,1:]),axis=2)]:
        for tri in t.reshape(-1,3,3):
            hits=[]
            for a,b in zip(tri,tri[[1,2,0]]):
                if (a[2]<z)!=(b[2]<z):
                    hits.append((a+(b-a)*((z-a[2])/(b[2]-a[2])))[:2]+.5)
            if len(hits)==2:lines.append('M%.3f %.3fL%.3f %.3f'%tuple(np.ravel(hits)))
    return ''.join(lines)

def detail(row,d,m):
    t,g,h,ct,org=region(row)
    models=estimate(g,h,ct,org)
    z=int(round(((t[5,5]-org)/2)[2]))
    ns=normals(t)[h]
    obj={'id':row[0],'name':d['scan'],'split':d['split'],'y':row[1],'x':row[2],
        'xy':raster(ct[z]),'z':float(org[2]+2*z),'chunk':row[3],
        'geometry':float(m['geometry']),'methods':{}}
    for k,a in {**models,'trace':t}.items():
        err=np.abs(((a[h]-t[h])*ns).sum(1))
        if k!='trace':assert abs(float(err.mean())-float(d[k]))<.00001
        q=np.mgrid[1:9:129j,1:9:129j]
        coords=np.stack([nd.map_coordinates(axis,q,order=1) for axis in np.moveaxis(a,-1,0)],-1)
        sample=nd.map_coordinates(ct,((coords-org)/2).transpose(2,0,1)[::-1],order=1,mode='nearest',output=float)
        obj['methods'][k]=dict(path=xy_intersection(a,z,org),texture=raster(sample),
            norm=float(err.mean()),errors=err.round(3).tolist())
    return obj

if __name__=='__main__':
    records=json.loads(Path('sites.json').read_text())
    a=list(csv.DictReader(open('disk.csv')))
    b=list(csv.DictReader(open('geometry.csv')))
    assert len(a)==len(b)==len(records)
    items=[]
    for r,d,m in zip(records,a,b):
        assert (str(r[1]),str(r[2]))==(d['row'],d['col'])==(m['row'],m['col']) and m['id']==r[0]
        items.append(detail(r,d,m))
    Path('evidence.json').write_text(json.dumps(items,separators=(',',':')))
    print('Recalculated',len(items),'sites')
