from screen import *
def test():
    z=[pool(k) for k in ['main','transfer','cal','other']]
    for a,k in zip(z,['main','transfer','cal','other']):a.update(dict(np.load(k+'-mirror.npz')))
    rows=[]
    for cols in zip(*(scores(a) for a in z)):
        w=cols[0][0]
        keep=metric(z[0],cols[0][1])
        if keep[2]<11 or keep[0]<111 or keep[1]>=872:continue
        for name,u in [('echo',.75),('chain',.625),('mirror',.125),('back',-.125)]:
            vals=[metric(a,np.maximum(p[1],a[name]-u)) for a,p in zip(z,cols)]
            rows.append([w,name,u,*vals])
    def merit(k):
        w,_,_,m,t,c,o=k
        return m[0]+t[0]+.4*(c[0]+o[0])-.025*(m[1]+t[1])-.01*(c[1]+o[1])
    good=[r for r in rows if r[3][0]>110 and r[4][0]>43 and r[3][1]<872 and r[4][1]<550 and r[3][2]>=12]
    print('survive',len(good),'of',len(rows))
    print('best',sorted(good,key=merit,reverse=True)[:4])
    print('potential',sorted(rows,key=lambda k:(k[3][2],merit(k)),reverse=True)[:3])
    open('mirror.json','w').write(json.dumps(rows))
if __name__=='__main__':test()
