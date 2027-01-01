from stage import *
sys.path.insert(0,str(src))
from verify import cases
from relay import order
for name,y,s,g,n in cases():
 r=order(s[:,2]);p=order(s[:,1]);a=order(s[:,0])
 if name=='main':
    print('Recovered supplement rank',((r<=r[74382])&(p>n)).sum(),r[74382])
 for title,prior in [('Passage',p),('Saddle',a)]:
    add=(prior>n)&(r<=n)
    extra=np.flatnonzero(add)[np.argsort(r[add])]
    print(name,title,len(extra),'new positions',(np.flatnonzero(y[extra]==1)+1)[:12], 'fp',sum(y[extra]==0),'same budget w/o supplement',sum(y[(prior>n)&(prior<=n+len(extra))]==1))
