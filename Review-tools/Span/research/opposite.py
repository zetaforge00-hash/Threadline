import numpy as np
from scipy.special import log_expit

def opposite(tab,mesh,r,support,pred,dip):
    # A displaced vertex may interrupt a line twice. Look for a supported change on the opposite side.
    loc=np.c_[mesh,tab[:,6:9]].astype(int)
    row,col,h=loc[:,1:].T
    stride=col.max()+5
    base=(loc[:,0]*(row.max()+5)+row+1)*stride+col+1
    code=2*base+h
    ix=np.argsort(code)
    delta=(stride*(1-h)+h)*2
    neighbor=code[:,None]+delta[:,None]*np.array([-1,1])
    j=ix[np.searchsorted(code[ix],neighbor).clip(0,len(ix)-1)]
    ok=code[j]==neighbor
    valid=log_expit(pred[:,1]).sum(1)
    strength=pred[:,2]+2.25
    peer=valid[j]
    risk=valid[:,None]+strength+peer
    trust=log_expit(support[j])
    contrast=dip[j]/25
    def lift(x):
        return np.where(ok,x,-50).max(1)
    return dict(mirror=lift(risk+r[j]),back=lift(risk+trust+contrast),
                chain=lift(risk+r[j]+contrast+trust), echo=lift(2*risk+r[j]+contrast+trust),
                combined=lift(risk+r[j]+contrast+trust)+r*.25)
if __name__=='__main__':
 from cache import load
 from analyze import order
 from context import sides,line_graph
 for k in ['main','transfer','cal','other']:
    z=load(k)
    p=z['p']
    ids,graph=line_graph(z['tab'],z['mesh'])
    peak=sides(ids,p)[1].max(1)
    r=p+np.maximum(.15*np.clip(peak-p,-2,2),z['pred'][:,2].max(1)+2.25+log_expit(z['pred'][:,1]).sum(1))
    y=opposite(z['tab'],z['mesh'],r,z['support'],z['pred'],z['dip'])
    np.savez(k+'-mirror.npz',**{key:v[z['use']] for key,v in y.items()})
    if k=='main':
        h=z['hard'];m=h[order(r)[h]>1375]
        for key,v in y.items():print(key,order(v)[m].tolist(),np.round(v[m][6],2))
