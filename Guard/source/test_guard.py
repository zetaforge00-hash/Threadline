import unittest
import numpy as np
from guard import decide,anchored
class TestGuard(unittest.TestCase):
 def setUp(self):
  a,b=np.mgrid[:9,:9]
  self.p=np.stack((20+20*b,20+20*a,np.full(a.shape,60)),-1).astype(float)
  self.h=np.zeros_like(a,bool);self.h[2:7,2:7]=True
  self.ct=np.broadcast_to(np.arange(128,dtype='u1')//10+120,(128,128,128)).copy()
 def test_constant_or_blank(self):
  for fill in [0,80]:
   r=decide(self.p,self.p,self.h,np.full_like(self.ct,fill),np.zeros(3))
   self.assertFalse(r['keep'].any())
 def test_missing_support(self):
  self.ct[25:36,45:56,45:56]=0
  r=decide(self.p,self.p,self.h,self.ct,np.zeros(3))
  self.assertFalse(r['keep'][12])
  self.assertTrue(r['flags'][12]&1)
 def test_island(self):
  m=np.zeros_like(self.h);m[3:5,3:5]=True
  self.assertFalse(anchored(self.h,m).any())
  self.assertTrue(np.array_equal(self.h,anchored(self.h,self.h)))
 def test_changed_rim(self):
  q=self.p.copy();q[1,1,1]+=1
  with self.assertRaises(ValueError):decide(self.p,q,self.h,self.ct,np.zeros(3))
 def test_bounds(self):
  with self.assertRaises(ValueError):decide(self.p,self.p,self.h,self.ct,np.array([250,0,0]))
 def test_weak_midpoint(self):
  self.ct[26:35,46:55,52:59]=0
  r=decide(self.p,self.p,self.h,self.ct,np.zeros(3))
  self.assertTrue(r['flags'][12]&2)
if __name__=='__main__':unittest.main()
