from cache import *
from analyze import metric,order
from span import span,rank
output=d/'pairs';output.mkdir(exist_ok=True)
def compute(k):
    a=load(k)
    if k=='transfer':r=a['t']
    else:
        from scipy.special import log_expit
        r=a['p']+np.maximum(.15*np.clip(a['ctxp'][:,3]-a['p'],-2,2),a['pred'][:,2].max(1)+2.25+log_expit(a['pred'][:,1]).sum(1))
    saved={key:a[key] for key in ['tab','mesh','support','raw','dip','pred']}
    x=span(relay=r,**saved)
    m=a['use']
    q=dict(n=int(a['n']),ref=a['ref'][m],hard=a.get('hard',np.array([],int)))
    print(k,metric(q,r[m]),metric(q,x[m]),flush=True)
    if k=='main':print(order(x)[q['hard']],flush=True)
    np.savez_compressed(output/(k+'.npz'),**saved,relay=r,score=x,group=a['group'],use=m,**q)
if __name__=='__main__':
    for k in ['main','transfer','cal','other']:compute(k)
