from inputs import *
def cached(k):
 f=base/('inspect-'+k+'.npz')
 if f.exists():return dict(np.load(f))
 q=inputs(k)
 if k=='other':groups=q['group']
 else:groups=np.zeros(len(q['s']))
 for col in ['logit','p','dip','cross','support']:
    x=np.zeros((len(groups),7))
    for m in np.unique(groups):
        ix=groups==m
        x[ix]=pool(q['tab'][ix],q[col][ix])
    q['ctx'+col]=x
 np.savez(f,**q)
 return q
def options(q):
    r,v,a=terms(q['pred']).T
    c=q['cross'];p=q['p'];b=q['logit'];s=log_expit(q['support'])
    h=q['ctxlogit'][:,1]
    # A reserve score for a suspicious endpoint supported by local CT evidence.
    for j,t in enumerate([b,.5*(b+h),h,.5*(p+h),p,.5*(c+2+b),c+2]):
        for alpha in [.5,1,2]:
            for u,penalty in enumerate([v,s,v+s]):
                yield (j,alpha,u), t+alpha*(a+2.5)+penalty
def metric(q,x):
    y=q['ref'];n=int(q['n']);ix=np.argpartition(-x,n-1)[:n]
    return int((y[ix]==1).sum()),int((y[ix]==0).sum()),int(np.isin(q['hard'],ix).sum()) if 'hard' in q else 0
def run():
    z=[cached(k) for k in ['main','cal','other']]
    data=[]
    for (key,x),(_,xc),(_,xt) in zip(*(options(q) for q in z)):
        for u in [0,.25,.5,.75,1,1.25,1.5]:
            main=np.maximum(z[0]['p'],x-u)
            hit,fp,h=metric(z[0],main)
            if h<8 and hit<110:continue
            m=[metric(q,np.maximum(q['p'],sig-u)) for q,sig in zip(z[1:],[xc,xt])]
            data.append([key,u,hit,fp,h,m[0][0],m[0][1],m[1][0],m[1][1]])
    print('best',sorted(data,key=lambda r:(r[4],r[2],-r[3]),reverse=True)[:6],flush=True)
    print('quality',sorted([r for r in data if r[4]>=8],key=lambda r:(r[2],-r[3]),reverse=True)[:8],flush=True)
    print('more',sorted(data,key=lambda r:(r[2],-r[3]),reverse=True)[:4],flush=True)
    (base/'options.json').write_text(json.dumps(data))
if __name__=='__main__':run()
