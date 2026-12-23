import sys,pathlib,math,itertools
import numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from qubit_quantengatter import *
n=0
def check(v,t):
 global n
 assert v,t
 n+=1;print("PASS",t)
for theta,phi,gamma in itertools.product([0,30,90,150,180],[0,45,90,180,360],[0,60,180,360]):
 r,v=prepare(theta,phi,gamma);a,b=map(math.radians,[theta,phi])
 check(np.isclose(np.vdot(v,v),1) and np.isclose(np.trace(r),1),"Norm und Spur")
 check(np.allclose(bloch(r),[math.sin(a)*math.cos(b),math.sin(a)*math.sin(b),math.cos(a)]),"Bloch-Kugelwinkel unabhängig")
 check(np.allclose(probabilities(r,"Z"),[(1+math.cos(a))/2,(1-math.cos(a))/2]) and np.allclose(probabilities(r,"X"),[(1+math.sin(a)*math.cos(b))/2,(1-math.sin(a)*math.cos(b))/2]),"Born-Regel unabhängige Projektion")
 r0,_=prepare(theta,phi,0);check(np.allclose(r,r0),"globale Phase invariant")
 m,_=prepare(theta,phi,gamma,True);check(np.allclose(probabilities(m,"Z"),probabilities(r,"Z")) and np.allclose(probabilities(m,"X"),[.5,.5]),"klassisches Gemisch")
 for k in ["X","Z","H","S"]:
  U=gate_matrix(k);r2,v2=evolve(r,v,U);aa,bb=v
  vref={"X":[bb,aa],"Z":[aa,-bb],"H":[(aa+bb)/math.sqrt(2),(aa-bb)/math.sqrt(2)],"S":[aa,1j*bb]}[k]
  check(np.allclose(v2,vref) and np.allclose(r2,np.outer(v2,v2.conj())),"Gatter "+k)
for k in range(4):
 v=np.eye(4,dtype=complex)[:,k];r=np.outer(v,v.conj());r2,v2=evolve(r,v,CNOT)
 check(np.argmax(abs(v2))==(k^1 if k>=2 else k),"CNOT Wahrheitstabelle")
 for target in [0,1]:
  _,x=evolve(r,v,gate_matrix("X",target,True));check(np.argmax(abs(x))==k^(2 if target==0 else 1),"X Zielqubit")
r,v=bell();c,_=correlated()
check(np.allclose(v,[1/math.sqrt(2),0,0,1/math.sqrt(2)]),"Bell-Zustand")
check(np.allclose(probabilities(r,"Z"),[.5,0,0,.5]) and np.allclose(probabilities(r,"X"),[.5,0,0,.5]),"Bell Korrelation Z/X")
check(np.allclose(probabilities(c,"Z"),[.5,0,0,.5]) and np.allclose(probabilities(c,"X"),[.25]*4),"klassisch korreliert vs Bell")
check(np.allclose(bloch(r),[0,0,0]) and np.isclose(np.trace(r@r),1),"lokal gemischt, global rein")
for dim,basis in itertools.product([2,4],["Z","X"]):
 r=np.eye(dim)/dim
 for k in range(dim):
  p,v=project_measurement(r,basis,k);check(np.allclose(probabilities(p,basis),np.eye(dim)[k]),"Projektionsmessung")
print(n,"passed")
