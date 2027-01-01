from analyze import *
def dataset(k):
    a=data(k);a.update(dict(np.load(k+'-star.npz')))
    return a
def sweep(a,main=False):
    y=a['ref'];h=a['hard'];n=a['n']
    m={}
    for start in ['r','p','s']:
        v=a[start]
        cut=np.partition(v,-n)[-n]
        for j in (['prior','cross','path','lo','std','drop','valley','cov','visible','lift','order','exposure','length','lattice','boundary','incident']+[i+j for i in ['path','cov','order','prior','cross','lo','spread','valley','drop'] for j in ['max','pool','both','gap','min','range','1','3','5','dev1','dev3','dev5']]):
            x=a[j];z=(x-np.median(x[v>=cut]))/max(.1,np.std(x[v>=cut]))
            z=z.clip(-2,2)
            for w in [.025,.05,.1,-.025,-.05,-.1]:
                u=v+w*z
                top=np.argpartition(u,-n)[-n:];hit=int((y[top]==1).sum());same=int((y[top]==0).sum())
                hard=int(np.isin(h,top).sum()) if len(h) else 0
                m[(start,j,w)]=[hit,same,hard]
    return m
if __name__=='__main__':
 import json
 allr=[]
 for k in ['main','transfer','other','cal']:
    a=dataset(k);allr.append(sweep(a))
    print(k,'done',flush=True)
 rows=[[key]+[v[key] for v in allr] for key in allr[0]]
 open('bench.json','w').write(json.dumps(rows))
 def key(r):
    _,a,b,c,d=r
    return a[0]+b[0]+.4*c[0]+.4*d[0]-.03*(a[1]+b[1])+.3*a[2]
 print('best',sorted([r for r in rows if r[1][1]<=872 and r[2][1]<=550],key=key,reverse=True)[:5])
 print('stable',sorted([r for r in rows if r[1][2]>=8 and r[2][0]>=43 and r[1][1]<=872],key=key,reverse=True)[:4])
