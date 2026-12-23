import sys,time,pathlib
from PIL import ImageGrab
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import tkinter as tk
from quanten_doppelspalt import App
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
app.buttons["one"].invoke();check(app.total==1,"Einzeltreffer")
app.buttons["many"].invoke();check(app.total==101,"100 Treffer")
for k,v in [("lam","600"),("d","200"),("b1","35"),("b2","25"),("L","1,5")]:
 entry(k,v);check(abs(app.p[k]-float(v.replace(",",".")))<1e-8 and app.total==0,"Eingabe/Reset "+k)
entry("d","nan");check(app.p["d"]==200,"NaN abgewehrt")
app.scales["d"].set(210);update();check(app.p["d"]==210,"Slider")
app.srad["left"].invoke();update();check(app.slits.get()=="left","links")
app.srad["right"].invoke();update();check(app.slits.get()=="right","rechts")
app.srad["both"].invoke();app.whichcheck.invoke();update();check(app.which.get(),"Wegmarkierung")
app.theorycheck.invoke();check(not app.theory.get(),"Theorie aus")
app.comparecheck.invoke();check(app.compare.get(),"Vergleich ein")
entry("rate","80");check(app.rate==80,"Trefferrate")
app.buttons["play"].invoke();update(.65);app.buttons["play"].invoke();k=app.total;check(k>0 and not app.running,"Start/Pause")
update(.15);check(app.total==k,"Pause stabil")
app.buttons["clear"].invoke();check(app.total==0,"Anfang")
app.rad["electron"].invoke();update();entry("U","250");check(app.p["U"]==250 and app.lam<1e-9,"Elektronen")
app.rad["classical"].invoke();update();check(app.whichcheck.instate(["disabled"]),"Klassisch kein Wegmarker")
app.buttons["reset"].invoke();update();check(app.mode.get()=="photon" and app.slits.get()=="both" and not app.which.get() and app.theory.get() and not app.compare.get() and app.rate==40 and app.total==0,"Startwerte vollständig")
for w,h in [(1000,690),(1326,722),(1600,900)]:
 r.geometry(f"{w}x{h}+0+0");update(.15)
 for m in ["photon","electron","classical"]:
  app.rad[m].invoke();app.add(8000);update();snap(f"QM06_{m}_{w}x{h}")
app.rad["photon"].invoke();app.whichcheck.invoke();app.add(8000);snap("QM06_Wegmarkierung_1600x900")
check(not errors,"keine Callback-Ausnahmen")
print(n,"passed");app.close()
