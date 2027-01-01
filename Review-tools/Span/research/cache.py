from pathlib import Path
import numpy as np,sys
from context import features
d=Path(__file__).resolve().parent
root=d.parent;prior=root/'relay';study=root/'release/Review-tools/Relay'
def load(k):
    if k=='transfer':
        a=dict(np.load(prior/'frozen-transfer.npz'));a['ref']=np.load(prior/'labels.npy');a['group']=a['mesh']
        a['use']=a['dist']>5;a['s'],a['p'],a['t']=a['baseline'].T;a['dip']=a['dip'].min(1)
        a['n']=828
    else:
        a=dict(np.load(prior/('inspect-'+k+'.npz')))
        a['mesh']=a['group'] if k=='other' else np.zeros(len(a['p']),int)
        a['use']=np.ones(len(a['p']),bool)
    return a
def process(k):
    a=load(k)
    f=features(**{key:a[key] for key in ['tab','mesh','p','s','logit','support','cross','raw','dip','pred']})
    if k=='transfer':np.testing.assert_allclose(f['r'],a['t'],atol=1e-6)
    f={name:val[a['use']].astype('f') for name,val in f.items()}
    np.savez(d/(k+'.npz'),**f,ref=a['ref'][a['use']],n=a['n'],hard=a.get('hard',np.array([],int)),group=a['group'][a['use']])
    print(k,len(f),len(f['p']),flush=True)
if __name__=='__main__':
    for k in ['main','transfer','other','cal']:process(k)
