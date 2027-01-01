from pathlib import Path
import numpy as np,time
from xgboost import XGBClassifier
base=Path(__file__).resolve().parent
def read(j,stem):
    p=base/f'{stem}{j}.npz'
    for _ in range(270):
        if p.exists():return dict(np.load(p))
        time.sleep(1)
    raise RuntimeError(p)
def learn():
    x=[];target=[];weights=[];star=[]
    for j in range(31):
        u=read(j,'v');t=read(j,'t')
        y=np.load(base.parent/f'flux/y{j}.npy')
        z=np.full(len(u['v']),-1)
        np.maximum.at(z,u['pairs'].ravel(),np.repeat(y,2))
        star.append(z)
        x.extend([u['v'],t['extra']]);target.extend([t['y'],t['labels']])
        weights.extend([np.ones(len(z)),np.full(len(t['labels']),.22)])
    a=np.vstack(x);y=np.concatenate(target);w=np.concatenate(weights)
    z=np.concatenate(star)
    print('natural',np.bincount(y[w==1]),'augmented',np.bincount(y[w!=1]),'star',np.bincount(z+1),flush=True)
    for name,xx,yy,ww in [('ridge',a[y>0],y[y>0]==2,w[y>0]),('visible',a,y>0,w),('incident',a[w==1][z>=0],z[z>=0]>0,np.ones(sum(z>=0)))]:
        model=XGBClassifier(n_jobs=2,random_state=374,n_estimators=125,max_depth=4,learning_rate=.08,reg_lambda=3,subsample=.85,colsample_bytree=.7)
        model.fit(xx,yy,sample_weight=ww)
        model.save_model(base/(name+'.ubj'))
        print('trained',name,flush=True)
if __name__=='__main__':learn()
