from pathlib import Path
import sys,math
from dataclasses import replace
import numpy as np
from scipy.integrate import solve_ivp
sys.path.insert(0,str(Path(__file__).parent.parent));import photoeffekt as m
h=6.62607015e-34;c=299792458.;e=1.602176634e-19
n=0;worst=0
for material,EA in m.MATERIALS.items():
 for lam in np.linspace(250,750,31):
  p=replace(m.DEFAULT,wavelength=float(lam),material=material)
  exp=max(0,h*c/(lam*1e-9)/e-EA)
  assert abs(m.kinetic(p)-exp)<1e-13
  assert abs(m.frequency(p)-c/(lam*1e-9)/1e14)<1e-13
  for u in [-1,0,.1,.25,.5,1,2,4]:
   expected=(2*.7*(lam/500)*max(0,min(1,1-u/exp))) if exp>1e-12 else 0
   worst=max(worst,abs(float(m.current(p,u))-expected));n+=1
  if exp>.05:
   ts=np.linspace(0,20,21);r=solve_ivp(lambda t,y:[float(m.current(p,y[0]))],(0,20),[0],rtol=1e-10,atol=1e-12,t_eval=ts)
   assert max(abs(r.y[0]-m.hold(p,ts)))<1e-8
assert worst<1e-12
print(n,"independent current values; max error",worst)
checks=[]
def check(s,c):assert c,s;checks.append(s);print("OK",s)
p=m.DEFAULT
check("Current zero at stop",m.current(p,m.kinetic(p))==0)
check("Intensity changes rate not energy",m.kinetic(p)==m.kinetic(replace(p,irradiance=10)) and m.saturation(p)>m.saturation(replace(p,irradiance=10)))
check("Aperture area quadratic",np.isclose(m.saturation(replace(p,aperture=50)),m.saturation(p)/4))
check("Dark/closed/no irradiance zero current",all(m.saturation(replace(p,**d))==0 for d in [dict(light=False),dict(aperture=0),dict(irradiance=0)]))
check("Below threshold no measurement",m.measured(replace(p,wavelength=750)) is None)
check("Potential tends to stop",np.isclose(m.hold(p,1e3),m.kinetic(p)))
check("Holding time zero",m.hold(p,0)==0)
pts=[(m.frequency(replace(p,wavelength=w)),m.measured(replace(p,wavelength=w))) for w in [300,350,400,450,500]]
hh,ea=m.fit(pts);check("Rounded virtual measure recovers h, EA",abs(hh/h-1)<.01 and abs(ea-m.MATERIALS[p.material])<.03)
print(len(checks),"edge groups")
