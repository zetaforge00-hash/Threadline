"""Shared local contrasts at candidate links. All inputs come from CT or the proposed grid."""
import numpy as np
from scipy.special import log_expit
from scipy.sparse import csr_matrix

def line_graph(tab,mesh):
    loc=tab[:,6:9].astype(np.int64)
    h=loc[:,2]
    if not np.array_equal(tab[:,6:9],loc) or h.min()<0 or h.max()>1:raise ValueError('Invalid grid')
    loc=np.column_stack([mesh,loc[:,:2]])
    v=np.vstack([loc,loc+np.c_[h*0,1-h,h]])
    _,ix=np.unique(v,axis=0,return_inverse=True)
    ids=ix.reshape(2,-1).T
    e=csr_matrix((np.ones(len(ix)),(np.tile(np.arange(len(tab)),2),ix)))
    graph=e@e.T
    graph.setdiag(0);graph.eliminate_zeros()
    return ids,graph

def sides(ids,x):
    count=np.bincount(ids.ravel())
    # Exclude the tested link from its own context.
    table=np.full((len(count),count.max()),-1,int)
    sort=ids.ravel().argsort(kind='stable')
    table[ids.ravel()[sort],np.arange(len(sort))-np.repeat(np.cumsum(count)-count,count)]=sort//2
    other=table[ids];ok=(other>=0)&(other!=np.arange(len(x))[:,None,None])
    z=x[other]
    mean=np.where(ok,z,0).sum(2)/ok.sum(2).clip(1)
    big=np.where(ok,z,-np.inf).max(2)
    small=np.where(ok,z,np.inf).min(2)
    return [np.where(ok.any(2),k,x[:,None]) for k in [mean,big,small]]

def features(tab,mesh,p,s,logit,support,cross,raw,dip,pred):
    ids,graph=line_graph(tab,mesh)
    avg,big,small=sides(ids,p)
    v=log_expit(pred[:,1]).sum(1)
    a=pred[:,2].max(1)
    lift=a+2.25+v
    context=.15*(big.max(1)-p).clip(-2,2)
    r=p+np.maximum(context,lift)
    # CT evidence and its contrast with a local background
    lo,hi,mean,mn,mx,std,spread=raw.T
    valley=(lo-mean-spread)/20
    drop=(lo-mn)/25
    evidence=np.c_[p,logit,support,cross,dip/25,lo/25,spread/25,std/25,valley,drop]
    degree=np.asarray(graph.sum(1)).ravel()[:,None]
    z=evidence
    out=dict(p=p,s=s,r=r,context=context,lift=lift)
    for step in range(1,6):
        z=(graph@z+z)/(degree+1)
        if step in [1,3,5]:
            for j,name in enumerate(['order','prior','cov','cross','path','lo','spread','std','valley','drop']):
                out[name+str(step)]=z[:,j]
                out[name+'dev'+str(step)]=evidence[:,j]-z[:,j]
    for j,name in enumerate(['order','prior','cov','cross','path','lo','spread','std','valley','drop']):
        out[name]=evidence[:,j]
        m,b,t=sides(ids,evidence[:,j])
        out[name+'max']=b.max(1)
        out[name+'pool']=m.max(1)
        out[name+'both']=b.min(1)
        out[name+'gap']=abs(m[:,0]-m[:,1])
        out[name+'min']=t.min(1)
        out[name+'range']=np.ptp(np.column_stack([t,b]),axis=1)
    out.update(visible=v,incident=a,boundary=pred[:,0].max(1),exposure=log_expit(support),length=np.linalg.norm(tab[:,3:6]-tab[:,:3],axis=1)-20,
               lattice=np.linalg.norm(np.round(tab[:,:6])-tab[:,:6],axis=1))
    return out
