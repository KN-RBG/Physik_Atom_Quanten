import importlib.util,sys,itertools,math
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
s=importlib.util.spec_from_file_location('qm02',Path(__file__).resolve().parents[1]/'hallwachs.py');m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
err=0;cnt=0
for lam,charge,glass,intensity in itertools.product([200,254,289,400,550,700],[-1,0,1],[False,True],[0,.5,3]):
 p=m.Params(lam=lam,charge=charge,glass=glass,intensity=intensity);k=1239.8419843320026/lam-4.3;r=intensity if k>0 and not(glass and lam<400) else 0
 def f(t,y):return [r*max(0,1-max(0,y[0])/k) if r else 0]
 ts=np.linspace(0,12,101);sol=solve_ivp(f,[0,12],[charge*5.],t_eval=ts,rtol=1e-10,atol=1e-11,max_step=.1);v=m.voltage(p,ts);err=max(err,float(np.max(abs(v-sol.y[0]))));cnt+=1
 assert np.all(np.diff(v)>=-1e-12);assert np.all(m.escaped_count(p,ts)>=-1e-6)
assert err<2e-6,err
print(f'OK {cnt} independent ODE reference cases × 101 points, max {err:.5g} V')
print('FINAL 1/1 bestanden')
