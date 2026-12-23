import os,sys,math,itertools,unittest
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from bb84 import *
class Test(unittest.TestCase):
 def test_born(self):
  for pb,bit,mb in itertools.product((0,1),repeat=3):
   a=np.radians(angle(pb,bit));b=np.radians(angle(mb,0));v=np.array([np.cos(a),np.sin(a)]);u=np.array([np.cos(b),np.sin(b)]);p=np.dot(v,u)**2
   self.assertAlmostEqual(probabilities(pb,bit,mb)[0],p)
   self.assertAlmostEqual(sum(probabilities(pb,bit,mb)),1)
   self.assertAlmostEqual(p,1-bit if pb==mb else .5)
 def test_no_eve(self):
  rng=np.random.default_rng(413);e=simulate(rng,150000,0);s=statistics(e)
  self.assertEqual(s["errors"],0);self.assertLess(abs(s["sift"]/len(e)-.5),.004);self.assertTrue(np.all(e[:,3]==0));self.assertTrue(np.all(e[:,4:6]==-1))
 def test_eve(self):
  for f in (0,.25,.5,1):
   rng=np.random.default_rng(813);e=simulate(rng,200000,f);s=statistics(e)
   self.assertLess(abs(s["qber"]-f/4),.004);self.assertLess(abs(e[:,3].mean()-f),.004)
 def test_fixed(self):
  for aa,ba,ab in itertools.product((0,1),repeat=3):
   e=simulate(np.random.default_rng(12),10000,0,ab,aa,ba);s=statistics(e)
   self.assertTrue(np.all(e[:,0]==ab) and np.all(e[:,1]==aa) and np.all(e[:,2]==ba))
   self.assertEqual(s["sift"],10000 if aa==ba else 0)
   if aa==ba:self.assertEqual(s["errors"],0)
   else:self.assertTrue(math.isnan(s["qber"]));self.assertLess(abs(e[:,6].mean()-.5),.02)
 def test_sample(self):
  rng=np.random.default_rng(421);e=simulate(rng,100000,1);s=statistics(e)
  ids=disclosed(rng,e,.1);self.assertEqual(len(ids),round(s["sift"]*.1));self.assertEqual(len(ids),len(set(ids)))
  self.assertTrue(np.all(e[ids,1]==e[ids,2]));self.assertLess(abs(sample_qber(e,ids)-.25),.025)
  empty=np.empty((0,7),int);self.assertEqual(len(disclosed(rng,empty,.1)),0);self.assertTrue(math.isnan(sample_qber(empty,np.array([],int))))
 def test_theory(self):
  for a,b in itertools.product((None,0,1),repeat=2):
   ref=sum((1 if aa==bb else 0) for aa in ([0,1] if a is None else [a]) for bb in ([0,1] if b is None else [b]))/((2 if a is None else 1)*(2 if b is None else 1))
   self.assertEqual(expected_sift(a,b),ref)
  # exact enumeration Eve randomly chooses same/opposite basis, wrong bit probability half if opposite.
  self.assertEqual(sum(.5*(0 if b==0 else .5) for b in (0,1)),.25)
if __name__=="__main__":unittest.main(verbosity=2)
