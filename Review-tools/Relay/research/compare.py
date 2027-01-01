import numpy as np,sys,hashlib,json,time,csv
from pathlib import Path
base=Path(__file__).resolve().parent
work=base.parent
out=work.parents[1]/'outputs'
study=out/'Threadline Passage'
sys.path.insert(0,str(study/'source'))
from relay import rank_mesh,relay,order
from scipy.stats import rankdata
def check():
    for f,h in json.loads((base/'lock.json').read_text())['files'].items():
        assert hashlib.sha256((base/f).read_bytes()).hexdigest()==h,f
def combine():
    f=dict(np.load(base/'unseen.npz'))
    cube=f['cube'];mesh=f['mesh'];tab=f['tab']
    a={}
    for j in np.unique(cube):
        fin=base/f'u{j}.npz'
        for _ in range(1800):
            if fin.exists():break
            time.sleep(1)
        time.sleep(.05)
        with np.load(fin) as z:
            for k in z.files:
                if k not in a:a[k]=np.empty((len(cube),*z[k].shape[1:]),dtype=z[k].dtype)
                a[k][cube==j]=z[k]
    baseline=np.zeros((len(cube),3))
    for i in np.unique(mesh):
        sub=mesh==i
        baseline[sub]=np.column_stack(rank_mesh(tab[sub],**{k:v[sub] for k,v in a.items()}))
    assert np.isfinite(baseline).all()
    np.savez_compressed(base/'frozen-transfer.npz',**f,**a,baseline=baseline)
    digest=hashlib.sha256((base/'frozen-transfer.npz').read_bytes()).hexdigest()
    (base/'sealed.txt').write_text(digest)
    print('frozen',digest,flush=True)
    sys.path.insert(0,str(work/'flux'))
    from local_data import read
    y=np.full(len(cube),-2)
    for j in np.unique(cube):
        sub=cube==j
        ijk=tab[sub,:6].reshape(-1,2,3).round().astype(int)
        labels=read(j,'mask')[tuple(ijk.transpose(2,0,1)[::-1])]
        y[sub]=np.where(labels.min(1)>0,labels[:,0]!=labels[:,1],-1)
    assert np.all(y>=-1)
    np.save(base/'labels.npy',y)
    use=f['dist']>5
    n=int(round(sum(use)*1375/85545))
    for i in [0,1,2]:
        r=order(baseline[use,i])
        print(i,n,[(k,int(sum((r<=n)&(y[use]==k)))) for k in [1,0,-1]],flush=True)
if __name__=='__main__':
    check()
    combine()
