import sys,pathlib,math,random,numpy as np
from dataclasses import replace
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]));import elektronenbeugung as m
rng=random.Random(5);cases=[m.Params(U=u,L=l,rel=r,plane=g) for u in (1,2,4,10) for l in (8,13.5,20) for r in (False,True) for g in (False,True)]
cases.extend(m.Params(U=rng.uniform(1,10),L=rng.uniform(8,20),rel=bool(rng.randrange(2)),plane=bool(rng.randrange(2))) for _ in range(150))
maxr=maxl=0
for q in cases:
 K=m.E*q.U*1000;momentum=math.sqrt(K*(K+2*m.M*m.C**2))/m.C if q.rel else math.sqrt(2*m.M*K);w=m.H/momentum
 for j,d in enumerate(m.D):
  phi=math.asin(w/(2*d));direction=np.array([math.cos(2*phi),math.sin(2*phi)])
  r=q.L*10*(direction[1]/direction[0] if q.plane else direction[1]);maxr=max(maxr,abs(m.radii(q)[j]-r));maxl=max(maxl,abs(float(m.inverse(q,r,j))-w));assert abs(m.radii(q)[j]-r)<1e-10 and abs(float(m.inverse(q,r,j))-w)<1e-22
assert np.isnan(m.inverse(m.Params(L=8),81,0));assert abs(m.D[0]/m.D[1]-math.sqrt(3))<.001
print(f'FINAL {len(cases)}/{len(cases)} independent cases, {len(cases)*2} rings, max radius {maxr:g} mm, max lambda {maxl:g} m')
