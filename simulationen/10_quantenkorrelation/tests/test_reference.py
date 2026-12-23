import sys,pathlib,math,itertools,numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from quantenkorrelation import *
n=0
for a in range(0,181,3):
 for b in range(0,181,3):
  p=probabilities(a,b);z=math.radians(a-b);ref=np.array([math.cos(z)**2,math.sin(z)**2,math.sin(z)**2,math.cos(z)**2])/2
  assert np.allclose(p,ref,atol=1e-14) and abs(p.sum()-1)<1e-14 and abs(p[0]+p[1]-.5)<1e-14 and abs(p[0]+p[2]-.5)<1e-14;n+=1
for a0,a1,b0,b1 in itertools.product((-1,1),repeat=4):assert abs(np.dot([a0*b0,a0*b1,a1*b0,a1*b1],SIGN))==2
rng=np.random.default_rng(42)
for i in range(5):
 o,g=simulate(rng,300000,i,20,60);counts=np.bincount(o,minlength=4)/len(o);assert abs(counts[0]+counts[1]-.5)<.004 and abs(counts[0]+counts[2]-.5)<.004
 if i==0:assert np.max(abs(counts-.25))<.004
 if i==1:assert counts[1]==counts[2]==0
 if i==2:assert np.max(abs(counts-probabilities(20,60)))<.004
 if i>=3:
  assert np.max(abs(np.bincount(g,minlength=4)/len(o)-.25))<.004
  cnt=np.zeros((4,4),int);np.add.at(cnt,(g,o),1);s=np.dot(correlation(cnt),SIGN);assert abs(s-(2 if i==3 else 2*math.sqrt(2)))<.025
print(f'{n}/{n} Winkelpaare; 16/16 deterministische lokale CHSH-Strategien; 5/5 Stichproben zu 300.000 Paaren')
