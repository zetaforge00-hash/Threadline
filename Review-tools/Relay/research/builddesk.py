from stage import *
from cards import groups
from desk import build
sys.path.insert(0,str(src))
from verify import cases
from relay import order
import csv
with (dest/'cards.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['sample','method','card','mesh','row','column','links','ids'])
 for name,y,s,g,n in cases():
    if name not in ['main','transfer']:continue
    if name=='main':
        q=np.load(base/'main.npz');tab=q['tab'];m=np.zeros(len(tab))
    else:
        a=np.load(base/'unseen.npz');tab=a['tab'][a['dist']>5];m=g
    sets={}
    for method,x in zip(['Saddle','Passage','Relay'],s.T):
        r=order(x);blocks=groups(tab,m,r,n)
        assert sorted([i for _,ids in blocks for i in ids])==sorted(np.flatnonzero(r<=n))
        for j,(key,idx) in enumerate(blocks):
            mesh,row,col=key
            w.writerow([name,method,j+1,mesh,row,col,len(idx),' '.join(map(str,idx))])
        print(name,method,len(blocks),sum(np.all(y[idx]==0) for _,idx in blocks),flush=True)
        sets[method]=blocks
    if name=='main' and (base/'desk.in').exists():
        patches={};pos={}
        for j in np.unique(g):
            patches[j]=np.load(base.parent/f'blind/patch{int(j)}.npy',mmap_mode='r')
            pos[j]=np.flatnonzero(g==j)[0]
        build(tab,sets,lambda i:patches[g[i]][i-pos[g[i]]],dest/'Desk.html')
