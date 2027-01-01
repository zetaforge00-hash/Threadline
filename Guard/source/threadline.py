"""Threadline: patch a small enclosed surface gap with CT-derived tangent constraints."""
from pathlib import Path
import numpy as np
from scipy import ndimage as nd, sparse as sp
from scipy.sparse.linalg import spsolve
import tifffile as tf

def read_grid(path):
    return np.stack([tf.imread(Path(path)/(c+'.tif')) for c in 'xyz'],axis=-1)

def unit(x):
    return x/np.maximum(1e-10,np.linalg.norm(x,axis=-1,keepdims=True))

def normals(grid):
    return unit(np.cross(*np.gradient(grid,axis=(0,1))))

def operators(shape):
    iy, ix = [sp.eye(n,format='csr') for n in shape]
    dy, dx = [sp.diags([-1.,1.],[0,1],shape=(n-1,n)) for n in shape]
    dyy, dxx = [sp.diags([1.,-2.,1.],[0,1,2],shape=(n-2,n)) for n in shape]
    edges=sp.vstack([sp.kron(dy,ix),sp.kron(iy,dx)],format='csr')
    bend=sp.vstack([sp.kron(dyy,ix),sp.kron(iy,dxx),np.sqrt(2)*sp.kron(dy,dx)],format='csr')
    return edges,bend

def interpolate(grid,hole,method='plate'):
    """Fit only unknown vertices, with fixed boundary values."""
    edges,bend=operators(hole.shape)
    fixed=grid.astype(float).copy()
    fixed[hole]=0
    mat=edges if method=='harmonic' else bend
    sub=mat[:,hole.ravel()]
    rhs=-sub.T@(mat@fixed.reshape(-1,3))
    fixed[hole]=np.asarray(spsolve((sub.T@sub).tocsc(),rhs)).reshape(-1,3)
    return fixed

class Tensor:
    """Structure tensor field on a cropped z,y,x CT block, in xyz voxel units."""
    def __init__(self,ct,origin,spacing=2,sigma=2.25):
        self.origin=np.array(origin,dtype=float)
        self.spacing=spacing
        a=ct.astype('f')
        grad=np.gradient(nd.gaussian_filter(a,0.7))[::-1]
        self.parts=[nd.gaussian_filter(grad[i]*grad[j],sigma) for i in range(3) for j in range(i+1)]
        self.shape=np.array(ct.shape[::-1])
    def at(self,xyz):
        q=(xyz-self.origin)/self.spacing
        if np.any(q<4) or np.any(q>self.shape-5):
            raise ValueError('CT margin too small')
        a=np.zeros((len(q),3,3))
        for (i,j),v in zip(zip(*np.tril_indices(3)),self.parts):
            a[:,i,j]=a[:,j,i]=nd.map_coordinates(v,q[:,::-1].T,order=1)
        eig,vec=np.linalg.eigh(a)
        return vec[:,:,2],(eig[:,2]-eig[:,1])/(eig[:,2]+1e-7)

def bridge(grid,hole,field,weight=1.,rounds=2,cap=10.):
    """Enforce CT tangency across edges; keep all observed vertices fixed."""
    base=interpolate(grid,hole)
    current=base.copy()
    edges,bend=operators(hole.shape)
    mask=hole.ravel()
    edges=edges[edges[:,mask].getnnz(axis=1)>0]
    halfway=abs(edges)*0.5
    n=normals(base).reshape(-1,3)
    b=bend[:,mask]
    reg=sp.csr_matrix((mask.sum(),mask.sum()))
    for k in range(3):
        bk=b.multiply(n[mask,k])
        reg=reg+bk.T@bk
    for _ in range(rounds):
        mid=halfway@current.reshape(-1,3)
        axis,coh=field.at(mid)
        reference=unit(halfway@n)
        agree=np.abs((reference*axis).sum(1))
        w=coh*np.clip((agree-0.55)/0.4,0.,1.)
        # Linear constraint: each edge should be orthogonal to the local sheet normal.
        e=edges[:,mask]
        jac=sum(e.multiply(n[mask,k]).multiply(axis[:,k,None]) for k in range(3)).tocsr()
        rhs=-np.sum(axis*(edges@base.reshape(-1,3)),axis=1)
        jtw=jac.T@sp.diags(weight*w*w)
        delta=spsolve((reg+sp.eye(mask.sum())*0.015+jtw@jac).tocsc(),jtw@rhs)
        current[hole]=base[hole]+n[mask]*np.clip(delta,-cap,cap)[:,None]
    return current

