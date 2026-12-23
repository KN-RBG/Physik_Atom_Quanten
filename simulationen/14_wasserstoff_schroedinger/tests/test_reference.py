import importlib.util,sys,math
from pathlib import Path
import numpy as np
from scipy.linalg import eigh_tridiagonal
s=importlib.util.spec_from_file_location('qm14',Path(__file__).resolve().parents[1]/'wasserstoff_schroedinger.py');m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
err=shapeerr=bohr=0.;cnt=0
for l in range(4):
 r,V,d=m.grid(l);h=m.HSTEP;w,v=eigh_tridiagonal(d,np.full(len(d)-1,-1/h**2),select='i',select_range=(0,4-l),tol=1e-12)
 for j,n in enumerate(range(l+1,6)):
  e=m.eigenvalue(l,n);err=max(err,abs(w[j]-e));bohr=max(bohr,abs(e+1/n**2));p=m.Params(ell=l,n=n,coarse=e*m.RY);q=m.state(p);ref=np.r_[0,v[:,j],0];ref/=math.sqrt(m.integral(ref*ref,r));shapeerr=max(shapeerr,min(np.max(abs(q['u']-ref)),np.max(abs(q['u']+ref))));assert q['nodes']==n-l-1;assert abs(q['residual'])<1e-7;cnt+=1
assert err<1e-10 and shapeerr<2e-6 and bohr<.0002,(err,shapeerr,bohr)
print(f'OK {cnt} independent tridiagonal eigenlevels/functions: energy {err:.5g} Ry, shape {shapeerr:.5g}, analytic energy deviation {bohr:.5g} Ry')
for l,n in ((0,1),(0,2),(1,2)):
 p=m.Params(ell=l,n=n,coarse=m.eigenvalue(l,n)*m.RY);q=m.state(p);r=q['r']
 exact=2*r*np.exp(-r) if n==1 else (r*(2-r)*np.exp(-r/2)/(2*np.sqrt(2)) if l==0 else r*r*np.exp(-r/2)/(2*np.sqrt(6)))
 dif=min(np.max(abs(q['u']-exact)),np.max(abs(q['u']+exact)));assert dif<.0015,dif
print('OK 1s, 2s, 2p analytic reduced radial functions')
coarse=abs(m.eigenvalue(0,1,.05,120)+1);fine=abs(m.eigenvalue(0,1,.025,120)+1);assert coarse/fine>3.9
print(f'OK second-order grid convergence, ratio {coarse/fine:.5g}')
for l in range(4):
 for e in (-1.02,-.6,-.15,-.04,-.026):
  q=m.matching(l,e);assert np.all(np.isfinite(q['trial'])) and np.all(np.isfinite(q['rawlog'])) and np.isfinite(q['residual'])
print('OK 20 finite trial solutions, unnormalized')
print('FINAL 4/4 bestanden')
