"""Span. A fixed CT reranker on a rectangular grid. No reference map at inference."""
import argparse,csv
from pathlib import Path
import numpy as np
from scipy.special import log_expit
from scipy.sparse import csr_matrix

def span(tab,mesh,relay,support,raw,dip,pred):
    """Return one score per link. Dip is the minimum CT path loss across three views."""
    n=len(tab)
    if n==0 or tab.shape!=(n,9) or pred.shape!=(n,3,2) or raw.shape!=(n,7):raise ValueError('Invalid feature arrays')
    if any(x.shape!=(n,) for x in (support,relay,dip,mesh)):raise ValueError('Expected one value per link')
    if not all(np.isfinite(x).all() for x in (tab,mesh,relay,support,raw,dip,pred)):raise ValueError('Nonfinite input')
    loc=tab[:,6:9].astype('i8')
    h=loc[:,2]
    if not np.array_equal(loc,tab[:,6:9]) or loc.min()<0 or h.max()>1:raise ValueError('Invalid link')
    _,mid=np.unique(mesh,return_inverse=True)
    start=np.c_[mid,loc[:,:2]]
    v=np.vstack([start,start+np.c_[0*h,1-h,h]])
    _,u=np.unique(v,axis=0,return_inverse=True)
    ids=u.reshape(2,-1).T
    stride=loc[:,1].max()+5
    code=2*((mid*(loc[:,0].max()+5)+loc[:,0]+1)*stride+loc[:,1]+1)+h
    if np.unique(code).size!=n:raise ValueError('Duplicate link')
    degree=np.bincount(u)
    table=np.full((len(degree),4),-1,int)
    j=ids.ravel().argsort(kind='stable')
    table[ids.ravel()[j],np.arange(len(j))-np.repeat(degree.cumsum()-degree,degree)]=j//2
    def top_two(z):
        return np.sort(np.where(table>=0,z[table],-np.inf),axis=1)[:,::-1][:,:2]
    # Smooth the absolute intensity contrast of adjacent endpoints over three hops.
    E=csr_matrix((np.ones(2*n),(np.tile(np.arange(n),2),u)))
    A=E@E.T
    A.setdiag(1)
    size=np.asarray(A.sum(1)).ravel()
    contrast=raw[:,6]/25.
    for _ in range(3):contrast=(A@contrast)/size
    z=table[ids]
    mask=(z>=0)&(z!=np.arange(n)[:,None,None])
    count=mask.sum(2)
    means=np.where(mask,support[z],0).sum(2)/count.clip(1)
    means=np.where(count>0,means,support[:,None])
    gap=abs(means[:,0]-means[:,1])
    regular=relay+.05*np.clip((contrast-1.25)/.5,-2,2)+.05*np.clip((gap-1.8)/1.7,-2,2)
    # Two CT dips meeting at the same grid vertex with evidence of incident risk.
    vis=log_expit(pred[:,1]).sum(1)
    valid=vis+log_expit(support)
    lift=pred[:,2].max(1)+2.25+vis
    path=top_two(dip/25+valid)
    star=.5*path[:,0]+path[:,1]+top_two(lift)[:,0]
    junction=star[ids].max(1)+valid-.75
    # A second change may occur on the opposite side of a displaced vertex.
    order=code.argsort()
    delta=2*(stride*(1-h)+h)
    targets=code[:,None]+delta[:,None]*np.array([-1,1])
    opp=order[np.searchsorted(code[order],targets).clip(0,n-1)]
    combined=vis[:,None]+pred[:,2]+2.25+vis[opp]
    echo=2*combined+relay[opp]+dip[opp]/25+log_expit(support[opp])
    opposite=np.where(code[opp]==targets,echo,-np.inf).max(1)-.75
    # An isolated local intensity dip on a risky link.
    drop=(raw[:,0]-raw[:,3])/25
    neighbor=np.where(mask,drop[z],-np.inf).max(2)
    other=np.where(count>0,neighbor,drop[:,None]).max(1)
    isolated=lift-other+.25*drop+.5
    return np.maximum.reduce([regular,junction,opposite,isolated])

def rank(tab,f):
    from relay import rank_mesh
    s,p,r=rank_mesh(tab,**f)
    x=span(tab,np.zeros(len(tab),int),r,f['support'],f['raw'],f['dip'].min(1),f['pred'])
    return np.column_stack([s,p,r,x])

if __name__=='__main__':
    from components import components
    from ranking import order
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('input');cli.add_argument('output');cli.add_argument('budget',type=int)
    args=cli.parse_args()
    with np.load(args.input,allow_pickle=False) as a:ct,tab=a['ct'],a['tab']
    if not 1<=args.budget<=len(tab):raise ValueError('Invalid budget')
    scores=rank(tab,components(ct,tab))
    ranks=np.column_stack([order(x) for x in scores.T])
    with Path(args.output).open('x',newline='') as f:
        w=csv.writer(f);w.writerow(['row','column','horizontal','saddle','passage','relay','span'])
        for i in np.argsort(ranks[:,3])[:args.budget]:w.writerow([*tab[i,6:].astype(int),*ranks[i]])
