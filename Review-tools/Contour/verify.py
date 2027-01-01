"""Replay the published comparisons. Use python without -O so checks are enabled."""
from pathlib import Path
import io,csv,json,hashlib,sys
import numpy as np
from contour import contour
from sensitivity import weights
D=Path(__file__).resolve().parent
sys.path[:0]=[str(D.parent/'Span'),str(D.parent/'Relay/source')]
from span import rank,span
from ranking import order
from cards import groups
keys=['main','transfer','other','cal','locked','second','additional','diagonals']

def check_lock():
    for f,h in json.loads((D/'seal.json').read_bytes())['files'].items():
        p=next(p/f for p in [D,D/'pairs',D/'research'] if (p/f).is_file())
        assert hashlib.sha256(p.read_bytes()).hexdigest()==h,f

def source(key):
    fresh=key in keys[-2:]
    folder=(D if fresh else D.parent/'Span')/'pairs'
    a=dict(np.load(folder/(key+'.npz'),allow_pickle=False))
    t=a['tab'];m=a['mesh']
    if 'dist' in a:
        use=a['dist']>5
        sc=a['scores']
        if fresh:
            sc=np.zeros_like(sc)
            for j in np.unique(m):
                sub=m==j
                sc[sub,:4]=rank(t[sub],{k:a[k][sub] for k in ['logit','support','raw','dip','cross','pred']})
        relay,base=sc[:,2],sc[:,3]
        scores={k:s[use] for k,s in zip(['Saddle','Passage','Relay'],sc.T)}
    else:
        use=a['use'];relay=a['relay'];base=a['score']
        scores={'Relay':relay[use]}
    x=span(t,m,relay,a['support'],a['raw'],a['dip'].min(1) if 'dist' in a else a['dip'],a['pred'])
    np.testing.assert_allclose(x,base,atol=1e-6)
    z=contour(t,m,relay,a['pred'],base,use)
    scores.update(Span=base[use],Contour=z[use])
    if fresh:
        sc[:,4]=z
        np.testing.assert_allclose(sc,a['scores'],atol=1e-6,rtol=1e-6)
        for r,s in zip(sc.T,a['scores'].T):np.testing.assert_array_equal(order(r[use]),order(s[use]))
    y=np.load(folder/('answers.npy' if key=='locked' else key+'-labels.npy'))[use] if 'dist' in a else a['ref']
    assert np.isin(y,[-1,0,1]).all() and len(y)==use.sum()
    return m[use],t[use],y,a.get('hard',np.array([],int)),scores

def diagnostic(key,t,y):
    codes=np.load(D/'pairs'/(key+'-corners.npz'))['codes']
    loc=t[:,:6].reshape(-1,2,3)
    idx=(np.rint(loc)-np.floor(loc)).astype(int)@np.array([1,2,4])
    l,r=np.take_along_axis(codes,idx[:,:,None],axis=2)[:,:,0].T
    np.testing.assert_array_equal(np.where((l>0)&(r>0),l!=r,-1),y)
    w=weights(t,codes)
    if key=='main':
        rng=np.random.default_rng(5511)
        for i in [17880,31451,74854]:
            for mode in range(2):
                shifts=rng.uniform(-.5,.5,(200000,1+mode,3))
                j=(np.rint(loc[i]+shifts)-np.floor(loc[i])).astype(int)@np.array([1,2,4])
                a,b=codes[i,0,j[:,0]],codes[i,1,j[:,1]]
                freq=np.bincount(np.where((a>0)&(b>0),a!=b,2),minlength=3)/len(j)
                np.testing.assert_allclose(freq,w[i,mode],atol=.005)
    return w

def results():
    check_lock()
    f=io.StringIO();wr=csv.writer(f,lineterminator='\n')
    wr.writerow(['grid','method','links','budget','reviews','different','same','unknown','gained_vs_span','lost_vs_span','hard','total_different','total_same','different_with_no_match_under_common_shift','expected_different_common_shift','expected_different_independent_shift','vertex_cards'])
    for key in keys:
        mesh,t,y,h,scores=source(key)
        w=diagnostic(key,t,y)
        n=round(len(t)*1375/85545)
        p=order(scores['Span']);goal=sum((p<=n)&(y==1))
        def cards(r,k):return len(groups(t,mesh,r,k))
        cap=cards(p,n)
        for name,x in scores.items():
            r=order(x)
            budgets=[('primary',n)]+([('equal hits',int(np.sort(r[y==1])[goal-1]))] if goal else [])+[(str(i)+'%',round(i*len(t)/100)) for i in [.5,1,2,5]]
            lo,hi=1,min(4*cap,len(r))+1
            while lo+1<hi:
                mid=(lo+hi)//2
                if cards(r,mid)<=cap:lo=mid
                else:hi=mid
            budgets.append(('same card limit',lo))
            for title,b in budgets:
                sel=r<=b
                ref=p<=(n if title in ['equal hits','same card limit'] else b)
                counts=[int(sum(sel&(y==j))) for j in (1,0,-1)]
                assert sum(counts)==b
                added=sum(sel&~ref&(y==1));lost=sum(~sel&ref&(y==1))
                stable=sum(sel&(y==1)&(w[:,0,0]==0))
                wr.writerow([key,name,len(t),title,b,*counts,added,lost,sum(sel[h]) if len(h) else '',sum(y==1),sum(y==0),stable,*w[sel,:,1].sum(0).round(4),cards(r,b)])
                if title=='primary' and name=='Contour':print(key,counts,flush=True)
    return f.getvalue().encode()
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    assert results()==(D/'metrics.csv').read_bytes()
    print('Verified both locks, eight grids, nearest labels, simulated shifts and all metric rows.')
