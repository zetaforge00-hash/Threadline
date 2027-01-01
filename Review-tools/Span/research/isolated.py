from screen import *
def extra(a):
    penalty=a['lift']-a['dropmax']
    return [penalty+.25*a['drop']+.5,penalty+.75,penalty+.25*a['drop']+.5+0.5*a['exposure'],penalty+.5*a['drop']+.25]
def trials():
    z=[pool(k) for k in ['main','transfer','cal','other']]
    for a,k in zip(z,['main','transfer','cal','other']):a.update(dict(np.load(k+'-mirror.npz')))
    rows=[]
    aux=[extra(a) for a in z]
    for cols in zip(*(scores(a) for a in z)):
        w=cols[0][0]
        main=metric(z[0],np.maximum(cols[0][1],z[0]['echo']-.75))
        if main[2]<12 or main[0]<110 or main[1]>=872:continue
        vals=[np.maximum(a['echo']-.75,p[1]) for a,p in zip(z,cols)]
        for i in range(len(aux[0])):
            g=[metric(a,np.maximum(v,x[i])) for a,v,x in zip(z,vals,aux)]
            rows.append([w,i,*g])
    def merit(k):
        w,_,m,t,c,o=k
        return m[0]+t[0]+.4*(c[0]+o[0])-.025*(m[1]+t[1])-.01*(c[1]+o[1])
    good=[r for r in rows if r[2][0]>110 and r[3][0]>43 and r[2][1]<872 and r[3][1]<550 and r[2][2]>=13]
    print('survive',len(good),'of',len(rows))
    print('best',sorted(good,key=merit,reverse=True)[:3])
    print('potential',sorted(rows,key=lambda k:(k[2][2],merit(k)),reverse=True)[:2])
    open('isolated.json','w').write(json.dumps(rows))
if __name__=='__main__':trials()
