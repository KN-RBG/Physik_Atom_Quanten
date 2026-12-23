import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.parent))
import unbestimmtheitsrelation as m
import numpy as np
from scipy.integrate import quad
count=0
for w in [.15,.7,3]:
 for k in [-12,0,12]:
  for chirp in [-3,0,3]:
   p=m.Parameters(w,k,chirp)
   x=np.linspace(-10*w,10*w,10001); psi=m.gaussian_psi(x,p); d=abs(psi)**2
   assert abs(np.trapezoid(d,x)-1)<1e-10
   assert abs(np.trapezoid(d*x*x,x)-w*w)<1e-9
   sk=np.sqrt(1+chirp**2)/(2*w)
   q=np.linspace(k-10*sk,k+10*sk,10001);d=m.gaussian_density(q,p)
   assert abs(np.trapezoid(d,q)-1)<1e-10
   assert abs(np.trapezoid((q-k)**2*d,q)-sk**2)<1e-8
   assert abs(m.gaussian_stats(p)[1]-sk)<1e-12
   kk,f=m.fourier_fft(m.MODES[0],p)
   exact=m.gaussian_density(kk,p)
   assert np.max(abs(f-exact))<2e-6
   count+=1
for w in [.15,.7,3]:
 p=m.Parameters(w,2,0)
 assert abs(quad(lambda x:abs(m.slit_psi(x,p))**2,-w/2,w/2)[0]-1)<1e-10
 assert abs(quad(lambda x:x*x*abs(m.slit_psi(x,p))**2,-w/2,w/2)[0]-w*w/12)<1e-10
 assert m.slit_density(2+2*np.pi/w,p)<1e-28
 def partial(n):return quad(lambda q:q*q*m.slit_density(q+2,p),-n*2*np.pi/w,n*2*np.pi/w,limit=300)[0]
 assert abs(partial(10)/partial(1)-10)<1e-7
 k,f=m.fourier_fft(m.MODES[1],p)
 assert np.max(abs(f-m.slit_density(k,p)))<.003
 count+=1
print(count,'independent model parameter groups')
