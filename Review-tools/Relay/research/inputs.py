from study import *
from gap import contextual
def inputs(k):
    q=dict(np.load(k+'.npz'))
    if k=='main':
        f=np.load(study/'components.npz')
        a=np.load(study/'audit.npz')
        q.update(logit=f['logit'],dip=f['path'].min(1),raw=a['raw'],cross=f['crossing'])
    elif k=='other':
        f=np.load(work/'passage/transfer.npz')
        q.update(logit=np.load(out/'Threadline Saddle/other-meshes.npz')['prior'],dip=f['path'].min(1),raw=f['raw'],cross=f['crossing'])
    else:
        f=np.load(work/'flux/pred31.npz')
        dip=np.vstack([np.load(work/f'passage/v{j}.npy')[:,[5,52,99]] for j in range(31,39)]).min(1)
        raw=np.vstack([np.load(work/f'flux/feat{j}.npz')['x'][:,:7] for j in range(31,39)])
        q.update(logit=f['prior'],dip=dip,raw=raw,cross=np.load(work/'passage/model31.npz')['crossing'])
    return q
def pool(tab,a):
    loc=tab[:,6:].astype(int);h=loc[:,2]
    edge=np.c_[loc[:,:2],loc[:,:2]+np.c_[1-h,h]]
    return contextual(edge,a)
def inspect():
 q=inputs('main');h=q['hard'];r=order(q['p'])
 print('index rank: prior, sup, dip, cross, neighbor max-mean of same 4, neighbor max, incident, ridge, visible')
 d=np.c_[q['logit'],q['support'],q['dip'],q['cross']]
 a=np.c_[d,*[pool(q['tab'],col)[:,1] for col in d.T],pool(q['tab'],q['p'])[:,3],terms(q['pred'])[:,[2,0,1]]]
 for i in h[r[h]>1375]:print(i,r[i],a[i].round(1))
 print('percentiles')
 for y in [1,0,-1]:
    print(y,np.median(a[(r<=1375)&(q['ref']==y)],axis=0).round(1))
if __name__=='__main__':inspect()
