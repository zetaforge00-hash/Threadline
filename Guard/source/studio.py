"""Make an offline, selective TIFXYZ repair workspace from local mesh and scan files."""
import argparse,base64,hashlib,io,json
from itertools import product
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image
from threadline import read_grid, interpolate, normals, bridge, Tensor

def b64(b):
    return base64.b64encode(b).decode('ascii')

def png(arr):
    f=io.BytesIO()
    Image.fromarray(np.clip(arr,0,255).astype('uint8')).save(f,'PNG',compress_level=2)
    return b64(f.getvalue())

class LocalVolume:
    def __init__(self,path,extra=None):
        self.path=Path(path)
        self.extra=Path(extra) if extra else None
        meta=json.loads((self.path/'.zarray').read_text())
        if not (meta['zarr_format']==2 and meta['dtype']=='|u1' and meta['order']=='C'
                and not meta['filters'] and (meta['compressor'] is None or meta['compressor'].get('id')=='blosc') and len(meta['shape'])==3
                and meta['chunks']==[128]*3 and meta.get('dimension_separator','.') in ('.','/')):
            raise ValueError('Expected uncompressed or Blosc uint8 C-order Zarr v2 with 128-cube chunks')
        self.blosc=meta['compressor'] is not None
        self.sep=meta.get('dimension_separator','.')
        self.shape=np.array(meta['shape'])

    def sample(self,p,h):
        pts=p[nd.binary_dilation(h)]
        a=np.floor((pts.min(0)-40)/2).astype(int)[::-1]
        b=np.ceil((pts.max(0)+40)/2).astype(int)[::-1]+1
        if (a<0).any() or (b>self.shape).any() or max(b-a)>512 or np.prod(b-a)>20_000_000:
            raise ValueError('crop bounds')
        keys=list(product(*(range(lo//128,(hi-1)//128+1) for lo,hi in zip(a,b))))
        if len(keys)>32:raise ValueError('crop bounds')
        files=[self.path/self.sep.join(map(str,k)) for k in keys]
        if self.extra is not None:
            files=[f if f.is_file() else self.extra/f.relative_to(self.path) for f in files]
        if not all(f.is_file() for f in files):raise FileNotFoundError('missing CT')
        out=np.empty(tuple(b-a),dtype='uint8')
        for key,f in zip(keys,files):
            if self.blosc:
                from numcodecs.blosc import decompress
                data=f.read_bytes()
                if len(data)<16 or int.from_bytes(data[4:8],'little')!=128**3 or int.from_bytes(data[12:16],'little')!=len(data):
                    raise ValueError('Invalid compressed CT block')
                try:v=np.frombuffer(decompress(data),dtype='uint8').reshape((128,)*3)
                except Exception as exc:raise ValueError('Bad CT block') from exc
            else:
                if f.stat().st_size!=128**3:raise ValueError('truncated CT')
                v=np.fromfile(f,dtype='uint8').reshape((128,)*3)
            start=np.array(key)*128
            lo,hi=np.maximum(start,a),np.minimum(start+128,b)
            box=lambda offset:tuple(slice(x,y) for x,y in zip(lo-offset,hi-offset))
            out[box(a)]=v[box(start)]
        return out,a[::-1]*2+.5

class PatchTensor:
    """Evaluate the original tensor at nearby edge midpoints using bounded CT tiles.

    In level-one voxels the two Gaussian filters have support radii 3 and 9.
    One gradient step and linear sampling require two more, so keep 15 voxels
    of halo. The solver moves at most 5 level-one voxels between calls.
    """
    def __init__(self,ct,org):
        self.ct=ct
        self.org=np.array(org)
        self.tiles=[]
        self.start=None

    def at(self,xyz):
        loc=((xyz-self.org)*.5)[:,::-1]
        shape=np.array(self.ct.shape)
        if (loc<4).any() or (loc>shape-5).any():
            raise ValueError('CT margin too small')
        if self.start is None or self.start.shape!=loc.shape or np.max(abs(loc-self.start))>5.01:
            self.tiles.clear()
            self.start=loc.copy()
            _,groups=np.unique(np.floor(loc/56).astype(int),axis=0,return_inverse=True)
            for key in np.unique(groups):
                idx=np.flatnonzero(groups==key)
                lower=np.floor(loc[idx].min(0)).astype(int)
                upper=np.ceil(loc[idx].max(0)).astype(int)+1
                lo=np.maximum(0,lower-21);hi=np.minimum(shape,upper+21)
                block=self.ct[tuple(map(slice,lo,hi))]
                field=Tensor(block,self.org+2*lo[::-1])
                # Keep only the reachable core, plus the original field's guard.
                left=np.maximum(0,lower-11)-lo
                right=np.minimum(shape,upper+11)-lo
                field.parts=[a[tuple(map(slice,left,right))].copy() for a in field.parts]
                field.origin+=2*left[::-1]
                field.shape=(right-left)[::-1]
                self.tiles.append((idx,field))
        vec=np.empty((len(xyz),3));coh=np.empty(len(xyz))
        for idx,field in self.tiles:vec[idx],coh[idx]=field.at(xyz[idx])
        return vec,coh

def gaps(full,minimum=9):
    # The two-cell rim separates proposals. All candidates use the same original.
    labels,_=nd.label((full==-1).all(2),np.ones((3,3)))
    for k,b in enumerate(nd.find_objects(labels),1):
        if any(t.start<2 or t.stop+2>d for t,d in zip(b,labels.shape)):continue
        box=tuple(slice(t.start-2,t.stop+2) for t in b)
        h=labels[box]==k
        if minimum<=h.sum()<=160 and (full[box][~h]>0).all():
            yield box,h

def passes(p,t,h):
    lengths=np.concatenate([np.linalg.norm(np.diff(t,axis=a),axis=2)[np.diff(h,axis=a)] for a in [0,1]])
    return bool(np.isfinite(t).all() and (t[h]>0).all() and np.linalg.norm((t-p)[h],axis=1).max()<9.99
                and lengths.min()>=8 and lengths.max()<=34 and (normals(p)*normals(t)).sum(2)[h].min()>=.7)

