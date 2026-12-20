import unittest, tempfile
from pathlib import Path
import numpy as np
from threadline import Tensor,interpolate,bridge
from propose import locate

class Tests(unittest.TestCase):
    def setUp(self):
        a,b=np.mgrid[-4:5,-4:5]
        self.hole=a*a+b*b<=4
        self.flat=np.stack([60+8*a,60+8*b,60+0*a],-1).astype(float)
        self.masked=self.flat.copy()
        self.masked[self.hole]=-1
        self.field=Tensor(np.zeros((64,)*3),[0,0,0])
    def test_plane(self):
        for method in ['harmonic','plate']:
            np.testing.assert_allclose(interpolate(self.masked,self.hole,method),self.flat,atol=1e-8)
        np.testing.assert_allclose(bridge(self.masked,self.hole,self.field),self.flat,atol=1e-8)
    def test_no_reference_leakage(self):
        g=self.masked.copy()
        g[self.hole]=123456
        self.assertTrue(np.array_equal(bridge(g,self.hole,self.field),bridge(self.masked,self.hole,self.field)))
    def test_rim(self):
        box,h=locate(self.masked,4,4)
        self.assertEqual(h.sum(),13)
        self.assertRaises(ValueError,locate,self.masked,0,0)
        self.assertRaises(ValueError,locate,self.masked,-1,4)
        self.masked[:4,4]=-1
        self.assertRaises(ValueError,locate,self.masked,4,4)
    def test_margin(self):
        self.assertRaises(ValueError,self.field.at,np.array([[0,0,0]]))
    def test_single(self):
        h=np.zeros_like(self.hole)
        h[4,4]=True
        np.testing.assert_allclose(bridge(self.flat,h,self.field),self.flat,atol=1e-8)
    def test_flat_ct_preserves_plate(self):
        g=self.masked.copy()
        g[2,2,2]+=1
        p=bridge(g,self.hole,self.field)
        np.testing.assert_allclose(p,interpolate(g,self.hole),atol=1e-8)
        self.assertTrue(np.array_equal(p[~self.hole],g[~self.hole]))
if __name__=='__main__':unittest.main()
