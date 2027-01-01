from analyze import *
from cache import load
from context import line_graph
from scipy.special import log_expit
def evidence(tab,mesh,dip,support,pred,logit):
    # Three signals meeting at a vertex: CT bottleneck, a second independent incident dip and endpoint risk.
    ids,_=line_graph(tab,mesh)
    order=ids.ravel().argsort(kind='stable');count=np.bincount(ids.ravel())
    ix=np.full((len(count),4),-1,int)
    ix[ids.ravel()[order],np.arange(len(order))-np.repeat(count.cumsum()-count,count)]=order//2
    def top(v):
        return np.sort(np.where(ix>=0,v[ix],-30),axis=1)[:,::-1]
    visible=log_expit(pred[:,1]).sum(1)
    valid=log_expit(support)+visible
    t=top(dip/25.+valid)
    risk=pred[:,2].max(1)+2.25+visible
    incident=top(risk)
    net=top(logit+valid)
    both=t[:,0]+t[:,1]
    alt=top(dip/25.-.5*logit+valid)
    x=(both+incident[:,0])
    def link(z):return z[ids].max(1)+valid
    return dict(joint=link(x),contrast=link(alt[:,0]+alt[:,1]+incident[:,0]),pair=link(both+incident[:,0]*2),
                low=link(both-net[:,0]+incident[:,0]),split=link(t[:,0]*.5+t[:,1]+incident[:,0]),
                signal=link(alt[:,0]+alt[:,1]),weak=link(t[:,0]+2*t[:,1]+incident[:,0]),
                repeat=(incident[:,1]+t[:,0])[ids].max(1)+risk,
                corroborate=(incident[:,1]+t[:,0]+net[:,0])[ids].max(1)+risk,
                backup=(incident[:,1]+t[:,0])[ids].max(1)+risk+log_expit(support))
if __name__=='__main__':
 for k in ['main','transfer','other','cal']:
    a=load(k);f=evidence(**{key:a[key] for key in ['tab','mesh','dip','support','pred','logit']})
    np.savez(k+'-signals.npz',**{name:v[a['use']] for name,v in f.items()})
    if k=='main':
        r=data(k);h=r['hard'];miss=h[order(r['r'])[h]>1375]
        for name,v in f.items():print(name,order(v)[miss][3:7].tolist(),v[miss][3:7].round(2))
