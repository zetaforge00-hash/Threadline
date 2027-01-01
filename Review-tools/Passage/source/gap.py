import numpy as np
def phase_score(phase):
    return .75*phase[:,0]+.25*phase[:,1:].mean(1)
def contextual(loc,s):
    # Scores of edges sharing a vertex, excluding self.
    a=np.vstack([loc[:,:2],loc[:,2:]])
    _,q=np.unique(a,return_inverse=True,axis=0)
    q=q.reshape(2,-1).T
    ids=q.ravel()
    ix=np.repeat(np.arange(len(q)),2)
    order=ids.argsort(kind='stable');u=ids[order]
    start=np.r_[0,np.nonzero(np.diff(u))[0]+1]
    index=np.arange(len(u))-start[u]
    table=np.full((len(start),index.max()+1),-1,int)
    table[u,index]=ix[order]
    neighbors=table[q]
    mask=(neighbors>=0)&(neighbors!=np.arange(len(q))[:,None,None])
    v=s[neighbors]
    valid=mask.sum(2)
    avg=np.where(mask,v,0).sum(2)/np.maximum(valid,1)
    avg=np.where(valid,avg,s[:,None])
    high=np.where(valid,np.where(mask,v,-np.inf).max(2),s[:,None])
    low=np.where(valid,np.where(mask,v,np.inf).min(2),s[:,None])
    return np.column_stack([avg.mean(1),avg.max(1),avg.min(1),high.max(1),high.min(1),low.min(1),low.max(1)])
def proposals(phase,group,loc):
    s=phase_score(phase)
    parts=np.r_[0,np.flatnonzero(group[1:]!=group[:-1])+1,len(s)]
    ns=np.vstack([contextual(loc[i:j],s[i:j]) for i,j in zip(parts,parts[1:])])
    raw=np.column_stack([ns,phase[:,1:].std(1),np.abs(phase[:,0]-phase[:,1:].mean(1))])
    yield 'old',s
    for j in range(raw.shape[1]):
        for alpha in [-.2,-.1,.1,.2,.4]:
            yield (j,alpha),s+alpha*raw[:,j]
if __name__=='__main__':
    from pathlib import Path
    base=Path(__file__).resolve().parent
    D=base.parents[2]/'outputs'
    z=dict(np.load(D/'Threadline Saddle/gaps.npz'))
    n=44838
    y=z['reference'][:n];scan=z['scan'][:n];budget=z['budget'][:n]
    values=dict(proposals(z['phase'][:n],z['gap'][:n],z['loc'][:n]))
    def hits(score,g):
        return int(y[g][np.argpartition(-score[g],budget[g].sum()-1)[:budget[g].sum()]].sum())
    results={k:[hits(v,scan==q) for q in np.unique(scan)]+[hits(v,np.ones(n,bool))] for k,v in values.items()}
    pooled=np.zeros(n)
    for name in np.unique(scan):
        k=max(values,key=lambda k:hits(values[k],scan!=name))
        print(name,k,results[k]);pooled[scan==name]=values[k][scan==name]
    print('cross',hits(pooled,np.ones(n,bool)))
    print('old',results['old'])
    print(sorted(results.items(),key=lambda r:r[1][-1],reverse=True)[:6])
