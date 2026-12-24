import sys,time,pathlib
from PIL import ImageGrab
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import tkinter as tk
from qubit_quantengatter import App,probabilities,LESSONS
import numpy as np
r=tk.Tk();errors=[];r.report_callback_exception=lambda *e:errors.append(e);app=App(r);n=0
def check(v,t):
 global n
 assert v,t
 n+=1;print("PASS",t,flush=True)
def update(t=0):
 end=time.monotonic()+t
 while True:
  r.update()
  if time.monotonic()>=end:break
  time.sleep(.015)
def snap(name):
 update(.1);x,y=r.winfo_rootx(),r.winfo_rooty();w,h=r.winfo_width(),r.winfo_height();ImageGrab.grab(bbox=(x,y,x+w,y+h)).save(pathlib.Path(__file__).parent/(name+".png"));check(not errors and app.canvas.get_tk_widget().winfo_width()>500,"Screenshot "+name)
def entry(k,v):
 e=app.entries[k];e.focus_force();app.vars[k].set(v);e.event_generate("<Return>");update()
update(.1)
check(np.allclose(probabilities(app.rho,"X"),[1,0]),"Start |+>")
for k,v in [("theta","60"),("phi","90"),("gamma","22,5"),("rate","30")]:
 entry(k,v);check(abs(app.p[k]-float(v.replace(",",".")))<1e-9,"Eingabe "+k)
entry("phi","nan");check(app.p["phi"]==90,"NaN abgewehrt")
app.scales["theta"].set(90);update();check(app.p["theta"]==90,"Slider")
app.mixcheck.invoke();update();check(app.v is None and np.allclose(probabilities(app.rho,"X"),[.5,.5]),"Klassisches Gemisch")
app.mixcheck.invoke();app.presets["initial"].invoke();check(app.v is not None,"Präparation")
for k in ["X","Z","H","S"]:
 app.gbuttons[k].invoke();update();check(app.steps[-1]==k,"Gatter "+k)
app.br["X"].invoke();check(app.basis.get()=="X","X-Messbasis")
app.buttons["one"].invoke();check(app.counts.sum()==1,"Eine Messung")
app.buttons["many"].invoke();check(app.counts.sum()==101,"100 Messungen")
app.buttons["play"].invoke();update(.6);app.buttons["play"].invoke();c=app.counts.sum();check(c>101 and not app.running,"Start/Pause")
update(.15);check(app.counts.sum()==c,"Pause stabil")
app.buttons["clear"].invoke();check(app.counts.sum()==0,"Zähler null")
app.buttons["project"].invoke();check(np.max(probabilities(app.rho,"X"))>1-1e-12,"Projektionsmessung")
app.rad["cat"].invoke();update();check(app.labels("Z")==["A","B"] and not app.two,"Katze symbolisch")
app.rad["two"].invoke();update();check(app.two and len(app.rho)==4,"2 Qubits")
app.presets["bell"].invoke();check(np.allclose(probabilities(app.rho,"Z"),[.5,0,0,.5]) and np.allclose(probabilities(app.rho,"X"),[.5,0,0,.5]),"Bell-Versuch")
app.presets["mix"].invoke();check(np.allclose(probabilities(app.rho,"X"),[.25]*4),"Klassisch korreliert")
app.targets[1].invoke();app.gbuttons["X"].invoke();check(app.steps[-1]=="X (Q2)","Zielqubit 2")
app.gbuttons["CNOT"].invoke();check(app.steps[-1]=="CNOT","CNOT")
app.buttons["reset"].invoke();update();check(app.mode.get()=="one" and app.basis.get()=="Z" and app.p["theta"]==90 and app.p["rate"]==20 and not app.mix.get() and app.counts.sum()==0,"Startwerte vollständig")
for w,h in [(1000,690),(1326,722),(1600,900)]:
 r.geometry(f"{w}x{h}+0+0");update(.15)
 for m in ["one","cat","two"]:
  app.rad[m].invoke()
  if m=="two":app.presets["bell"].invoke()
  app.br["X"].invoke();app.sample(500);update();snap(f"QM18_{m}_{w}x{h}")
app.presets["mix"].invoke();app.sample(500);snap("QM18_Klassisch_Korreliert_1600x900")
for i,lesson in enumerate(LESSONS):
 app.lesson.set(lesson[0]);app.lesson_box.event_generate("<<ComboboxSelected>>");update(.05);check(app.status.get()!="","Lernbeispiel "+str(i+1))
 if i==0:check(np.allclose(probabilities(app.rho,"Z"),[.5,.5]) and np.allclose(probabilities(app.rho,"X"),[1,0]),"Superposition")
 if i==1:check(np.allclose(probabilities(app.rho,"Z"),[.5,.5]) and np.allclose(probabilities(app.rho,"X"),[.5,.5]),"Gemisch")
 if i==2:
  app.gbuttons["H"].invoke();check(np.allclose(probabilities(app.rho,"X"),[1,0]),"H auf 0");app.gbuttons["H"].invoke();check(np.allclose(probabilities(app.rho,"Z"),[1,0]),"H zweimal")
 if i==3:app.gbuttons["Z"].invoke();check(np.allclose(probabilities(app.rho,"X"),[0,1]),"relative Phase")
 if i==4:check(np.allclose(probabilities(app.rho,"X"),[.5,0,0,.5]),"Bell-Vergleich")
 if i==5:check(np.allclose(probabilities(app.rho,"X"),[.25]*4),"klassischer Vergleich")
 if i==6:check(app.labels("Z")==["A","B"],"Katze")
 if i in (0,1,2,4,5):snap(f"QM18_Lernbeispiel_{i+1}")
check(not errors,"keine Callback-Ausnahmen")
print(n,"passed");app.close()
