"""Relative priorities, with no absolute location and no ID inputs."""
from scipy.special import log_expit,logsumexp
import numpy as np
from continuity import paths,chain
def inputs(loc,prior,support,logits):
    graph=paths(loc)
    t=chain(graph,prior)
    d=logits[:,2]-logits[:,1]
    m=logsumexp(logits[:,1:3],axis=1)-logits[:,0]
    return dict(network=d,refined=chain(graph,d),prior=t,fused=(t+chain(graph,d))*.5,raw=(t+d)*.5,context=m,tree=support,blend=(support+m)*.5)
def combine(x,method):
    a,b,c=method.split('/')
    return x[a]+float(c)*log_expit(x[b])
def order(score):return np.argsort(np.argsort(-score,kind='stable'))+1
def adjacent(loc,score):
    """Use the most suspicious distinct incident link, or self if isolated."""
    direction=loc[:,2]
    a=np.r_[loc[:,:2],loc[:,:2]+np.c_[1-direction,direction]]
    _,u=np.unique(a,axis=0,return_inverse=True)
    ix=u.reshape(2,-1).T
    first=np.full(u.max()+1,-np.inf)
    np.maximum.at(first,u,np.tile(score,2))
    ties=np.bincount(u,weights=(np.tile(score,2)==first[u]))
    second=np.full_like(first,-np.inf)
    for j in range(2):
        use=score<first[ix[:,j]]
        np.maximum.at(second,ix[use,j],score[use])
    alt=np.where((first[ix]>score[:,None])|(ties[ix]>1),first[ix],second[ix]).max(1)
    return .7*score+.3*np.where(np.isfinite(alt),alt,score)
def priority(loc,prior,support):
    score=chain(paths(loc),prior)+log_expit(support)
    return adjacent(loc,score)
