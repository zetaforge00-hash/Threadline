from review import D,seam
from rerank import revise
from ranking import order
import numpy as np,csv,hashlib
if not __debug__:raise ValueError('Assertions required')
if (D/'SHA256SUMS').exists():
    for line in (D/'SHA256SUMS').read_text().splitlines():
        check,name=line.split('  ',1)
        assert hashlib.sha256((D/name).read_bytes()).hexdigest()==check,name
def widen(p):
    x=np.zeros((len(p),141),'f');x[:,[5,52,99]]=p
    return x
z=dict(np.load(D/'audit.npz'))
c=dict(np.load(D/'components.npz'))
u=revise(z['tab'],z['saddle'],z['support'],z['raw'],widen(c['path']),c['crossing'])
np.testing.assert_allclose(u,z['new'])
p=order(z['saddle']);r=order(u);y=z['ref'];h=z['hard'];q=order(z['blind'])
assert np.array_equal(order(z['new']),r)
assert [int(sum(r[y==k]<=1375)) for k in (1,0,-1)]==[109,873,393]
assert sum(r[h]<=1375)==7 and sum((r[h]<=1375)&(p[h]>1375))==1
new=np.flatnonzero((r<=1375)&(p>1375));lost=np.flatnonzero((r>1375)&(p<=1375)&(y==1))
assert len(new)==58 and sum(y[new]==1)==2 and len(lost)==2
assert sum((r<=1375)&(q<=1375)&(p>1375)&(y==1))==0
with (D/'supplement.csv').open() as f:
    assert [int(x['index']) for x in csv.DictReader(f)]==list(new[np.argsort(r[new])])
b=z['jitter']
center=b[:,:,0]
assert np.array_equal(np.where(center.min(1)>0,center[:,0]!=center[:,1],-1),y)
switch=((b[:,0,1:]==center[:,1,None])|(b[:,1,1:]==center[:,0,None])).any(1)
assert switch[h].all() and sum(switch&(y==1))==132
pairs=(b[:,0,:,None]==b[:,1,None,:])&(b[:,0,:,None]>0)
assert not pairs[lost].any()
t=z['checks'];hits=np.bincount(t[t[:,2:].max(1)<=2,0].astype(int),minlength=len(y))
assert sum(hits[h[r[h]>1375]]>=2)==8 and not hits[lost].any()
other=dict(np.load(D/'transfer.npz'))
score=np.empty(len(other['mesh']))
for k in np.unique(other['mesh']):
    m=other['mesh']==k
    score[m]=revise(other['tab'][m],other['previous'][m],other['support'][m],other['raw'][m],widen(other['path'][m]),other['crossing'][m])
np.testing.assert_allclose(score,other['score'])
assert sum(other['ref'][order(score)<=75]==1)==18
print('Rank, perturbation, trace, queue and transfer checks passed',flush=True)
with np.load(D/'seam.npz') as inp:
    assert set(inp.files)=={'ct','tab'}
    loc,original,new=seam(inp['ct'],inp['tab'])
from saddle import scores
g=z['cube']==39
_,baseline=scores(z['tab'][g],c['logit'][g],z['support'][g],z['raw'][g])
test=revise(z['tab'][g],baseline,z['support'][g],z['raw'][g],widen(c['path'][g]),c['crossing'][g])
np.testing.assert_allclose(original,baseline,rtol=2e-5,atol=2e-5)
np.testing.assert_allclose(new,test,rtol=2e-5,atol=2e-5)
print('CT sample passed',len(new))
