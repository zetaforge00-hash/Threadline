from pathlib import Path
import numpy as np,hashlib,json,datetime,sys
from contour import contour
D=Path(__file__).resolve().parent
work=D.parent
tools=work/'release/Review-tools'
sys.path[:0]=[str(tools/'Span'),str(tools/'Relay/source')]
from span import rank
from ranking import order
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def predict(path,key):
    data=dict(np.load(path/'unseen.npz'))
    g=data['cube'];mesh=data['mesh'];a={}
    for j in np.unique(g):
        with np.load(path/f'u{j}.npz') as z:
            for k in z.files:
                if k not in a:a[k]=np.empty((len(g),*z[k].shape[1:]),dtype=z[k].dtype)
                a[k][g==j]=z[k]
    v=np.zeros((len(g),5))
    for m in np.unique(mesh):
        ix=mesh==m
        v[ix,:4]=rank(data['tab'][ix],{k:y[ix] for k,y in a.items()})
    use=data['dist']>5
    v[:,4]=contour(data['tab'],mesh,v[:,2],a['pred'],v[:,3],use)
    assert np.isfinite(v).all()
    p=D/(key+'.npz')
    assert not p.exists()
    np.savez_compressed(p,**data,**a,scores=v)
    return p
if __name__=='__main__':
    paths=[predict(D,'additional'),predict(work/'diagonal','diagonals')]
    files={p.name:digest(p) for p in paths+[D/'Plan.md',D/'sample.py',D/'freeze.py',D/'contour.py']}
    files['diagonals-sample.py']=digest(work/'diagonal/sample.py')
    (D/'seal.json').write_text(json.dumps(dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=files),indent=2))
    print('sealed',files,flush=True)
    sys.path.insert(0,str(work/'flux'))
    from local_data import read
    for path in paths:
        a=dict(np.load(path));use=a['dist']>5
        y=np.full(len(use),-2)
        for j in np.unique(a['cube']):
            sel=a['cube']==j
            loc=np.rint(a['tab'][sel,:6].reshape(-1,2,3)).astype(int)
            lab=read(j,'mask')[tuple(loc.transpose(2,0,1)[::-1])]
            y[sel]=np.where(lab.min(1)>0,lab[:,0]!=lab[:,1],-1)
        np.save(D/(path.stem+'-labels.npy'),y)
        n=round(use.sum()*1375/85545)
        for name,x in zip(['Saddle','Passage','Relay','Span','Contour'],a['scores'].T):
            r=order(x[use])
            print(path.stem,name,n,[int(sum(y[use][r<=n]==i)) for i in (1,0,-1)],flush=True)
