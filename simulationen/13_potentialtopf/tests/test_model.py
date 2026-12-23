import os,sys,math,itertools,unittest
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from potentialtopf import *
class Test(unittest.TestCase):
 def test_energy(self):
  for L,n in itertools.product((.1,.5,1,5),range(1,9)):
   ref=(math.pi*(H/(2*math.pi))*n/(L*1e-9))**2/(2*ME*E_CHARGE)
   self.assertAlmostEqual(float(energy(n,L)),ref,places=11)
   self.assertAlmostEqual(float(energy(n,L)/energy(1,L)),n*n)
 def test_ortho(self):
  for L in (.1,.5,5):
   x=np.linspace(0,L,10001)
   for n,m in itertools.product(range(1,9),repeat=2):
    self.assertAlmostEqual(float(np.trapezoid(eigen(x,L,n)*eigen(x,L,m),x)),float(n==m),places=11)
    self.assertEqual(float(eigen(0,L,n)),0);self.assertEqual(float(eigen(L,L,n)),0)
 def test_superposition(self):
  for n,m,p,ph,cycles in itertools.product((1,2,4),(3,5,8),(0,.2,.5,1),(-90,0,180),(0,.25,1.3)):
   L=.5;x=np.linspace(0,L,10001);z=wave(x,L,n,m,p,ph,cycles,True)
   self.assertAlmostEqual(np.trapezoid(abs(z)**2,x),1,places=11)
   u,v=.13,.81;xx=np.linspace(L*u,L*v,10001);ref=np.trapezoid(abs(wave(xx,L,n,m,p,ph,cycles,True))**2,xx)
   self.assertAlmostEqual(interval_probability(L,n,m,p,ph,cycles,True,u,v),float(ref),places=6)
 def test_stationary(self):
  for n in range(1,9):
   x=np.linspace(0,1,101);z=wave(x,1,n,n%8+1,.5,0,0,False)
   np.testing.assert_allclose(abs(z)**2,abs(wave(x,1,n,n%8+1,.5,0,.33,False))**2,atol=1e-13)
 def test_phase(self):
  x=np.linspace(0,1,1001);a=wave(x,1,1,2,.5,0,0,True);b=wave(x,1,1,2,.5,0,.5,True)
  self.assertGreater(float(np.max(abs(abs(a)**2-abs(b)**2))),1)
  np.testing.assert_allclose(abs(a)**2,abs(wave(x,1,1,2,.5,0,1,True))**2,atol=1e-13)
 def test_interval(self):
  for n,m in itertools.product((1,2),(3,4)):
   self.assertAlmostEqual(interval_probability(.5,n,m,.5,45,.8,True,0,1),1)
   self.assertAlmostEqual(interval_probability(.5,n,m,.5,45,.8,True,.3,.3),0)
   self.assertAlmostEqual(interval_probability(.5,n,m,.5,0,0,False,0,.5),.5)
if __name__=="__main__":unittest.main(verbosity=2)
