import os,sys,math,itertools,unittest
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from quantenradierer import *
class Test(unittest.TestCase):
 def test_jones(self):
  for a,b,t,phase in itertools.product((0,15,45,90,135,180),(0,30,90,180),(0,45,90,135,180),(-180,0,45,180)):
   x=np.linspace(-3,3,121);p,q,r=densities(x,a,b,t,phase)
   va=np.array([math.cos(math.radians(a)),math.sin(math.radians(a))]);vb=np.array([math.cos(math.radians(b)),math.sin(math.radians(b))])
   J=(va[:,None]+vb[:,None]*np.exp(1j*(2*np.pi*x+math.radians(phase))))/math.sqrt(12)
   e=np.array([math.cos(math.radians(t)),math.sin(math.radians(t))]);e2=np.array([-e[1],e[0]])
   np.testing.assert_allclose(q,np.abs(e@J)**2,atol=2e-15);np.testing.assert_allclose(r,np.abs(e2@J)**2,atol=2e-15)
   np.testing.assert_allclose(p,np.sum(np.abs(J)**2,axis=0),atol=2e-15)
 def test_normalization(self):
  for a,b,t in itertools.product((0,45,90),(0,45,90,180),(0,45,90,135)):
   p,q,r=densities(X,a,b,t,31);Pp,Pm=channel_prob(a,b,t)
   self.assertAlmostEqual(p.sum()*.01,1);self.assertAlmostEqual(q.sum()*.01,Pp);self.assertAlmostEqual(r.sum()*.01,Pm)
   self.assertAlmostEqual(Pp+Pm,1)
 def test_eraser(self):
  p,q,r=densities(np.array([0,.5]),0,90,45,0)
  np.testing.assert_allclose(p,[1/6,1/6]);np.testing.assert_allclose(q,[1/6,0],atol=1e-14);np.testing.assert_allclose(r,[0,1/6],atol=1e-14)
  p2,q2,r2=densities(np.array([0,.5]),0,90,135,0)
  np.testing.assert_allclose(q2,r,atol=1e-14);np.testing.assert_allclose(r2,q,atol=1e-14)
 def test_no_signalling(self):
  x=np.linspace(-3,3,701)
  for a,b in itertools.product((0,40,90),(0,35,90,180)):
   p0,*_=densities(x,a,b,0,20)
   for theta in (15,45,90,135,180):
    p,*_=densities(x,a,b,theta,20);np.testing.assert_allclose(p,p0,atol=2e-15)
 def test_visibility(self):
  for a,b in itertools.product((0,45,90),(0,15,45,90,135,180)):
   v,vp,vm,d=visibility(a,b,45);self.assertAlmostEqual(v*v+d*d,1);self.assertTrue(0<=vp<=1+1e-13 and 0<=vm<=1+1e-13)
 def test_dark_channel(self):
  p,q,r=densities(X,0,0,90,0);self.assertLess(q.max(),1e-30);self.assertAlmostEqual(channel_prob(0,0,90)[0],0)
 def test_samples(self):
  rng=np.random.default_rng(413);x,y,c=sample_events(rng,150000,0,90,45,0)
  self.assertLess(abs(np.mean(c==0)-.5),.005);self.assertLess(abs(np.mean(np.cos(2*np.pi*x))),.01)
  self.assertLess(abs(np.mean(np.cos(2*np.pi*x[c==0]))-.5),.01);self.assertLess(abs(np.mean(np.cos(2*np.pi*x[c==1]))+.5),.01)
 def test_ring_mapping(self):
  x=np.linspace(XMIN,XMAX,601);az=np.linspace(0,1,601)
  ux,uy=ring_coordinates(x,az)
  np.testing.assert_allclose(ring_to_phase(ux*ux+uy*uy),x,atol=5e-15)
  # Area fraction r^2 is uniform for a flat unconditional distribution,
  # and angular coordinate does not enter the radial intensity.
  rng=np.random.default_rng(413);u,a,c=sample_events(rng,150000,0,90,45,0)
  sx,sy=ring_coordinates(u,a)
  self.assertLess(abs(np.mean(sx*sx+sy*sy)-.5),.004)
  self.assertLess(abs(np.mean(sx)),.004)
  mask=np.linspace(0,1,501)
  total,plus,minus=densities(ring_to_phase(mask),0,90,45,0)
  np.testing.assert_allclose(total,plus+minus,atol=2e-15)
  self.assertLess(np.max(total)-np.min(total),1e-14)
  self.assertGreater(np.max(plus)-np.min(plus),.16)
if __name__=="__main__":unittest.main(verbosity=2)
