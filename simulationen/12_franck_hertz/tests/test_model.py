import sys,pathlib,itertools
import numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from franck_hertz import *
n=0;worst=0.;convergence=0.
def check(v,t):
 global n
 assert v,t
 n+=1;print("PASS",t)
rng=np.random.default_rng(20261224)
# Independent direct simulation of exact continuous exponential collision distances.
def monte(U,G,K,w,gas,count=160000):
 A=max(0.,U-K);E=rng.beta(2,2,count)*w;pos=np.zeros(count);N=np.zeros(count,int);active=np.ones(count,bool)
 if gas and A>0:
  for j in range(1,1+int((A+w)/EX)):
   pos=np.maximum(pos,(j*EX-E)/A)+rng.exponential(FREE_PATH,count)
   active&=pos<=1;N+=active
 return np.mean(E+A-EX*N>=G-1e-12)
for U,G,K,w,gas in itertools.product([0,2,4.9,6.25,9.8,11.15,16.05,25,28],[0,1.5,3],[0,.5],[0,.65,1.5],[True,False]):
 f=fraction(U,G,K,w,gas)
 approx=monte(U,G,K,w,gas)
 worst=max(worst,abs(f-approx))
 check(0<=f<=1 and abs(f-approx)<.012,"unabhängiger kontinuierlicher Stoßweg / Durchlassquote")
 check(0<=current(U,G,K,w,gas)<=supply(U,K)+1e-12 and (U>K or current(U,G,K,w,gas)==0),"Stromgrenzen")
 if gas:
  fine=float(fractions([U],G,K,w,gas,steps=640)[0])
  convergence=max(convergence,abs(f-fine))
  check(abs(f-fine)<.01,"Gitterverfeinerung")
for E0,U,G,K,gas,seed in itertools.product([0,.3,1.5],[0,4.9,9.8,12,25],[0,1.5,3],[0,.5],[True,False],[0,19]):
 x,e,c,ok,end=energy_profile(E0,U,G,K,gas,seed);A=max(0,U-K);en=exit_energy(E0,U,K,gas,seed)
 check(np.all(np.diff(x)>=-1e-12) and np.all(e>=-1e-12),"monotoner Weg, nichtnegative Energie")
 check(abs(en-(E0+A-len(c)*EX))<1e-10,"Energiebilanz")
 check(all(E0+A*t-(j+1)*EX>=-1e-10 for j,t in enumerate(c)),"Anregung erst ab Schwelle")
 check(ok==(en>=G-1e-12) and (ok or end<1.25),"Gegenfeld-Grenzfall")
 check(abs(e[-1]-(max(0,en-G) if ok else 0))<1e-10,"Endenergie")
u,v=curve(1.5,.5,1.5,False)
check(np.min(np.diff(v))>=-1e-12,"Vakuum-Kennlinie monoton")
u,v=curve(1.5,.5,1.5,True)
mins=np.where((v[1:-1]<v[:-2])&(v[1:-1]<v[2:])&(u[1:-1]>4))[0]+1
check(len(mins)==5 and np.all(v[mins]>.1),"Standardkennlinie: 5 Minima, kein periodischer Nullstrom")
check(np.allclose(np.diff(u[mins]),EX,atol=.11),"Minimaabstände ca. 4,9 V")
check(np.all(np.diff(v[mins])>0),"Steigende Minima durch endliche freie Wege")
peaks=peak_indices(u,v)
check(len(peaks)==5 and np.allclose(np.diff(u[peaks]),EX,atol=.11),"Standardkennlinie: fünf erkennbare Maxima und Abstände ca. 4,9 V")
check(np.all(peaks<mins) and np.all(mins[:-1]<peaks[1:]),"Abwechselnde Strommaxima und -minima")
check(np.all(np.diff(v[peaks])>0),"Ansteigende Maxima ohne vorzeitige Sättigung")
check(np.all(np.diff(v[peaks]-v[mins])>0),"Zunehmende absolute Wellenhöhe")
check(v[-1]>v[peaks[-1]] and v[-1]>v[mins[-1]],"Erneuter Stromanstieg nach fünftem Minimum")
for j in range(1,11):
 check(abs(supply(2*j,.5)-I_REF*((2*j-.5)/25)**1.5)<1e-12,"Normierte steigende Emissionshülle")
check(len(peak_indices(*curve(0,.5,1.5,True)))==0,"Keine künstlichen Maxima ohne Gegenfeld")
print("Maxima (V, nA):",list(zip(u[peaks].tolist(),v[peaks].tolist())))
print("Minima (V, nA):",list(zip(u[mins].tolist(),v[mins].tolist())))
print(n,"passed; max Monte-Carlo-Abweichung",worst,"max Gitterabstand",convergence)
