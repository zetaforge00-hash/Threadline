from analyze import *
from context import line_graph
from cache import load
from scipy.special import log_expit

def junctions(tab,mesh,dip,raw,support,pred):
    ids,_=line_graph(tab,mesh)
    x=ids.ravel()
    sort=np.argsort(x,kind='stable')
    counts=np.bincount(x)
    loc=np.full((len(counts),4),-1,int)
    loc[x[sort],np.arange(len(sort))-np.repeat(counts.cumsum()-counts,counts)]=sort//2
    prior=log_expit(support)
    cov=pred[:,1,:].ravel()[sort[np.cumsum(counts)-counts]]
    support_mean=np.where(loc>=0,prior[loc],0).sum(1)/counts
    def extreme(z):
        vals=np.sort(np.where(loc>=0,z[loc],-8),axis=1)
        return vals[:,-1],vals[:,-2]
    top,second=extreme(dip/25+prior)
    lo,hi,avg,mn,mx,std,spread=raw.T
    d1,d2=extreme((lo-mn)/25+prior)
    both=top+second
    avg_prior=np.where(loc>=0,support[loc],0).sum(1)/counts
    return {k:val[ids].max(1) for k,val in dict(peak=top,second=second,pair=both,drop_pair=d1+d2,
        paired=both+support_mean,consistent=second+.25*top+support_mean,trust=avg_prior,
        joint=both+.25*avg_prior,tip=top+log_expit(cov),skew=top-second).items()}
if __name__=='__main__':
 for k in ['main','transfer','cal','other']:
    z=load(k);q=data(k)
    j=junctions(**{key:z[key] for key in ['tab','mesh','dip','raw','support','pred']})
    f={key:v[z['use']] for key,v in j.items()}
    np.savez(k+'-vertex.npz',**f)
    if k=='main':
        h=q['hard'];miss=h[order(q['r'])[h]>1375]
        for key,v in f.items():print(key,v[miss].round(2),order(v)[miss])
