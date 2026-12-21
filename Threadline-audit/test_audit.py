"""Offline checks of geometry, locked sample, aggregate metrics and blind data."""
from cross import *
from scipy.spatial import cKDTree
import unittest,csv,re,hashlib
from prepare import records
def flat(z):
 s=Surface.__new__(Surface)
 a,b=np.mgrid[:7,:7]*20.
 s.g=np.stack([a,b,0*a+z],axis=-1)
 s.idx=np.argwhere((s.g>0).all(2))
 s.tree=cKDTree(s.g[tuple(s.idx.T)])
 return s
class Audit(unittest.TestCase):
 def test_signed_distance(self):
  ref=flat(80.)
  pts=np.array([[55.,48.,78.],[49.,55.,86.],[40.,40.,80.]])
  np.testing.assert_allclose(ref.offsets(pts,np.tile([0.,0.,1.],(3,1))),[2,-6,0])
  np.testing.assert_allclose(ref.offsets(pts,np.tile([0.,0.,-1.],(3,1))),[-2,6,0])
 def test_missing_triangle(self):
  ref=flat(80.)
  ref.g[3,3]=-1.
  d=ref.offsets(np.array([[60.,60.,80.]]),np.array([[0.,0.,1.]]))
  self.assertFalse(np.isfinite(d).any())
 def test_csv(self):
  with open('real.csv') as f:rows=list(csv.DictReader(f))
  self.assertEqual(len(rows),81)
  self.assertEqual(sum(int(r['size']) for r in rows),2961)
  self.assertEqual(sum(r['passes_guard']=='True' for r in rows),77)
  for a,r in zip(rows,records(),strict=True):
   self.assertEqual((a['source'],int(a['row']),int(a['col']),a['reference']),(r[1],r[2],r[3],r[5]))
  for k,mean,wins in [('native',3.4185,69),('plate',1.8412,53),('threadline',1.6558,0)]:
   self.assertAlmostEqual(np.mean([float(a[k]) for a in rows]),mean,places=4)
   self.assertEqual(sum(float(a['threadline'])<float(a[k]) for a in rows),wins)
 def test_view(self):
  page=Path('Blind-review.html').read_text(encoding='utf8')
  data,code=re.search("const cards=(.+?), packet='([a-f0-9]+)'",page).groups()
  self.assertEqual(hashlib.sha256(data.encode()).hexdigest()[:12],code)
  panels=json.loads(data)
  self.assertEqual(sorted(c['id'] for c in panels),[4,16,20,21,22,25,39,54,69])
  self.assertTrue(all(len(c['uv'])==3 and all(len(f['lines'])==3 for f in c['frames']) for c in panels))
  for key in ('native','threadline','plate'):self.assertNotIn('"'+key+'"',data)
if __name__=='__main__':unittest.main()
