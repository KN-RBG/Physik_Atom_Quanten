import sys,pathlib,math,numpy as np
from dataclasses import replace
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]));import wasserstoffspektrum as m
N=0;mx=0
for lo in range(1,10):
 for hi in range(lo+1,11):
  d,f,w=m.transition(lo,hi);R=m.RINF*m.M_RATIO/(1+m.M_RATIO);ff=m.C*R*(1/lo**2-1/hi**2);ww=m.C/ff*1e9
  mx=max(mx,abs(w-ww));assert abs(w-ww)<1e-8 and abs(d*m.E-m.H*ff)<1e-30
  for mode in range(3):
   for ein in (0,d/2,d,d+1,16):
    q=m.Params(lower=lo,upper=hi,mode=mode,incoming=ein);ok,ph,rest=m.outcome(q)
    if mode==0:assert ok and abs(ph-d)<1e-12
    elif mode==1:assert ok==(ein==d) and abs(((-ph if ok else 0)+rest)-ein)<1e-10
    else:assert ok==(ein>=d) and abs((d if ok else 0)+rest-ein)<1e-10
    N+=1
# vacuum references rounded from Rydberg relation, not air wavelengths.
for lo,hi,w in [(1,2,121.568),(2,3,656.47),(2,4,486.27),(2,5,434.17),(2,6,410.29),(3,4,1875.6)]:assert abs(m.transition(lo,hi)[2]-w)<.3
print(f'FINAL {N}/{N} transition/energy cases, 45 wavelengths, max wavelength {mx:g} nm; 6 series references')
