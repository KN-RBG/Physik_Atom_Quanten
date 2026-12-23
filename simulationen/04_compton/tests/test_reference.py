import sys,pathlib,math,numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from compton import scatter,LC,HC,M
n=0
for w in np.geomspace(1,1000,51):
 for b in np.linspace(0,180,181):
  wp,e,ep,t,px,py=scatter(w,b);r=math.radians(b)
  assert abs(wp-(w+LC*(1-math.cos(r))))<1e-10
  assert abs(ep-e/(1+e/M*(1-math.cos(r))))<1e-8
  assert abs(t-(e-ep))<1e-8
  assert abs((px+ep*math.cos(r))-e)<1e-8 and abs(py+ep*math.sin(r))<1e-8
  assert t>=0 and wp>=w;n+=1
assert scatter(25,0)[3]==0 and abs(scatter(25,180)[0]-25-2*LC)<1e-12
print(f'{n}/{n} kinematische Fälle, 2/2 Grenzfälle')
