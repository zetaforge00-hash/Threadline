from screen import *
sets=[]
for k in ['main','transfer','cal','other']:
 a=pool(k);a.update(dict(np.load(k+'-mirror.npz')));sets.append(a)
for coeff in [(0,.05,.05,0,0,0,.75),(0,.05,.05,0,0,0,.875),(0,0,.075,0,-.05,0,.875),(0,0,.075,.025,0,0,.875),(0,0,.1,0,-.025,0,.875)]:
 print(coeff)
 for q in sets:
    s=next(s for w,s in scores(q) if w==coeff)
    x=np.maximum.reduce([s,q['echo']-.75,q['lift']-q['dropmax']+.25*q['drop']+.5])
    y=q['ref'];n=q['n']
    r=order(x);base=order(q['r']);idx=base<=n
    target=sum(y[idx]==1)
    k=np.sort(r[y==1])[target-1]
    print(metric(q,x), int(k),int(np.sum((r<=k)&(y==0))),int(np.sum((r>n)&idx&(y==1))),round(float(np.mean(np.arange(1,np.sum(y==1)+1)/np.sort(r[y==1]))),4))
