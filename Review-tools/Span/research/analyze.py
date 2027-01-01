from pathlib import Path
import numpy as np
def data(k):
    a=dict(np.load(k+'.npz'))
    a['n']=int(a['n'])
    return a
def order(score):
    r=np.empty(len(score),int);r[np.argsort(-score,kind='stable')]=np.arange(1,len(r)+1);return r
def metric(a,x):
    y=a['ref'];n=a['n'];ix=np.argpartition(-x,n-1)[:n];h=a['hard']
    return [int((y[ix]==1).sum()),int((y[ix]==0).sum()),int(np.isin(h,ix).sum()) if len(h) else 0]
if __name__=='__main__':
    a=data('main');r=order(a['r']);h=a['hard'];miss=h[r[h]>1375]
    from scipy.stats import rankdata
    val=[]
    for k,v in a.items():
        if k in ['ref','hard','n','group']:continue
        v=rankdata(v)/len(r)
        val.append(np.minimum(v[miss],1-v[miss]))
    names=[k for k in a if k not in ['ref','hard','n','group']]
    for i,col in zip(miss,np.array(val).T):
        print(i,[(names[j],round(float(col[j]),4)) for j in np.argsort(col)[:5]])
    for k in ['main','cal','transfer','other']:
        a=data(k);print(k,*[metric(a,a[n]) for n in ['s','p','r']])
