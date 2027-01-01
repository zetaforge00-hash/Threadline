import numpy as np
from context import line_graph
from scipy.special import log_expit

def stars(tab,mesh,dip,support,pred,logit):
    ids,_=line_graph(tab,mesh)
    order=ids.ravel().argsort(kind='stable')
    count=np.bincount(ids.ravel())
    ix=np.full((len(count),4),-1,int)
    ix[ids.ravel()[order],np.arange(len(order))-np.repeat(count.cumsum()-count,count)]=order//2
    def top(v):
        x=np.sort(np.where(ix>=0,v[ix],-30),axis=1)
        return x[:,::-1]
    visible=log_expit(pred[:,1]).sum(1)
    cov=support
    d=dip/25.+log_expit(support)+visible
    t=top(d);b=top(cov)
    pair=t[:,0]+t[:,1]
    spread=t[:,1]+.25*t[:,0]
    high=top(dip/25+visible)[:,0]
    inc=pred[:,2].max(1)+2.25+visible
    lift=top(inc)
    prior=top(logit+visible)
    m=dict()
    for key,x in [('pair',pair),('weak',spread)]:
        for l in [2,3]:
            m[key+str(l)]=(x+log_expit(b[:,l-1]))[ids].max(1)+visible+log_expit(cov)
            m[key+'s'+str(l)]=(x+b[:,l-1]/3)[ids].max(1)+visible+log_expit(cov)
            m[key+'t'+str(l)]=(x+np.minimum(0,b[:,l-1]-3))[ids].max(1)+visible+log_expit(cov)
    # Confirm endpoint alerts across more than one link.
    m['double']=(lift[:,1]+.5*high)[ids].max(1)+inc
    m['triple']=(lift[:,2]+.5*high)[ids].max(1)+inc
    m['shared']=(lift[:,1]+.5*prior[:,0])[ids].max(1)+inc
    m['strong']=(lift[:,2]+.5*prior[:,0])[ids].max(1)+inc
    m['joining']=(lift[:,1]+high)[ids].max(1)+inc
    return m
if __name__=='__main__':
 from cache import load
 from analyze import data,order
 for k in ['main','transfer','other','cal']:
    a=load(k);f=stars(**{key:a[key] for key in ['tab','mesh','dip','support','pred','logit']})
    np.savez(k+'-star.npz',**{name:v[a['use']] for name,v in f.items()})
    if k=='main':
        r=data(k);h=r['hard'];miss=h[order(r['r'])[h]>1375]
        for name,v in f.items():print(name,order(v)[miss].tolist())
