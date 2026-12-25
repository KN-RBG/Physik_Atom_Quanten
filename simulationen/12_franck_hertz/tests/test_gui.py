import sys,time,pathlib
import numpy as np
from PIL import ImageGrab
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import tkinter as tk
from franck_hertz import App,current,energy_profile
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
for k,v in [("U","15,2"),("G","1,7"),("K","1"),("w","0,8"),("speed","2")]:
 entry(k,v);check(abs(app.p[k]-float(v.replace(",",".")))<1e-9,"Eingabe "+k)
entry("U","nan");check(app.p["U"]==15.2,"NaN abgewehrt")
app.scales["U"].set(16);update();check(app.p["U"]==16,"Slider")
app.buttons["measure"].invoke();check(len(app.measurements)==1 and app.measurements[0][0]==16,"Virtueller Messpunkt")
app.rad[False].invoke();update();check(not app.gas.get(),"Vakuum")
app.buttons["measure"].invoke();check(len(app.measurements)==2,"Vakuum-Messwert")
app.comparecheck.invoke();check(app.compare.get(),"Vergleich ein");app.comparecheck.invoke();check(not app.compare.get(),"Vergleich aus")
app.buttons["clear"].invoke();check(not app.measurements,"Messreihe löschen")
app.buttons["next"].invoke();check(0<=app.E0<=app.p["w"],"Neues Elektron")
app.buttons["play"].invoke();update(.6);app.buttons["play"].invoke();t=app.tau;check(t>0 and not app.running,"Start/Pause")
update(.15);check(app.tau==t,"Pause stabil")
app.buttons["rewind"].invoke();check(app.tau==0,"Anfang")
app.scancheck.invoke();app.buttons["play"].invoke();update(.6);app.buttons["play"].invoke();check(app.p["U"]>16,"Spannungsscan")
app.buttons["reset"].invoke();update();check(app.p["U"]==12 and app.p["speed"]==1 and app.gas.get() and not app.compare.get() and app.peakmarks.get() and not app.scan.get() and not app.measurements and app.tau==0,"Vollständiger Reset")
check(len(app.ax2.texts)==8,"Vier Maxima-Abstände (Pfeil und Beschriftung je Abstand)")
app.peakcheck.invoke();update();check(not app.peakmarks.get() and len(app.ax2.texts)==0,"Abstandsmarken aus")
app.peakcheck.invoke();update();check(app.peakmarks.get() and len(app.ax2.texts)==8,"Abstandsmarken ein")
check(app.ax2.get_ylabel().endswith("nA") and app.ax2.get_xlim()==(0,28),"Achse nA und Bereich 0 bis 28 V")
for w,h in [(1000,690),(1326,722),(1600,900)]:
 r.geometry(f"{w}x{h}+0+0");update(.15)
 for gas in [True,False]:
  app.rad[gas].invoke();app.buttons["measure"].invoke();update();snap(f"QM12_{'Hg' if gas else 'Vakuum'}_{w}x{h}")
app.rad[True].invoke();entry("U","11,0");check(not energy_profile(app.E0,app.p["U"],app.p["G"],app.p["K"],True,app.seed)[3],"Gegenfeld-Fall tatsächlich reflektiert");app.buttons["play"].invoke();update(.6);app.buttons["play"].invoke();snap("QM12_Gegenfeld_1600x900")
app.comparecheck.invoke();update();snap("QM12_Vergleich_1600x900")
check(not errors,"keine Callback-Ausnahmen")
print(n,"passed");app.close()
