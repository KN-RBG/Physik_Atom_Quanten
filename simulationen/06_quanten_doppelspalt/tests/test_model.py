import sys,pathlib,math
import numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from quanten_doppelspalt import *
n=0
def check(v,t):
 global n
 assert v,t
 n+=1;print("PASS",t)
for U in [20,150,500,2000]:
 lam=electron_lambda(U);p=H/lam
 check(math.isclose(math.hypot(p*C,M*C*C)-M*C*C,E*U,rel_tol=1e-10),"relativistische Energie-Impuls-Relation")
for lam in [400e-9,550e-9,electron_lambda(150)]:
 for b1,b2,d in [(30e-6,30e-6,150e-6),(8e-6,60e-6,80e-6),(8e-6,8e-6,400e-6)]:
  if lam<1e-9:b1,b2,d=b1*1e-3,b2*1e-3,d*1e-3
  L=1.;x=np.linspace(-2*lam*L/b1,2*lam*L/b1,61)*1000
  a,b=quantum_components(x,lam,b1,b2,d,L)
  # Independent numerical integration of each rectangular aperture in its signed transverse coordinate.
  u=x*1e-3/(lam*L);z1=np.linspace(-d/2-b1/2,-d/2+b1/2,12001);z2=np.linspace(d/2-b2/2,d/2+b2/2,12001)
  aa=np.trapezoid(np.exp(-2j*np.pi*u[:,None]*z1),z1,axis=1)/d
  bb=np.trapezoid(np.exp(-2j*np.pi*u[:,None]*z2),z2,axis=1)/d
  check(np.allclose(a,aa,atol=2e-7) and np.allclose(b,bb,atol=2e-7),"numerische Aperturintegration")
  check(np.allclose(quantum_raw(x,lam,b1,b2,d,L),abs(aa+bb)**2,atol=2e-7),"kohärente Intensität")
  check(np.allclose(quantum_raw(x,lam,b1,b2,d,L,which=True),abs(aa)**2+abs(bb)**2,atol=2e-7),"Wegmarkierung")
  check(np.allclose(quantum_raw(x,lam,b1,b2,d,L,"left"),abs(aa)**2,atol=2e-7),"Einzelspalt")
  if b1==b2:check(quantum_raw(1000*lam*L/(2*d),lam,b1,b2,d,L)<1e-28,"destruktive Interferenz")
x=np.linspace(-100,100,10001);a=classical_raw(x,4,5,20,1,"left");b=classical_raw(x,4,5,20,1,"right")
check(np.allclose(classical_raw(x,4,5,20,1),a+b),"klassische Mischung")
check(abs(np.trapezoid(a,x)-4)<1e-10 and abs(np.trapezoid(b,x)-5)<1e-10,"klassische Aperturgewichte")
for mode,sp in SP.items():
 p={z[0]:z[-1] for z in sp}
 for sl in ["left","right","both"]:
  for which in [False,True]:
   x,y,m,c,_=distribution(mode,p,sl,which)
   check(np.isclose(np.trapezoid(y,x),1) and np.isclose(np.trapezoid(m,x),1) and np.all(y>=0) and np.all(np.diff(c)>=0),"normierte Detektorwahrscheinlichkeit")
   hit=sample_hits(x,c,60000,np.random.default_rng(42));check(abs(np.mean(hit<0)-np.interp(0,x,c))<.012,"Monte-Carlo-Trefferstatistik")
print(n,"passed")
