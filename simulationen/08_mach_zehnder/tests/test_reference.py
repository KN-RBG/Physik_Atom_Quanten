import importlib.util,sys,itertools,math
from pathlib import Path
import numpy as np
s=importlib.util.spec_from_file_location('qm08',Path(__file__).resolve().parents[1]/'mach_zehnder.py');m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
err=0;cnt=0
for phi,u,l,recombine in itertools.product(np.linspace(0,360,361),[False,True],[False,True],[False,True]):
 p=m.Params(phi=phi,upper=u,lower=l,recombine=recombine);a=int(not u);b=int(not l)
 if recombine:
  cross=2*a*b*math.cos(math.radians(phi));q=np.array([(a+b+cross)/4,(a+b-cross)/4,1-(a+b)/2])
 else:q=np.array([a/2,b/2,1-(a+b)/2])
 err=max(err,np.max(abs(q-m.probabilities(p))));cnt+=1
assert err<1e-12
print(f'OK {cnt} independent scalar probability cases, max {err:.5g}')
p=m.Params(upper=True);n=100000;r=np.random.default_rng(42).multinomial(n,m.probabilities(p))/n;assert np.max(abs(r-[.25,.25,.5]))<.01
print('OK 100000 independent statistical events (absorption 50%, each output 25%)')
print('FINAL 2/2 bestanden')
