import numpy as np
def gradient(loc,points):
    # Compare the edge vector against parallel edges in the warped surface lattice.
    step=points[:,3:6]-points[:,:3];u=loc[:,2]
    allk=np.column_stack([loc[:,:2],u]).astype('i8')
    delta=np.array([[-1,0],[1,0],[0,-1],[0,1],[-1,-1],[1,-1],[-1,1],[1,1]])
    span=int(np.ptp(loc[:,1]))+11
    key=(loc[:,0]*span+loc[:,1])*2+u
    ix=np.argsort(key)
    assert len(np.unique(key))==len(key)
    lookup=key[:,None]+2*(span*delta[:,0]+delta[:,1])[None]
    ind=ix[np.searchsorted(key[ix],lookup).clip(0,len(key)-1)]
    valid=(key[ind]==lookup)
    result=[]
    for group in [np.where(u[:,None]==1,np.arange(8)<2,(np.arange(8)>=2)&(np.arange(8)<4)),np.where(u[:,None]==0,np.arange(8)<2,(np.arange(8)>=2)&(np.arange(8)<4)),np.ones(8,bool)]:
        mask=group&valid
        dif=(step[ind]-step[:,None])*mask[:,:,None]
        n=mask.sum(1).clip(1)
        dist=np.linalg.norm(dif,axis=2)
        result+=[dist.max(1),dist.sum(1)/n,np.linalg.norm(dif.sum(1)/n[:,None],axis=1)]
    return np.column_stack(result)
