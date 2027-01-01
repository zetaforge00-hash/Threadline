from pathlib import Path
import numpy as np,sys,json,hashlib
from scipy.special import log_expit
from xgboost import XGBClassifier
base=Path(__file__).resolve().parent
work=base.parent
out=work.parents[1]/'outputs'
study=out/'Threadline Passage'
sys.path.insert(0,str(study/'source'))
from ranking import order
from saddle import scores
from rerank import revise

def infer(v,ij,folder=base):
    output=[]
    for model in ['ridge','visible','incident']:
        tree=XGBClassifier(n_jobs=2)
        tree.load_model(folder/(model+'.ubj'))
        output.append(tree.predict(v,output_margin=True)[ij])
    return np.stack(output,axis=1)
def split(k):
    if k=='other':
        t=dict(np.load(work/'passage/transfer.npz'))
        pred=np.full((len(t['ref']),3,2),np.nan)
        for f in base.glob('e*_*.npz'):
            with np.load(f) as z:pred[z['i']]=infer(z['v'],z['pairs'])
        assert np.isfinite(pred).all()
        return dict(tab=t['tab'],s=t['previous'],p=t['score'],support=t['support'],ref=t['ref'],pred=pred,group=t['mesh'],n=75)
    rg={'cal':range(31,39),'main':range(39,80)}[k]
    if k=='main':
        t=dict(np.load(study/'audit.npz'))
        q=dict(tab=t['tab'],s=t['saddle'],p=t['new'],support=t['support'],ref=t['ref'],group=t['cube'],hard=t['hard'],n=1375)
    else:
        sub=np.load(work/'flux/all.npy')
        sub=sub[(sub[:,0]>=31)&(sub[:,0]<39)]
        tab=sub[:,1:10]
        x=np.vstack([np.load(work/f'flux/feat{j}.npz')['x'][:,:7] for j in rg])
        m=np.load(work/'flux/pred31.npz')
        _,s=scores(tab,m['prior'],m['support'],x)
        path=np.vstack([np.load(work/f'passage/v{j}.npy') for j in rg])
        p=revise(tab,s,m['support'],x,path,np.load(work/'passage/model31.npz')['crossing'])
        q=dict(tab=tab,s=s,p=p,support=m['support'],ref=sub[:,-1].astype(int),group=sub[:,0],n=257)
    vertices=[];edges=[];offset=0
    for j in rg:
        with np.load(base/f'v{j}.npz') as z:
            vertices.append(z['v']);edges.append(z['pairs']+offset)
            offset+=len(z['v'])
    q['pred']=infer(np.vstack(vertices),np.vstack(edges))
    return q

def terms(pred):
    ridge,visible,incident=pred.transpose(1,0,2)
    vis=log_expit(visible).sum(1)
    r=ridge.max(1)
    a=incident.max(1)
    return np.stack([r,vis,a],axis=1)

def signals(q):
    r,v,a=terms(q['pred']).T
    support=log_expit(q['support'])
    p=q['p']
    return [r+3, a+4, (r+a+7)*.5, r+3+v, v, r+3+2*support, a+4+v]

def candidates(q):
    yield 'passage',q['p']
    yield 'saddle',q['s']
    for j,x in enumerate(signals(q)):
        for w in [.025,.05,.1,.2,.4]:
            yield f'add{j}-{w}',q['p']+w*x.clip(-5,4)
        for w in [.25,.5,1]:
            for th in [0,.5,1]:
                yield f'floor{j}-{w}-{th}',np.maximum(q['p'],w*x+2*log_expit(q['support'])-th)
def measure(q,x):
    y=q['ref'];n=int(q['n']);r=order(x)
    a=np.sort(r[y==1]);k=min(len(a),109 if n==1375 else (24 if n==257 else 18))
    budget=int(a[k-1]) if k else len(y)
    return [int(sum(a<=n)),int(sum((r<=n)&(y==0))),int(sum((r<=n)&(y<0))),budget,int(sum((r<=budget)&(y==0))),round(float((np.arange(1,len(a)+1)/a).mean()),6),int(sum(r[q['hard']]<=n)) if 'hard' in q else 0]
def choose(q):
    vals={name:measure(q,x) for name,x in candidates(q)}
    def value(m):
        hit,same,unknown,budget,fp,ap,_=m
        return hit+20*ap-.04*same-.02*max(budget-257,0)
    best=max(vals,key=lambda n:value(vals[n]))
    print('calibration top',sorted(vals.items(),key=lambda v:value(v[1]),reverse=True)[:5],flush=True)
    path=base/'choice.json'
    path.write_text(json.dumps(dict(model=best,metrics=vals,sha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()),indent=1))
    return best
if __name__=='__main__':
    import time
    for _ in range(180):
        if (base/'incident.ubj').exists():break
        time.sleep(1)
    for k in ['cal','main','other']:
        if k!='cal':
            for _ in range(180):
                if (base/'v79.npz').exists():break
                time.sleep(1)
            time.sleep(1)
        q=split(k)
        np.savez_compressed(base/(k+'.npz'),**q)
        name=choose(q) if k=='cal' else json.loads((base/'choice.json').read_text())['model']
        for m,x in candidates(q):
            if m in [name,'passage','saddle']:print(k,m,measure(q,x),flush=True)
