from reserve import *
z=[dict(np.load('inspect-'+k+'.npz')) for k in ['main','cal','other']]
def alts(q):
 p=q['p'];h=q['ctxlogit'][:,1];mx=q['ctxp'][:,3];v=-np.logaddexp(0,-q['pred'][:,1]).sum(1);a=q['pred'][:,2].max(1)
 mix=np.clip(mx-p,-2,2)
 for i in [0,.1,.15,.2,.25]:
    for j in [.5,1,1.5]:
        # apply the same local smoothing to a regular link as a boosted one
        for bias in [2,2.125,2.25,2.375,2.5]:
            x=j*(a+bias)+v
            for k,u in enumerate([p,p+i*mix,.5*(p+mx),np.minimum(mx,p+.5)]):
                yield (i,j,bias,k),np.maximum(p+i*mix,u+x)
rows=[]
for row in zip(*(alts(q) for q in z)):
 key=row[0][0]
 a,b,c=[report(q,r[1]) for q,r in zip(z,row)]
 rows.append((key,a,b,c))
print('kept',sorted([r for r in rows if r[1][0]>=9 and r[1][3]==0],key=lambda r:(r[1][1],-r[1][2]),reverse=True)[:3])
print('best',sorted(rows,key=lambda r:(r[1][0],r[1][1],-r[1][2]),reverse=True)[:3])
print('matched',sorted([r for r in rows if r[1][0]>=8 and r[1][3]==0 and r[1][1]>=110],key=lambda r:(r[1][2],-r[1][1]))[:3])
