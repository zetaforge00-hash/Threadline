"""CT-only local rankers. No ID or manual mask inputs."""
import argparse,csv,json
from pathlib import Path
import numpy as np
from rerank import revise
from pathscan import features as path_features
from native import image
from saddle import scores
D=Path(__file__).resolve().parents[1]
def components(ct,tab):
    from network import network,score
    from sections import sections
    from physics import native
    from xgboost import XGBClassifier
    import torch

    if ct.ndim!=3 or ct.dtype!=np.uint8 or np.any(np.asarray(ct.shape)%2):raise ValueError('Need even uint8 ZYX volume')
    if tab.ndim!=2 or tab.shape[1]!=9 or not len(tab) or not np.isfinite(tab).all():raise ValueError('Need N by 9 rows')
    p=tab[:,:3];q=tab[:,3:6];loc=tab[:,6:].astype(int)
    if (loc<0).any() or not np.array_equal(loc,tab[:,6:]) or loc[:,2].max()>1:raise ValueError('Invalid grid')
    if any((a<9).any() or (a>=np.array(ct.shape[::-1])-9).any() for a in [p,q]):raise ValueError('Need 9 voxel margin')
    d=np.linalg.norm(p-q,axis=1)
    if d.min()<8 or d.max()>34:raise ValueError('Unsupported edge spacing')
    torch.set_num_threads(3)
    half=np.rint(ct.reshape(*(k for n in ct.shape for k in [n//2,2])).mean((1,3,5),dtype='f')).astype('u1')
    x,c=sections(half,[.5]*3,p,q)
    old=score(network(D/'network.npz'),x)
    tree=XGBClassifier(n_jobs=2);tree.load_model(D/'support.ubj')
    features=native(ct,p,q)
    coverage=tree.predict(features,output_margin=True)

    x=image(ct,p,q)
    path=np.vstack([path_features(x[i:i+512]) for i in range(0,len(x),512)])
    tree.load_model(D/'crossing.ubj')
    crossing=tree.predict(path,output_margin=True)

    from vertex import vertex
    from relaymodel import infer
    v,ij=vertex(ct,tab)
    return dict(logit=old,support=coverage,raw=features[:,:7],dip=path[:,[5,52,99]],cross=crossing,pred=infer(v,ij,D))

