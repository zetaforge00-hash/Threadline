from rescue import *
def studyq(q):
    r,v,a=terms(q['pred']).T
    c=q['cross'];p=q['p'];b=q['logit'];s=log_expit(q['support'])
    h=q['ctxlogit'][:,1];u=q['ctxsupport'][:,1];m=q['ctxp'][:,1];mx=q['ctxp'][:,3]
    # Local residuals and absolute supporting evidence
    aux=[c+2,r+2,log_expit(u),v,s,b-h,h,m,mx,p-m,p-mx,abs(p-mx),abs(p-h),q['dip']/15,(q['dip']-q['ctxdip'][:,1])/15,c-q['ctxcross'][:,1],q['ctxcross'][:,1]+2,q['s']-p,b,p-b,q['support']-u,q['support'],q['ctxp'][:,2],q['ctxlogit'][:,2]]
    adj=np.column_stack(aux).clip(-2,2).astype('f')
    return adj
def mechanisms(q):
    r,v,a=terms(q['pred']).T
    c=q['cross'];p=q['p'];b=q['logit'];s=log_expit(q['support'])
    h=q['ctxlogit'][:,1];m=q['ctxp'][:,1];mx=q['ctxp'][:,3]
    # guard against isolated high vertex scores
    yield 'none',np.full_like(p,-np.inf)
    for j,x in enumerate([h,(h+b)/2,m,(p+h)/2,p,mx]):
        for w in [1,2]:
            for vs in [v,v+s]:
                for margin in [.25,.5,.75,1.]:
                    yield (j,w,0 if vs is v else 1,margin), x+w*(a+2.5)+vs-margin
def evaluate2(q,conf=None):
    alt=studyq(q);p=q['p'];n=int(q['n']);y=q['ref']
    hard=q.get('hard',np.array([],int))
    idx=np.flatnonzero((p>-.7) | np.isin(np.arange(len(p)),hard))
    cut=np.partition(p,-n)[-n]
    results={}
    for code,t in mechanisms(q):
        if conf is not None and code not in conf:continue
        if conf is None and code!='none' and np.max(t[hard[order(p)[hard]>n]])<cut-.06:continue
        # trim only rows with upper bound below all contenders
        ix=np.flatnonzero((p>=cut-.61)|(t>=cut-.31))
        values=p[ix]; floor=t[ix]; yy=y[ix]
        hid=np.isin(ix,hard)
        for j in range(alt.shape[1]):
            if conf is not None and j not in conf[code]:continue
            for w in [.035,.075,.15,-.035,-.075,-.15]:
                key=(code,j,w)
                if conf is not None and w not in conf[code][j]:continue
                score=np.maximum(values+w*alt[ix,j],floor)
                top=np.argpartition(-score,n-1)[:n]
                hit=int(np.sum(yy[top]==1)); fp=int(np.sum(yy[top]==0)); h=int(hid[top].sum())
                if conf is None and (hit<109 or fp>873 or h<7):continue
                results[key]=(hit,fp,h)
    return results
def rerank(q,key):
    code,j,w=key
    for k,v in mechanisms(q):
        if code==k:return np.maximum(q['p']+w*studyq(q)[:,j],v)
if __name__=='__main__':
    q=cached('main');info=evaluate2(q)
    print(len(info),'pareto eligible',flush=True)
    conf={}
    for code,j,w in info:conf.setdefault(code,{}).setdefault(j,[]).append(w)
    c=evaluate2(cached('cal'),conf);t=evaluate2(cached('other'),conf)
    out=[(k,v,c[k],t[k]) for k,v in info.items()]
    print('best',sorted(out,key=lambda r:(r[1][2],r[1][0],-r[1][1]),reverse=True)[:4],flush=True)
    fixed=[r for r in out if r[2][0]>=24 and r[3][0]>=18]
    print('robust',sorted(fixed,key=lambda r:(r[1][2],r[1][0],-r[1][1]),reverse=True)[:5],flush=True)
    print('hits',sorted(fixed,key=lambda r:(r[1][0],-r[1][1]),reverse=True)[:4],flush=True)
    (base/'front.json').write_text(json.dumps(out))
