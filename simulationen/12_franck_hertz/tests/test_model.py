import sys,pathlib,math,itertools
import numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from franck_hertz import *
n=0
def check(v,t):
 global n
 assert v,t
 n+=1;print("PASS",t)
for U,G,K,w,gas in itertools.product([0,2,4.9,5,9.8,12,25],[0,1.5,3],[0,.5],[0,.65,1.5],[True,False]):
 # midpoint quadrature independent of interval exact summation; support width zero.
 starts=np.array([0.]) if w==0 else (np.arange(200000)+.5)*w/200000
 A=max(0,U-K);En=starts+A
 if gas:En=En-4.9*np.floor(En/4.9+1e-12)
 approx=np.mean(En>=G-1e-12)
 check(0<=fraction(U,G,K,w,gas)<=1 and abs(fraction(U,G,K,w,gas)-approx)<3e-5,"unabhängige numerische Durchlassquote")
 check(0<=current(U,G,K,w,gas)<=4 and (U>K or current(U,G,K,w,gas)==0),"Stromgrenzen")
for E0,U,G,K,gas in itertools.product([0,.3,1.5],[0,4.9,9.8,12,25],[0,1.5,3],[0,.5],[True,False]):
 x,e,c,ok,end=energy_profile(E0,U,G,K,gas);A=max(0,U-K)
 check(np.all(np.diff(x)>=-1e-12) and np.all(e>=-1e-12),"monotoner Weg, nichtnegative Energie")
 check(abs(exit_energy(E0,U,K,gas)-(E0+A-len(c)*EX))<1e-10,"Energiebilanz")
 check(all(abs(E0+A*t-(j+1)*EX)<1e-10 for j,t in enumerate(c)),"Anregung exakt an Schwelle")
 check(ok==(exit_energy(E0,U,K,gas)>=G-1e-12) and (ok or end<1.25),"Gegenfeld-Grenzfall")
 check(abs(e[-1]-(max(0,exit_energy(E0,U,K,gas)-G) if ok else 0))<1e-10,"Endenergie")
for U in [2,3,7,10,14,18]:
 check(abs(fraction(U,1.5,.5,.65,True)-fraction(U+EX,1.5,.5,.65,True))<1e-12,"Periodizität der normierten Gas-Kennlinie")
v=[current(U,1.5,.5,.65,False) for U in np.linspace(0,25,1001)]
check(np.min(np.diff(v))>=-1e-12,"Vakuum-Kennlinie monoton")
print(n,"passed")
