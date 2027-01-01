"""Verify the two offline scorers and replay the archived study from CT component arrays."""
import hashlib,csv
import numpy as np
from ranking import order
from saddle import scores
from review import D,seam
from phase import phase
if not __debug__:raise ValueError('Verification requires Python assertions')
if (D/'SHA256SUMS').exists():
    for line in (D/'SHA256SUMS').read_text().splitlines():
        digest,path=line.split('  ',1)
        assert hashlib.sha256((D/path).read_bytes()).hexdigest()==digest,path
with np.load(D/'seams.npz') as z:
    old,ranked=scores(z['tab'],z['logit'],z['support'],z['raw'])
    np.testing.assert_allclose(ranked,z['current'],rtol=1e-6,atol=1e-6)
    np.testing.assert_allclose(old,z['previous'],rtol=1e-6,atol=1e-6)
    ref=z['ref'];h=z['hard']
    a=order(old);b=order(ranked)
    assert len(a)==85545 and np.sum(ref==1)==262 and sum(ref==0)==22307
    assert [int(sum((b<=1375)&(ref==k))) for k in [1,0,-1]]==[109,874,392]
    assert [int(sum((a<=1375)&(ref==k))) for k in [1,0,-1]]==[103,879,393]
    assert sum((a[h]>1375)&(b[h]<=1375))==1 and sum(b[h]>1375)==10 and not ((b[h]>1375)&(a[h]<=1375)).any()
    assert sum((a>1375)&(b<=1375)&(ref==1))==11 and sum((a<=1375)&(b>1375)&(ref==1))==5
    for r,expected in [(a,(1337,851)),(b,(1244,800))]:
        n=np.sort(r[ref==1])[102]
        assert (n,sum(r[ref==0]<=n))==expected
    sample=z['cube']==39
    _,target=scores(z['tab'][sample],z['logit'][sample],z['support'][sample],z['raw'][sample])
with np.load(D/'gaps.npz') as z:
    x=z['phase'];w=z['reference'][:44838]
    assert np.isnan(x[:,0]).sum()==270
    s=.75*x[:,0]+.25*x[:,1:].mean(1)
    np.testing.assert_allclose(.75*x[:,0]+.25*x[:,1],z['before'],equal_nan=True,atol=1e-5)
    assert len(x)==55314 and sum(w)==7405
    assert sum(order(s[:44838])[w]<=4521)==3899
    assert sum(order(z['before'][:44838])[w]<=4521)==3887
with np.load(D/'gap.npz') as z:
    loc,y=phase(z['ct'],z['origin'],z['xyz'],z['hole'])
    np.testing.assert_allclose(y,x[:len(y)],atol=1e-5)
with np.load(D/'other-meshes.npz') as z:
    mesh=z['mesh'];f=z['ref'];u=np.zeros(len(mesh));v=u.copy()
    for k in np.unique(mesh):
        m=mesh==k
        u[m],v[m]=scores(z['tab'][m],z['prior'][m],z['support'][m],z['features'][m])
    np.testing.assert_allclose(u,z['old']);np.testing.assert_allclose(v,z['new'])
    assert len(f)==4641 and sum(f>=0)==1220 and sum(f==1)==69
print('Seam, gap, alternate mesh and gap example checks passed',flush=True)
with np.load(D/'seam.npz') as z:
    assert set(z.files)=={'ct','tab'}
    loc,q=seam(z['ct'],z['tab'])
    np.testing.assert_allclose(q,target,rtol=2e-5,atol=2e-5)
    print('Native scan replay passed for',len(q),'links')
