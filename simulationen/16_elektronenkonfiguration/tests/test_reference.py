import sys,pathlib,itertools,math
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from elektronenkonfiguration import *
# independently tabulated expected subshell occupancies for first 36 atoms
for z in range(1,37):
 c=configuration(z);assert sum(c.values())==z
 target=[min(z,2),max(0,min(z-2,2)),max(0,min(z-4,6)),max(0,min(z-10,2)),max(0,min(z-12,6)),max(0,min(z-18,2)),max(0,min(z-20,10)),max(0,min(z-30,6))]
 if z in (24,29):target[5]=1;target[6]+=1
 assert list(c.values())==target
 for (_,l),k in c.items():
  a=orbital_occupancy(l,k);assert sum(u+v for u,v in a)==k;assert all(u>=v for u,v in a);assert not any(v for u,v in a) or all(u for u,v in a)
states=[(n,l,m) for n in range(1,6) for l in range(n) for m in range(-l,l+1)];n=0
for i,f in itertools.product(states,repeat=2):
 e,ok,_=transition(i,f);assert math.isclose(e,-13.605693122994/f[0]**2+13.605693122994/i[0]**2,abs_tol=1e-12);assert ok==(i[0]!=f[0] and f[1] in (i[1]-1,i[1]+1) and f[2] in (i[2]-1,i[2],i[2]+1));n+=1
assert transition((2,2,0),(1,0,0))[0] is None
print(f'36/36 Elemente, 288/288 Unterschalen, {n}/{n} Zustandskombinationen; 1/1 ungültige Kombination')
