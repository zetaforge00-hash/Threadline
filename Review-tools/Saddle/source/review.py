"""CT-only local rankers. No ID or manual mask inputs."""
import argparse,csv,json
from pathlib import Path
import numpy as np
from phase import phase
from saddle import scores
D=Path(__file__).resolve().parents[1]
def seam(ct,tab):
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
    return loc,scores(tab,old,coverage,features)[1]
def process(src,dest,mode):
    with np.load(src,allow_pickle=False) as z:
        if mode=='gap':
            loc,f=phase(*(z[k] for k in ['ct','origin','xyz','hole']))
            s=.75*f[:,0]+.25*f[:,1:].mean(1);header=['row','col','row2','col2']
        else:
            loc,s=seam(z['ct'],z['tab']);header=['row','col','horizontal']
    with Path(dest).open('x',newline='') as f:
        w=csv.writer(f);w.writerow(['rank',*header,'score'])
        for i,j in enumerate(np.argsort(-s,kind='stable'),1):w.writerow([i,*loc[j],s[j]])
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['gap','seam'])
    parser.add_argument('input');parser.add_argument('output')
    a=parser.parse_args();process(a.input,a.output,a.mode)
