"""Count each gap once. Include failed guards separately from exportable proposals."""
import csv
import numpy as np
from collections import defaultdict
def stats(rows):
 d=np.array([[float(r[k]) for k in ('native','plate','threadline')] for r in rows])
 assert np.isfinite(d).all()
 return len(d),sum(int(r['size']) for r in rows),*[round(float(v),4) for v in d.mean(0)],*((d[:,:2]>d[:,2,None]).sum(0)).tolist()
if __name__=='__main__':
 rows=list(csv.DictReader(open('real.csv')))
 assert len({r['case'] for r in rows})==len(rows)==81
 ok=[r for r in rows if r['passes_guard']=='True']
 print('gap count, vertices, native, plate, CT, wins vs native, wins vs plate')
 for label,rs in [('raw',rows),('pass',ok),('reject',[r for r in rows if r not in ok]),('strict rim',[r for r in rows if float(r['rim_p90'])<=2]),('neither named inp',[r for r in rows if 'inp' not in r['source']+r['reference']])]:
  if not rs:continue
  print(label,stats(rs))
  for s in sorted(set(r['scroll'] for r in rs)):
   print(s,stats([r for r in rs if r['scroll']==s]))
 print('recast available',sum(bool(r['native_recast']) for r in rows))
 print('over 4',[sum(int(r[k+'_over4']) for r in rows) for k in ['native','plate','threadline']])
 refs=defaultdict(list)
 for r in csv.DictReader(open('all-refs.csv')):refs[r['case']].append([float(r[k]) for k in ('native','plate','threadline')])
 assert len(refs)==len(rows)
 print('average over references per case',np.mean([np.mean(v,0) for v in refs.values()],0))
 for base in ['plate','native']:
  ranked=sorted(rows,key=lambda r:float(r[base])-float(r['threadline']))
  print(base,'worst,best',[(r['case'],r['passes_guard'],r[base],r['threadline']) for r in [ranked[0],ranked[-1]]])
