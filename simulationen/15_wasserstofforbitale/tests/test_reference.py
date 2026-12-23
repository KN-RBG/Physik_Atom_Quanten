from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.parent))
import wasserstofforbitale as m
import numpy as np
from scipy.special import eval_genlaguerre,sph_harm_y
from scipy.integrate import quad
from math import factorial
x,w=np.polynomial.legendre.leggauss(40);phi=np.arange(100)*2*np.pi/100;xx,pp=np.meshgrid(x,phi)
count=0
for n in range(1,5):
 for l in range(n):
  r=np.linspace(0,100,1001);rho=2*r/n
  ref=(2/n)**1.5*np.sqrt(factorial(n-l-1)/(2*n*factorial(n+l)))*np.exp(-rho/2)*rho**l*eval_genlaguerre(n-l-1,2*l+1,rho)
  assert np.max(abs(m.radial(n,l,r)-ref))<1e-14
  assert abs(quad(lambda r:r*r*m.radial(n,l,r)**2,0,np.inf)[0]-1)<1e-9
  assert abs(quad(lambda r:r**3*m.radial(n,l,r)**2,0,np.inf)[0]-(3*n*n-l*(l+1))/2)<1e-8
  for mm in range(-l,l+1):
   y=m.angular(l,mm,xx,pp);ref=sph_harm_y(l,mm,np.arccos(xx),pp)
   assert np.max(abs(y-ref))<1e-12
   for real in [False,True]:
    y=m.angular(l,mm,xx,pp,real)
    assert abs(np.sum(abs(y)**2*w[None,:])*2*np.pi/100-1)<1e-12
    X,Y,Z,R=m.sample(n,l,mm,real,5000,1)
    assert np.max(abs(np.sqrt(X*X+Y*Y+Z*Z)-R))<1e-10
    assert abs(np.mean(R)-(3*n*n-l*(l+1))/2)<.06*(3*n*n-l*(l+1))/2
    count+=1
assert abs(m.psi(1,0,0,np.array(0.),np.array(0.),np.array(0.))-1/np.sqrt(np.pi))<1e-12
assert abs(m.radial(2,0,2))<1e-12
assert abs(m.psi(2,1,1,np.array(0.),np.array(1.),np.array(0.),True))<1e-12
print(count,'orbital and sampling groups; 10 radial normalization and moment groups; 3 known values')
