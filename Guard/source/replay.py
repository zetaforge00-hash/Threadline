"""Replay the first-scan comparison using saved samples. No network or CT download."""
from pathlib import Path
import csv,hashlib,json
import numpy as np
from guard import anchored
d=Path(__file__).resolve().parents[1]
e=d/'evidence'
def check(test):
 if not test:raise ValueError('Inconsistent evidence')
def read(n):return list(csv.DictReader((d/n).open()))
locked=json.loads((d/'frozen.json').read_text())
for path in [d/'source'/'guard.py',d/'Protocol.md']:
 check(hashlib.sha256(path.read_bytes()).hexdigest()==locked[path.name])
samples={r['key']:np.array(r['rescan'],dtype='f') for r in json.loads((e/'remaining.json').read_text())}
records={r['key']:r for r in read('results.csv') if r['policy']=='guard'}
allcases=read('export-policy.csv')
check(len(allcases)==367 and len(samples)==291)
metrics=[];veto=0
for row in allcases:
 k=row['key']
 original=e/'frozen'/(k+'.npz')
 check(hashlib.sha256(original.read_bytes()).hexdigest()==locked[k])
 with np.load(e/(k+'.npz'),allow_pickle=False) as a:
  h=a['mask'];initial=a['initial'];final=a['final'];weak=a['weak'];p=a['peak']
  n=int(h.sum())
  check(np.array_equal((p[:n]<np.quantile(p[n:],.05)),(initial&1)>0))
  with np.load(original,allow_pickle=False) as frozen:
   check(np.array_equal(initial,frozen['flags']) and np.array_equal(p,frozen['peak']))
  keep=initial==0
  check(np.array_equal(keep,a['keep']))
  allow=np.zeros_like(h);allow[h]=keep&~weak
  check(np.array_equal(anchored(h,allow)[h],final==0))
  check(int((final==0).sum())==int(row['eligible']))
  if k=='J03-12':
   check(not (final==0).any());continue
  veto+=int((weak&keep).sum())
  if k not in samples:continue
  v=samples[k]
  check(np.array_equal(weak,v[:n]<np.quantile(v[n:],.05)))
  values=[n,int(keep.sum()),int(weak.sum()),int((weak&keep).sum())]
  check(values==[int(records[k][j]) for j in ('n','kept','weak','remaining')])
  metrics.append(values+[keep.sum()*weak.mean()])
s=np.sum(metrics,axis=0)
check(list(s[:4])==[14591,7805,1301,80] and veto==98)
print('All 367 masks verified. Held-out points, retained, weak, still weak, random expectation')
print(s)
