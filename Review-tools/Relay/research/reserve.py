import numpy as np
def signals(q):
    p=q['p'];b=q['logit'];h=q['ctxlogit'][:,1];mx=q['ctxp'][:,3];pred=q['pred']
    v=-np.logaddexp(0,-pred[:,1]).sum(1);a=pred[:,2].max(1)
    r=pred[:,0].max(1)
    vis=-np.logaddexp(0,-q['support'])
    s=p+np.maximum(.15*np.clip(mx-p,-2,2),a+2.25+v)
    yield 'relay',s
    # permit a small number of direct alerts at endpoints with both CT warning and high incident risk
    strength=a+2.25
    for j,signal in enumerate([h,.5*(h+b),.5*(h+p),mx,.5*(q['cross']+2+h)]):
        for w in [1,2]:
            for pen in [v,v+vis]:
                for cutoff in [.25,.5,.75]:
                    priority=signal+strength*w+pen-cutoff
                    yield (j,w,pen is v,cutoff),np.maximum(s,priority)
    # Guarded promotion, where two types of evidence agree.
    for t in [-2.5,-2.25,-2]:
        for u in [1,2]:
            for j,signal in enumerate([h,mx,.5*(h+b),.5*(h+p)]):
                yield ('gated',t,u,j),np.where(a>t,np.maximum(s,signal+u*strength+v),s)
def report(q,s):
    n=int(q['n']);y=q['ref'];h=q.get('hard',np.array([],int))
    ix=np.argpartition(-s,n-1)[:n];match=np.isin(h,ix)
    return (int(sum(match)),int((y[ix]==1).sum()),int((y[ix]==0).sum()),int(np.sum((~match)&(q['p'][h]>=np.partition(q['p'],-n)[-n]))))
if __name__=='__main__':
 z=[dict(np.load('inspect-'+k+'.npz')) for k in ['main','cal','other']]
 data=[]
 for row in zip(*(signals(q) for q in z)):
    a,b,c=[report(q,r[1]) for q,r in zip(z,row)]
    data.append((row[0],a,b,c))
 print('hits',sorted([r for r in data if r[1][0]>=9 and r[1][3]==0],key=lambda r:(r[1][1],-r[1][2]),reverse=True)[:4])
 print('fp',sorted([r for r in data if r[1][0]>=8 and r[1][1]>=109 and r[1][3]==0],key=lambda r:(r[1][2],-r[1][1]))[:4])
