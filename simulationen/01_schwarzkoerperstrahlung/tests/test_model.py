import os,sys,math,unittest,itertools
from decimal import Decimal,localcontext
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from schwarzkoerperstrahlung import *
class Test(unittest.TestCase):
 def test_decimal(self):
  with localcontext() as ctx:
   ctx.prec=45
   h=Decimal("6.62607015e-34");c=Decimal(299792458);k=Decimal("1.380649e-23")
   for T,q in itertools.product((300,1000,3000,5772,10000),(.05,.38,.55,.78,1,10,100)):
    l=Decimal(str(q))*Decimal("1e-6");t=Decimal(T)
    ref=2*h*c*c/l**5/((h*c/l/k/t).exp()-1)
    self.assertTrue(math.isclose(float(planck_l(float(l),T)),float(ref),rel_tol=2e-12,abs_tol=1e-290))
 def test_transform(self):
  for T,q in itertools.product((300,1000,5800,10000),(.1,.38,.55,.78,1,5,50)):
   l=q*1e-6;nu=C/l
   self.assertTrue(math.isclose(float(planck_l(l,T)),float(planck_n(nu,T))*C/l**2,rel_tol=2e-13,abs_tol=1e-100))
   self.assertTrue(math.isclose(float(spectral(q,T)),float(spectral(nu/1e12,T,1))*C/l**2*1e-18,rel_tol=2e-13,abs_tol=1e-100))
 def test_integral(self):
  for t in (300,1000,3000,5772,10000):
   q=np.geomspace(1e-10,.8,100000)
   P=np.pi*np.trapezoid(planck_l(q,t),q)
   self.assertTrue(math.isclose(P,exitance(t),rel_tol=1e-7))
   n=np.geomspace(1e5,1e18,100000)
   self.assertTrue(math.isclose(np.pi*np.trapezoid(planck_n(n,t),n),exitance(t),rel_tol=1e-7))
 def test_peak(self):
  for t in (300,1000,3000,5772,10000):
   for mode in (0,1):
    p=peak(t,mode);v=spectral(p,t,mode)
    self.assertGreater(v,spectral(p*.999,t,mode));self.assertGreater(v,spectral(p*1.001,t,mode))
    self.assertTrue(math.isclose(peak(t,0)*t,2897.771955,rel_tol=1e-8))
   self.assertNotAlmostEqual(C/(peak(t,0)*1e-6)/1e12,peak(t,1),places=3)
 def test_limits(self):
  for t in (300,10000):
   self.assertTrue(math.isclose(planck_l(1,t),rayleigh_l(1,t),rel_tol=3e-5))
   self.assertLess(float(planck_l(10e-9,t)),float(rayleigh_l(10e-9,t))*1e-10)
   self.assertTrue(math.isclose(float(planck_l(10e-9,t)),float(wien_l(10e-9,t)),rel_tol=1e-10,abs_tol=1e-250))
 def test_stefan(self):
  self.assertTrue(math.isclose(SIGMA,5.670374419e-8,rel_tol=5e-10))
  self.assertAlmostEqual(float(exitance(600)/exitance(300)),16)
 def test_visible(self):
  for T in (300,1200,2700,5772,10000):
   l=np.linspace(380e-9,780e-9,100001);ref=np.pi*np.trapezoid(planck_l(l,T),l)/exitance(T)
   self.assertTrue(math.isclose(visible_fraction(T),ref,rel_tol=2e-6,abs_tol=1e-10))
   self.assertTrue(0<=visible_fraction(T)<=1)
if __name__=="__main__":unittest.main(verbosity=2)
