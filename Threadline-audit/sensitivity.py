"""Evaluate selection effects and repeated regions without changing the model."""
from check_inputs import *
from summarize import stats
from collections import Counter
import csv
def detail():
 rows=list(csv.DictReader(open('real.csv')))
 clean=[];dedup=[];taken=[];sp=[]; nointersect=[]
 original=sum([json.loads((Path(__import__('sources').__file__).parent/name).read_text()) for name in ['sites.json','stress-sites.json']],[])
 centers=[(i,mesh(i)[y,x]) for i,y,x,*_ in original if i in 'BJD']
 for a,r in zip(rows,records(),strict=True):
  i=r[0];g,h,p=get(r)
  mid=p[h].mean(0)
  points=p[nd.binary_dilation(h)]
  lo=np.floor((points.min(0)-40)/2).astype(int)
  hi=np.ceil((points.max(0)+40)/2).astype(int)+1
  keys=list(product(*(range(l//128,(b-1)//128+1) for l,b in zip(lo[::-1],hi[::-1]))))
  if i=='D' and set(keys)&set(sparse_chunks.missing):sp.append(a['case'])
  else: clean.append(a)
  if all(s!=i or np.linalg.norm(mid-b)>=300 for s,b in centers):nointersect.append(a)
  if all(s!=i or np.linalg.norm(mid-b)>=300 for s,b in taken):
   taken.append((i,mid));dedup.append(a)
 print('uses sparse',sp,'excluding',stats(clean))
 print('dedup',stats(dedup))
 print('away from previous evaluation centers',stats(nointersect))
 recast=[a for a in rows if a['native_recast']]
 print('recast',stats([dict(a,native=a['native_recast']) for a in recast]))
 print('passed',stats([a for a in rows if a['passes_guard']=='True']))
 print('n_scans',Counter(a['scroll'] for a in rows))
 print('equal scroll means',np.mean([np.mean([[float(a[k]) for k in ('native','plate','threadline')] for a in rows if a['scroll']==s],0) for s in sorted(set(a['scroll'] for a in rows))],0))
 print('failed guards',[a['case'] for a in rows if a['passes_guard']!='True'])
if __name__=='__main__':detail()
