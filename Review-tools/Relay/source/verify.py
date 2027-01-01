"""Recompute candidate scores and metrics for all study tables."""
from pathlib import Path
import numpy as np,hashlib,json,csv,io,sys
from relay import relay,rank_mesh,order
D=Path(__file__).resolve().parents[1]
if not __debug__:raise ValueError('Run without -O')
def check():
    for line in (D/'SHA256SUMS').read_text().splitlines():
        h,p=line.split('  ',1)
        assert hashlib.sha256((D/p).read_bytes()).hexdigest()==h,p
    for f,digest in json.loads((D/'lock.json').read_text())['files'].items():
        match=[p for p in [D/f,D/'source'/f,D/'research'/f] if p.exists()]
        assert len(match)==1 and hashlib.sha256(match[0].read_bytes()).hexdigest()==digest,f
    assert hashlib.sha256((D/'frozen-transfer.npz').read_bytes()).hexdigest()==(D/'sealed.txt').read_text().strip()
def cases():
    for name in ['cal','main','other']:
        q=dict(np.load(D/(name+'.npz')))
        g=q['group'] if name=='other' else np.zeros(len(q['ref']))
        t=np.zeros(len(g))
        for m in np.unique(g):
            sub=g==m
            t[sub]=relay(q['tab'][sub],q['p'][sub],q['pred'][sub])
        yield name,q['ref'],np.column_stack([q['s'],q['p'],t]),q['group'],int(q['n'])
    a=dict(np.load(D/'frozen-transfer.npz'))
    sample=dict(np.load(D/'unseen.npz'))
    for k in sample:np.testing.assert_array_equal(a[k],sample[k])
    t=np.zeros_like(a['baseline'])
    for m in np.unique(a['mesh']):
        sub=a['mesh']==m
        t[sub]=np.column_stack(rank_mesh(*[a[k][sub] for k in ['tab','logit','support','raw','dip','cross','pred']]))
    np.testing.assert_allclose(t,a['baseline'],rtol=1e-6,atol=1.e-6)
    mask=a['dist']>5
    assert mask.sum()==51498 and len(np.unique(a['mesh'][mask]))==11
    yield 'transfer',np.load(D/'labels.npy')[mask],t[mask],a['mesh'][mask],round(mask.sum()*1375/85545)
def metrics():
    buf=io.StringIO()
    w=csv.writer(buf,lineterminator='\n')
    w.writerow(['sample','ordering','links','budget_type','reviews','disagreements','matches','unknown','new_vs_passage','displaced_vs_passage'])
    for sample,y,s,g,b in cases():
        first=order(s[:,1])<=b
        goal=int((first&(y==1)).sum())
        for method,x in zip(['Saddle','Passage','Relay'],s.T):
            r=order(x)
            at=int(np.sort(r[y==1])[goal-1])
            for sensitivity,n in [('primary',b),('same hits',at)]+[(str(u)+'%',round(len(y)*u/100)) for u in [.5,1,2,5]]:
                flags=r<=n
                w.writerow([sample,method,len(y),sensitivity,n,*[int((flags&(y==v)).sum()) for v in [1,0,-1]],int((flags&~first&(y==1)).sum()),int((~flags&first&(y==1)).sum())])
            if method=='Relay':
                print(sample,b,[(int(((order(vec)<=b)&(y==k)).sum())) for vec in (s[:,1],x) for k in (1,0,-1)],flush=True)
                if sample=='main':
                    hh=np.load(D/'main.npz')['hard']
                    assert sum(r[hh]<=b)==8 and np.all(r[hh[first[hh]]]<=b)
                    assert int((r[74382]))==1234
    return buf.getvalue()
if __name__=='__main__':
    check()
    assert metrics()==(D/'metrics.csv').read_text()
    from components import components
    with np.load(D/'seam.npz') as z:
        assert set(z.files)=={'ct','tab'}
        f=components(z['ct'],z['tab'])
        s,p,t=rank_mesh(z['tab'],**f)
        old=np.load(D/'example.npz')
        for k,x in [('s',s),('p',p),('t',t),('pred',f['pred'])]:
            np.testing.assert_allclose(x,old[k],atol=2.e-5,rtol=2.e-5)
    print('Manifests, four datasets and 2,149 CT sample links verified.')
