"""Decode one returned local review. No automatic submission or vote counting."""
import sys,json,re
from pathlib import Path
from sources import ROOT
def decode(path):
 r=json.loads(Path(path).read_text('utf8'))
 if not re.fullmatch('[a-f0-9]{12}',r['packet']):raise ValueError('Invalid packet ID')
 key=json.loads((ROOT/('private-key-'+r['packet']+'.json')).read_text())
 rows=r['answers']
 if len(rows)!=len(key) or sorted(str(a['id']) for a in rows)!=sorted(key):raise ValueError('Check case IDs')
 for a in rows:
  v=a['choice']
  if v in ('A','B','C'):v=key[str(a['id'])]['ABC'.index(v)]
  elif v not in ('Tie','Leave open','Uncertain',None):raise ValueError('Invalid vote')
  yield dict(case=a['id'],judgment=v,notes=a['note'])
if __name__=='__main__':print(json.dumps(list(decode(sys.argv[1])),indent=2))
