import numpy as np
from scipy.ndimage import map_coordinates
def unit(a):return a/np.linalg.norm(a,axis=-1,keepdims=True).clip(min=1.e-7)
def pixels(ct,origin,xyz):
 pos=(xyz-np.asarray(origin,dtype='f'))/2
 return map_coordinates(ct,np.moveaxis(pos[...,::-1],-1,0),order=1,mode='reflect',output=np.float32)
def axes(ct,origin,a,b):
 u=unit(b-a)
 v=unit(np.cross(u,np.eye(3,dtype='f')[np.argmin(abs(u),axis=1)]))
 w=np.cross(u,v)
 along=a[:,None]+(b-a)[:,None]*np.linspace(0,1,7,dtype='f')[None,:,None]
 center=np.stack([v*0,v*4,-v*4,w*4,-w*4],1)
 delta=np.stack([v*2,-v*2,w*2,-w*2],1)
 loc=along[:,:,None,None,:]+center[:,None,:,None]+delta[:,None,None]
 raw=pixels(ct,origin,loc)
 x=raw[...,0]-raw[...,1];y=raw[...,2]-raw[...,3]
 phi=.5*np.arctan2(2*(x*y).sum((1,2)),(x*x-y*y).sum((1,2)))
 normal=v*np.cos(phi[:,None])+w*np.sin(phi[:,None])
 return normal,np.cross(u,normal)
def batch(ct,origin,a,b):
 a=np.asarray(a,'f');b=np.asarray(b,'f')
 v,w=axes(ct,origin,a,b)
 x=np.arange(-10,11,dtype='f')
 line=(a+b)[:,None]*.5+(b-a)[:,None]*x[None,:,None]*.1
 xyz=line[:,None,None]+(v[:,None]*x[None,:,None]*2)[:,None,:,None]+(w[:,None]*np.array([-4,0,4],dtype='f')[None,:,None])[:,:,None,None]
 valid=np.all((xyz>=origin)&(xyz<=origin+(np.array(ct.shape[::-1])-1)*2),axis=-1)
 return np.rint(pixels(ct,origin,xyz)).astype('u1'),valid.mean((1,2,3)).astype('f')
def sections(ct,origin,p,q):
 origin=np.asarray(origin,dtype='f')
 if ct.dtype!=np.uint8 or ct.ndim!=3 or origin.shape!=(3,):raise ValueError('Expected uint8 ZYX scan and XYZ origin')
 if p.shape!=q.shape or p.ndim!=2 or p.shape[1]!=3 or not len(p):raise ValueError('Expected matching N x 3 links')
 for pts in [p,q]:
  if not np.isfinite(pts).all() or (pts<origin).any() or (pts>origin+2*(np.array(ct.shape[::-1])-1)).any():raise ValueError('Endpoint outside CT')
 if np.any(np.linalg.norm(p-q,axis=1)<.1):raise ValueError('Degenerate edge')
 return tuple(np.concatenate(g) for g in zip(*(batch(ct,origin,p[j:j+192],q[j:j+192]) for j in range(0,len(p),192))))
