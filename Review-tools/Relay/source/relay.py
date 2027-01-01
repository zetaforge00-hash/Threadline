"""Review links with adjacent evidence. Inference uses no annotation map."""
from pathlib import Path
import argparse,csv
import numpy as np
from scipy.special import log_expit
from ranking import order
from saddle import scores
from rerank import revise
from gap import contextual

def relay(tab,passage,pred):
    loc=tab[:,6:9].astype('i8')
    h=loc[:,2]
    if not np.isfinite(passage).all() or not np.isfinite(pred).all():
        raise ValueError('Nonfinite score')
    if pred.shape!=(len(tab),3,2) or passage.shape!=(len(tab),):
        raise ValueError('Expected one score and three pairs of margins per link')
    endpoints=np.c_[loc[:,:2],loc[:,:2]+np.c_[1-h,h]]
    strongest=contextual(endpoints,passage)[:,3]
    context=.15*np.clip(strongest-passage,-2.,2.)
    # The middle model estimates reference visibility. It never reads that reference at inference.
    risk=pred[:,2].max(axis=1)+2.25+log_expit(pred[:,1]).sum(axis=1)
    return passage+np.maximum(context,risk)

def rank_mesh(tab,logit,support,raw,dip,cross,pred):
    _,s=scores(tab,logit,support,raw)
    paths=np.zeros((len(tab),100),dtype='f')
    paths[:,[5,52,99]]=dip
    p=revise(tab,s,support,raw,paths,cross)
    return s,p,relay(tab,p,pred)

def process(source,target,budget):
    from components import components
    with np.load(source,allow_pickle=False) as r:
        ct,tab=r['ct'],r['tab']
    if not 1<=budget<=len(tab):raise ValueError('Invalid budget')
    s,p,t=rank_mesh(tab,**components(ct,tab))
    sr,pr,tr=map(order,(s,p,t))
    rows=tab[:,6:9].astype(int)
    with Path(target).open('x',newline='') as f:
        w=csv.writer(f)
        w.writerow(['row','column','horizontal','saddle_rank','passage_rank','relay_rank'])
        for i in np.argsort(tr)[:budget]:w.writerow([*rows[i],sr[i],pr[i],tr[i]])
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('input')
    cli.add_argument('output')
    cli.add_argument('budget',type=int)
    a=cli.parse_args()
    process(a.input,a.output,a.budget)
