import numpy as np
from scipy.ndimage import map_coordinates
def unit(a):return a/np.linalg.norm(a,axis=-1,keepdims=True).clip(min=1.e-7)
def sample(ct,x):
    return map_coordinates(ct,np.moveaxis(x[...,::-1],-1,0),order=1,mode='reflect',output=np.float32)
def basis(ct,a,b):
    u=unit(b-a);v=unit(np.cross(u,np.eye(3,dtype='f')[np.argmin(abs(u),axis=1)]));w=np.cross(u,v)
    pts=a[:,None]+(b-a)[:,None]*np.linspace(0,1,9,dtype='f')[None,:,None]
    center=np.stack([v*0,v*3,-v*3,w*3,-w*3],1)
    delta=np.stack([v*1.7,-v*1.7,w*1.7,-w*1.7],1)
    raw=sample(ct,pts[:,:,None,None]+center[:,None,:,None]+delta[:,None,None])
    x=raw[...,0]-raw[...,1];y=raw[...,2]-raw[...,3]
    phi=.5*np.arctan2(2*(x*y).sum((1,2)),(x*x-y*y).sum((1,2)))
    normal=v*np.cos(phi[:,None])+w*np.sin(phi[:,None])
    return normal,np.cross(u,normal)
def strip(ct,a,b):
    a=a.astype('f');b=b.astype('f')
    v,w=basis(ct,a,b)
    d=np.arange(-12,13,dtype='f')
    line=(a+b)[:,None]*.5+(b-a)[:,None]*d[None,:,None]/16
    xyz=line[:,None,None]+(v[:,None]*d[2:-2][None,:,None])[:,None,:,None]+(w[:,None]*np.arange(-4,5,2,dtype='f')[None,:,None])[:,:,None,None]
    return sample(ct,xyz).round().astype('u1')
def image(ct,a,b):
    return np.vstack([strip(ct,a[j:j+128],b[j:j+128]) for j in range(0,len(a),128)])
