import sys,pathlib,math,random,numpy as np
from scipy.linalg import expm
from dataclasses import replace
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]));import laser_quantenmodell as m
rng=random.Random(17);cases=[(P,S,dt,v) for P in (0,.5,1.2,2) for S in (0,.15,1,2) for dt in (0,.1,1,10) for v in ([1,0,0],[0,1,0],[0,0,1],[.2,.3,.5])]
for _ in range(120):
 v=np.array([rng.random() for _ in range(3)]);v/=v.sum();cases.append((rng.random()*2,rng.random()*2,rng.random()*15,v))
err=0
for P,S,t,v in cases:
 p=m.Params(pump=P,stim=S);A=np.array([[-P-S,m.R10+S,0],[S,-m.R10-S,m.R21],[P,0,-m.R21]])
 expected=expm(A*t)@v;actual=m.evolve(p,v,t);err=max(err,float(np.max(abs(expected-actual))))
 assert np.allclose(expected,actual,atol=2e-12,rtol=1e-10) and np.min(actual)>=0 and abs(sum(actual)-1)<1e-12
p=m.Params();v=m.evolve(p,[1,0,0],5);assert v[1]>v[0];v2=m.evolve(replace(p,pump=0,stim=0),v,30);assert v2[0]>.999
print(f'FINAL {len(cases)}/{len(cases)} independent matrix-exponential comparisons; max population error {err:g}; inversion and decay confirmed')
