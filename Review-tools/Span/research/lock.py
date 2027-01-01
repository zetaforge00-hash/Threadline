from confirm import *
import json,datetime,hashlib
sys.path.insert(0,str(study/'source'))
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
base=dict(np.load(d/'unseen.npz'));cube=base['cube'];mesh=base['mesh']
a={}
for j in np.unique(cube):
    with np.load(d/f'u{j}.npz') as z:
        for k in z.files:
            if k not in a:a[k]=np.empty((len(cube),*z[k].shape[1:]),dtype=z[k].dtype)
            a[k][cube==j]=z[k]
pred=np.zeros((len(cube),4))
for i in np.unique(mesh):
    sub=mesh==i
    pred[sub]=rank(base['tab'][sub],{k:v[sub] for k,v in a.items()})
assert np.isfinite(pred).all()
path=output/'locked.npz'
assert not path.exists()
np.savez_compressed(path,**base,**a,scores=pred)
files=[path,d/'Plan.md',d/'span.py',d/'sample.py',d/'lock.py']
stamp=json.dumps(dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),sha256={p.name:digest(p) for p in files}),indent=2)
(output/'lock.json').write_text(stamp)
print(stamp,flush=True)
sys.path.insert(0,str(root/'flux'))
from local_data import read
y=np.full(len(cube),-2)
for j in np.unique(cube):
    sub=cube==j
    coord=base['tab'][sub,:6].reshape(-1,2,3).round().astype(int)
    labels=read(j,'mask')[tuple(coord.transpose(2,0,1)[::-1])]
    y[sub]=np.where(labels.min(1)>0,labels[:,0]!=labels[:,1],-1)
np.save(output/'answers.npy',y)
use=base['dist']>5
n=round(use.sum()*1375/85545)
assert n==389 and use.sum()==24224
for name,s in zip(['Saddle','Passage','Relay','Span'],pred.T):
    r=order(s[use])
    print(name,[(k,int(np.sum(y[use][r<=k]==1)),int(np.sum(y[use][r<=k]==0))) for k in [121,242,389,484,1211]],flush=True)
