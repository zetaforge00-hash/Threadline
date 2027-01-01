"""Contour. Inspect unusually curved, well-supported links alongside local changes in Relay score."""
import numpy as np
from scipy.special import log_expit
from scipy.sparse import csr_matrix

def components(tab,mesh,relay,pred):
    n=len(tab)
    if n==0 or tab.shape!=(n,9) or mesh.shape!=(n,) or relay.shape!=(n,) or pred.shape!=(n,3,2):
        raise ValueError("Expected tab[N,9], mesh[N], relay[N] and pred[N,3,2]")
    if any(not np.isfinite(t).all() for t in (tab,mesh,relay,pred)):raise ValueError("Nonfinite value")
    r,c,h=tab[:,6:].T.astype('i8')
    if h.min()<0 or h.max()>1 or min(r.min(),c.min())<0 or not np.array_equal(tab[:,6:],np.c_[r,c,h]):raise ValueError("Invalid grid")
    _,m=np.unique(mesh,return_inverse=True)
    l=tab[:,3:6]-tab[:,:3]
    dx=np.linalg.norm(l,axis=1)
    if (dx<=0).any():raise ValueError("Zero-length link")
    loc=np.c_[m,r,c]
    _,i=np.unique(np.vstack([loc,loc+np.c_[h*0,1-h,h]]),axis=0,return_inverse=True)
    E=csr_matrix((np.ones(2*n),(np.tile(np.arange(n),2),i)))
    A=E@E.T;A.setdiag(1)
    deg=np.asarray(A.sum(1)).ravel()[:,None]
    # Predicted geometry is compared only to parallel links on its own mesh.
    stride=c.max()+9
    code=2*((m*(r.max()+9)+r+4)*stride+c+4)+h
    sort=code.argsort()
    if np.any(np.diff(code[sort])==0):raise ValueError("Duplicate grid link")
    look=code[:,None]+2*np.array([stride,-stride,1,-1,stride+1,-stride-1,stride-1,1-stride])
    j=sort[np.searchsorted(code[sort],look).clip(0,n-1)]
    ok=code[j]==look
    avg=(l[j]*ok[:,:,None]).sum(1)/ok.sum(1).clip(1)[:,None]
    avg=np.where(ok.any(1)[:,None],avg,l)
    strain=abs(np.linalg.norm(avg,axis=1)-dx)
    turn=np.linalg.norm(avg-l,axis=1)
    coverage=pred[:,1].min(1)
    x=np.column_stack([relay,turn,coverage])
    y=(A@x)/deg
    relative=x[:,0]-y[:,0]
    for _ in range(2):y=(A@y)/deg
    bend=turn-y[:,1]
    visibility=coverage-y[:,2]
    penalty=log_expit(pred[:,1]).sum(1)-2*strain
    priority=np.maximum(bend,0)*np.maximum(visibility,0)*20/dx*np.exp(penalty)
    return relative,bend,priority

def contour(tab,mesh,relay,pred,span,use=None):
    n=len(tab)
    if use is None:use=np.ones(n,dtype=bool)
    if use.shape!=(n,) or use.dtype!=bool or not use.any():raise ValueError("Need a nonempty eligible subset")
    if span.shape!=(n,) or not np.isfinite(span).all():raise ValueError("Invalid base scores")
    delta,bend,priority=components(tab,mesh,relay,pred)
    b=max(1,round(int(use.sum())*1375/85545))
    top=use&(span>=np.partition(span[use],-b)[-b])
    def standard(x):
        z=x[top]
        return np.clip((x-np.median(z))/max(np.std(z),.1),-2,2)
    regular=span+.025*standard(delta)+.01*standard(bend)
    # Low curvature provides no proposal. Preserve the ordering of negative scores.
    return np.where(priority>=10,np.maximum(regular,priority/14-.25),regular)

