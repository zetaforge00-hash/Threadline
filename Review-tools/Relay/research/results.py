from stage import *
import csv,json
sys.path.insert(0,str(src))
from verify import metrics,cases
from relay import order
import shutil
for name in ['frozen-transfer.npz','labels.npy','sealed.txt']:shutil.copyfile(base/name,dest/name)
(dest/'metrics.csv').write_bytes(metrics().encode())
for name,y,s,g,b in cases():
    if name not in ['main','transfer']:continue
    if name=='main':
        tab=np.load(dest/'main.npz')['tab']
        mask=np.ones(len(y),bool)
        cube=g
    else:
        a=np.load(dest/'unseen.npz')
        mask=a['dist']>5
        tab=a['tab'][mask];cube=a['cube'][mask]
    ix=np.flatnonzero(mask)
    p=order(s[:,1]);t=order(s[:,2])
    with (dest/(name+'-review.csv')).open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['index','group','cube','row','column','horizontal','passage_rank','relay_rank','reference_after_scoring'])
        for i in np.argsort(t):
            if min(t[i],p[i])<=b:w.writerow([ix[i],int(g[i]),int(cube[i]),*map(int,tab[i,6:9]),p[i],t[i],int(y[i])])
    changes=(((t<=b).astype(int)-(p<=b).astype(int))*(y==1)).astype(int)
    delta=np.array([changes[g==i].sum() for i in np.unique(g)])
    boot=np.random.default_rng(117).choice(delta,size=(20000,len(delta))).sum(1)
    print(name,'groups',len(delta),'better/worse',sum(delta>0),sum(delta<0),'range',np.quantile(boot,[.025,.975]),'unique',len(np.unique(g)))
    print('primary negatives',sum(y==0),sum(y==1))
