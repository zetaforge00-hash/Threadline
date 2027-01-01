"""Post-ranking reference diagnostics. Integrate nearest-neighbor ID comparisons over one voxel."""
import numpy as np

def weights(tab,corners):
    # For an XYZ point p, rounding p + U where U is uniform in [-.5,.5]^3
    # selects floor(p)+1 on each axis with probability frac(p).
    pos=tab[:,:6].reshape(-1,2,3)
    frac=pos-np.floor(pos)
    a,b=corners[:,0],corners[:,1]
    # For a common shift, split each axis at both rounding transitions.
    # Each axis yields lower/lower, one upper, or upper/upper.
    out=np.zeros((len(tab),2,3))
    low=frac.min(1);high=frac.max(1);mid=high-low
    common=np.stack([1-high,mid,low],axis=2)
    prefer=frac[:,0]>frac[:,1]
    row=np.arange(len(tab))
    for i in range(3):
        for j in range(3):
            for k in range(3):
                p=np.array([i,j,k])
                shift=(p==1)
                ia=((p==2)|(shift&prefer))@np.array([1,2,4])
                ib=((p==2)|(shift&~prefer))@np.array([1,2,4])
                va=a[row,ia];vb=b[row,ib]
                group=np.where((va>0)&(vb>0),(va!=vb).astype(int),2)
                out[row,0,group]+=common[:,0,i]*common[:,1,j]*common[:,2,k]
    # Independent location error gives a different distribution.
    bits=(np.arange(8)[:,None]>>np.arange(3))&1
    prob=np.where(bits,frac[:,:,None,:],1-frac[:,:,None,:]).prod(-1)
    for i in range(8):
        for j in range(8):
            group=np.where((a[:,i]>0)&(b[:,j]>0),(a[:,i]!=b[:,j]).astype(int),2)
            out[row,1,group]+=prob[:,0,i]*prob[:,1,j]
    np.testing.assert_allclose(out.sum(2),1,atol=1e-10)
    return out
