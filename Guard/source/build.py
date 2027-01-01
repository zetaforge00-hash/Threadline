"""Build a self-contained review page from a TIFXYZ mesh and its matching local level-one Zarr."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from studio import read_grid,LocalVolume,gaps,interpolate,bridge,PatchTensor,passes,b64,png
from guard import decide
from scipy import ndimage as nd

def surface_image(g,ct,org,scale):
    y,x=np.mgrid[0:g.shape[0]-1:1/14,0:g.shape[1]-1:1/14]+1/28
    i,j=y.astype(int),x.astype(int)
    r,s=(y-i)[...,None],(x-j)[...,None]
    q=(g[i,j]*(1-np.maximum(r,s))+g[i+1,j+1]*np.minimum(r,s)
       +g[i+1,j]*np.maximum(r-s,0)+g[i,j+1]*np.maximum(s-r,0))
    return png(scale(nd.map_coordinates(ct,((q-org)/2)[...,::-1].transpose(2,0,1),order=1,output=np.float32)))
def card(key,h,p,t,vol,org,result,anchor,v=None):
    y,x=np.where(h);indices=np.flatnonzero(h)
    lo,hi=np.percentile(vol.ravel()[::9],[1,99.6])
    scale=lambda x:(x.astype(float)-lo)*255/max(hi-lo,1)
    levels=np.unique(np.rint((np.quantile(t[h,2],np.linspace(0,1,9))-org[2])/2).astype(int))
    levels=np.unique(np.clip(np.r_[levels,levels[0]-1,levels[-1]+1],0,len(vol)-1))
    maps=dict(plate=p,original=t)
    if v is not None:maps['vc3d']=v
    flags=result['flags'];ok=result['keep']
    assert np.array_equal(ok,flags==0)
    return dict(key=key,row=anchor[0],col=anchor[1],shape=list(h.shape),origin=org.tolist(),
        grid={k:g.reshape(-1,3).round(4).tolist() for k,g in maps.items()},
        textures={k:surface_image(g,vol,org,scale) for k,g in maps.items()},
        slices=[png(scale(vol[i])) for i in levels],depth=(org[2]+2*levels).tolist(),
        slots=indices.tolist(),flags=flags.tolist(),total=len(indices),n=int(ok.sum()),
        values=t[h][ok].astype('f').tolist(),allowed=bool(ok.any()))
def attach(c,grid):
    width=c['shape'][1];first=c['slots'][0]
    def loc(i):return (c['row']+i//width-first//width)*grid.shape[1]+c['col']+i%width-first%width
    c['indices']=[loc(i) for i,flag in zip(c['slots'],c['flags']) if flag==0]
    assert len(c['indices'])==c['n'] and (grid.reshape(-1,3)[c['indices']]==-1).all()
def render(directory,scan,cards,skips,target):
    grid=read_grid(directory)
    if grid.dtype!=np.float32 or grid.ndim!=3 or grid.shape[2]!=3 or not np.isfinite(grid).all() or not ((grid>0).all(2)|(grid==-1).all(2)).all():
        raise ValueError('Expected measured float32 coordinates and all-minus-one missing triples')
    meta=json.loads((directory/'meta.json').read_text())
    if meta.get('format')!='tifxyz' or not np.allclose(meta['scale'],[.05,.05]) or (directory/'mask.tif').exists():raise ValueError('Need unmasked TIFXYZ at scale 0.05')
    for c in cards:attach(c,grid)
    ident=[(c['indices'],c['values'],c['flags']) for c in cards]
    buf=grid.astype('<f4').tobytes()
    data=dict(scan=scan,segment=directory.name,measured=int((grid>0).all(2).sum()),width=grid.shape[1],height=grid.shape[0],scale=meta['scale'],
        source=b64(buf),sha256=hashlib.sha256(buf).hexdigest(),proposalHash=hashlib.sha256(json.dumps(ident).encode()).hexdigest(),cards=cards,skipped=skips)
    if not cards:raise ValueError('No geometry-qualified proposals. No output was created.')
    path=Path(__file__).resolve().parent
    html=(path/'review.in').read_text(encoding='utf-8-sig').replace('@@EXPORT@@',(path/'export.js').read_text(encoding='utf-8-sig'))
    with target.open('x',encoding='utf8') as f:f.write(html.replace('@@DATA@@',json.dumps(data,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')))
if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('mesh',type=Path);cli.add_argument('volume',type=Path)
    cli.add_argument('target',type=Path);cli.add_argument('--scan',required=True);cli.add_argument('--extra',type=Path)
    args=cli.parse_args()
    volume=LocalVolume(args.volume,args.extra)
    grid=read_grid(args.mesh)
    cards=[];skips=[]
    for number,(box,h) in enumerate(gaps(grid),1):
        y,x=np.argwhere(h)[0]
        anchor=(int(y+box[0].start),int(x+box[1].start))
        g=grid[box].astype(float);p=interpolate(g,h)
        try:
            vol,org=volume.sample(p,h)
            t=bridge(g,h,PatchTensor(vol,org));q=t.astype('f').astype(float)
            if not passes(p,t,h) or not passes(p,q,h):raise ValueError('Geometry rejected')
            result=decide(p,q,h,vol,org)
            cards.append(card('Gap %03d'%number,h,p,q,vol,org,result,anchor))
        except (ValueError,FileNotFoundError) as e:skips.append(dict(row=anchor[0],col=anchor[1],reason=str(e)))
    render(args.mesh,args.scan,cards,skips,args.target)
