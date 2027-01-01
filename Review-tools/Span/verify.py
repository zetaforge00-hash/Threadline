"""Replay every frozen ranking. Compare scores at equal review and equal disagreement counts."""
from pathlib import Path
import io,csv,hashlib,json,sys
import numpy as np
from span import span,rank
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'Relay'/'source'))
def ordering(x):
    ranks=np.empty(len(x),int)
    ranks[np.argsort(-x,kind='stable')]=np.arange(1,len(x)+1)
    return ranks
def replay(folder):
    for key in ['main','transfer','other','cal','locked','second']:
        a=dict(np.load(folder/(key+'.npz'),allow_pickle=False))
        if key in ['locked','second']:
            use=a['dist']>5
            assert (use.sum(),len(np.unique(a['mesh'][use])))==((24224,9) if key=='locked' else (6254,7))
            y=np.load(folder/('answers.npy' if key=='locked' else 'second-labels.npy'))[use];g=a['mesh'][use]
            ref=a['scores'][:,2];n=round(use.sum()*1375/85545);truth=a['scores'][:,3];dip=a['dip'].min(1)
        else:
            use=a['use'];y=a['ref'];g=a['group'][use];n=int(a['n'])
            ref=a['relay'];truth=a['score'];dip=a['dip']
        x=span(a['tab'],a['mesh'],ref,a['support'],a['raw'],dip,a['pred'])
        np.testing.assert_allclose(x,truth,atol=1e-6,rtol=1e-6)
        assert np.array_equal(ordering(x[use]),ordering(truth[use]))
        limited=ref+.5*np.clip(x-ref,-.1,.1)
        if key=='second':np.testing.assert_allclose(limited,a['scores'][:,4])
        scores={'Relay':ref[use],'Span':x[use],'Bounded':limited[use]}
        if key in ['locked','second']:
            scores.update(Saddle=a['scores'][use,0],Passage=a['scores'][use,1])
        yield key,n,g,y,scores,a.get('hard',np.zeros(0,int))
def results(folder,verbose=False):
    f=io.StringIO()
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['grid','model','links','definition','reviews','different','same','unknown','new_vs_relay','lost_vs_relay','hard','all_different'])
    for key,n,g,y,scores,h in replay(folder):
        old=ordering(scores['Relay'])
        target=int(np.sum((old<=n)&(y==1)))
        for name,score in scores.items():
            r=ordering(score)
            k=np.sort(r[y==1])[target-1] if target else 0
            for title,b in [('primary',n),('equal hits',int(k))]+[(str(p)+'%',round(len(r)*p/100)) for p in [.5,1,2,5]]:
                sel=r<=b
                counts=[int(np.sum(sel&(y==j))) for j in (1,0,-1)]
                new=np.sum((old>b)&sel&(y==1));lost=np.sum((old<=b)&~sel&(y==1))
                assert sum(counts)==b
                w.writerow([key,name,len(y),title,b,*counts,new,lost,np.sum(sel[h]) if len(h) else '',np.sum(y==1)])
        if verbose:
            r=ordering(scores['Span'])
            diff=(y==1).astype(int)*((r<=n).astype(int)-(old<=n).astype(int))
            change=np.array([diff[g==i].sum() for i in np.unique(g)])
            res=np.random.default_rng(701).choice(change,size=(20000,len(change))).sum(1)
            print(key,'gain / tie / loss',sum(change>0),sum(change==0),sum(change<0),'range',np.quantile(res,[.025,.975]),flush=True)
    return f.getvalue()
def verify():
    if not __debug__:raise ValueError('Run without -O')
    folder=D/'pairs'
    for study in ['lock','second-lock']:
      for name,digest in json.loads((folder/(study+'.json')).read_text())['sha256'].items():
        if study=='second-lock':
            if name=='locked.npz':name='second.npz'
            elif name!='span.py':name='second-'+name
        path=next(p for p in [D/name,folder/name,D/'research'/name] if p.is_file())
        assert hashlib.sha256(path.read_bytes()).hexdigest()==digest,name
    assert results(folder,True)==(D/'metrics.csv').read_text()
    from components import components
    with np.load(D.parent/'Relay'/'seam.npz') as a:
        assert set(a.files)=={'ct','tab'}
        score=rank(a['tab'],components(a['ct'],a['tab']))
        np.testing.assert_allclose(score,np.load(D/'example.npy'),atol=2e-5,rtol=2e-5)
        print('Verified six rankings and',len(score),'CT sample links')
if __name__=='__main__':verify()
