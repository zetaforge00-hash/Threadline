from analyze import *
import itertools,json
def pool(k):
    a=data(k)
    a.update(dict(np.load(k+'-signals.npz')))
    return a
def config(a):
    return [(a[k]-m).clip(-2*s,2*s)/s for k,m,s in [('spread1',1.2,.6),('spread3',1.25,.5),('covgap',1.8,1.7),('lorange',2.5,1.4),('order5',-.9,.9),('dropmax',1.5,1.1)]]
def scores(a):
    x=config(a)
    strengths=[[0]*6]
    for u,v in [(0,2),(1,2),(2,3),(1,3),(0,4),(1,4),(2,4),(2,5),(0,3)]:
        for s,t in itertools.product([.025,.05,.075,.1],[0,.025,.05,.075,.1]):
            z=[0]*6;z[u]=s;z[v]=t if v!=4 else -t
            if z not in strengths: strengths.append(z)
    for w in strengths:
        # minimum high-confidence paired-path score, same physical origin for all budgets
        val=a['r']+sum(c*v for c,v in zip(w,x) if c)
        for offset in [.75,.875]:
            yield (*w,offset),np.maximum(val,a['split']-offset)
def report():
    sets=[pool(k) for k in ['main','transfer','cal','other']]
    rows=[]
    for cols in zip(*(scores(a) for a in sets)):
        w=cols[0][0]
        vals=[metric(a,p[1]) for a,p in zip(sets,cols)]
        rows.append([w,*vals])
    open('screen.json','w').write(json.dumps(rows))
    def merit(k):
        _,m,t,c,o=k
        return (m[0]+t[0]+.5*(c[0]+o[0])-.02*(m[1]+t[1]))
    good=[r for r in rows if r[1][0]>110 and r[2][0]>43 and r[1][1]<872 and r[2][1]<550 and r[1][2]>=11]
    print('survive',len(good),'of',len(rows))
    print('best',sorted(good,key=merit,reverse=True)[:5])
    print('potential',sorted(rows,key=lambda k:(k[1][2],merit(k)),reverse=True)[:3])
if __name__=='__main__':report()
