"""Scan-only path features. Central columns 4 to 20 span the link."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
def features(raw):
    a=raw.astype('f')[:,:,:,4:21]
    out=[]
    def stats(v):
        out.extend([v.min(1),v.mean(1),v.max(1),v.std(1)])
    for image in [a[:,2],a.mean(1),a[:,1:4].max(1)]:
        x=gaussian_filter1d(image,.9,axis=1)
        x=gaussian_filter1d(x,.8,axis=2)
        ends=x[:,10,[0,-1]]
        center=x[:,10];low=ends.min(1);avg=ends.mean(1)
        out.extend([low,avg,center.min(1),low-center.min(1)])
        # Widest path between endpoints with adjacent or straight steps
        # and a separate path that minimizes total cost through weak material.
        width=np.full(x.shape[:2],-1.,dtype='f')
        cost=np.full_like(width,1e7)
        width[:,10]=center[:,0];cost[:,10]=0
        for j in range(1,17):
            w=width.copy();c=cost.copy()
            w[:,1:]=np.maximum(w[:,1:],width[:,:-1]);w[:,:-1]=np.maximum(w[:,:-1],width[:,1:])
            c[:,1:]=np.minimum(c[:,1:],cost[:,:-1]+4);c[:,:-1]=np.minimum(c[:,:-1],cost[:,1:]+4)
            width=np.minimum(w,x[:,:,j])
            cost=c+np.maximum(0,avg[:,None]-x[:,:,j])
        out.extend([width[:,10],low-width[:,10],avg-width[:,10],cost[:,10]/16,width[:,10]-center.min(1)])
        # Compare local paths descending from the two ends.
        left=x[:,:-2];right=x[:,2:];mid=x[:,1:-1]
        mass=np.exp((mid-mid.max(1,keepdims=True))/12-(np.arange(-9,10)[None,:,None]/5)**2)
        m=(np.arange(-9,10)[None,:,None]*mass).sum(1)/mass.sum(1)
        stats(abs(np.diff(m)))
        stats(np.abs(m))
        stats((mid.max(1)-center))
        stats(((mid>left)&(mid>=right)&(mid>center[:,None]-8)).sum(1))
        # Tangent slope from local image gradients, emphasizing visible ridges.
        h=np.gradient(x,axis=2)[:,1:-1];v=(right-left)/2
        w=np.exp(-(np.arange(-9,10)[None,:,None]/5)**2)
        d=(h*h*w).sum(1);e=(v*v*w).sum(1);f=(h*v*w).sum(1)
        slope=-f/(e+60)
        stats(abs(slope))
        out.extend([abs(slope.mean(1)),np.ptp(np.cumsum(slope,1),axis=1)])
        stats((d*e-f*f)/((d+e+1)**2))
        for step in [1,3,6]:
            diff=x[:,4:17,step:]-x[:,4:17,:-step]
            stats(np.sqrt((diff**2).mean(1)))
    return np.column_stack(out).astype('f')
