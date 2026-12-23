import importlib.util,sys,time,os,tkinter as tk
from pathlib import Path
from PIL import ImageGrab
import numpy as np
here=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('qm02',here.parent/'hallwachs.py');m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
root=tk.Tk();errors=[];root.report_callback_exception=lambda exc,val,tb:errors.append(str(val));app=m.App(root);root.update()
checks=[]
def check(name,c):checks.append(bool(c));print('OK' if c else 'FAIL',name,flush=True)
def pump(sec=.08):
 end=time.monotonic()+sec
 while time.monotonic()<end:root.update();time.sleep(.01)
 root.update()
def shot(name):
 pump(.2);im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']);x=root.winfo_rootx();y=root.winfo_rooty();im.crop((x,y,x+root.winfo_width(),y+root.winfo_height())).save(here/name)
def ent(k,v):
 e=app.entries[k];e.focus_force();root.update();e.delete(0,tk.END);e.insert(0,str(v));e.event_generate('<Return>');pump()
check('Startwerte',app.p==m.Params());shot('QM02_Start_1320x716.png')
app.play.invoke();pump(.25);check('Start und progressive Kurven',app.running and app.t>0 and len(app.vline.get_xdata())>2)
app.play.invoke();t=app.t;pump(.12);check('Pause hält Zeit',not app.running and app.t==t)
app.timescale.set(5);pump();check('Zeitregler und Entladung',abs(app.t-5)<1e-8 and abs(app.vdot.get_ydata()[0])<1e-8);shot('QM02_UV_1320x716.png')
ent('tempo','1,5');check('Tempo erhält Zeit',app.p.tempo==1.5 and app.t==5)
app.glasscheck.invoke();pump();app.timescale.set(8);pump();check('Glas blockt UV und Ladung bleibt',app.p.glass and app.filter.get_visible() and app.vdot.get_ydata()[0]==-5);shot('QM02_Glas_1320x716.png')
app.glasscheck.invoke();app.visible.invoke();pump();app.timescale.set(8);pump();check('Sichtbares Licht keine Emission',app.p.lam==550 and app.vdot.get_ydata()[0]==-5)
app.uv.invoke();app.chargebuttons[1].invoke();pump();app.timescale.set(8);pump();check('Positive Platte keine Entladung',app.vdot.get_ydata()[0]==5);shot('QM02_Positiv_1320x716.png')
app.chargebuttons[0].invoke();pump();app.timescale.set(8);pump();check('Neutrale Platte lädt sich leicht positiv auf',app.vdot.get_ydata()[0]>0);shot('QM02_Neutral_1320x716.png')
ent('intensity','0');check('Nullfluss',app.p.intensity==0 and not any(r.get_visible() for r in app.rays))
app.scales['intensity'].set(2);pump();check('Regler synchron',app.p.intensity==2 and app.vars['intensity'].get()==2)
ent('lam','NaN');check('Ungültige Eingabe',app.p.lam==254 and bool(app.status.cget('text')))
app.timescale.set(11.98);pump();app.play.invoke();pump(.3);check('Endstopp',app.t==12 and not app.running)
app.play.invoke();pump(.15);check('Neustart',app.running and app.t<1)
app.begin.invoke();pump();check('Anfang',app.t==0 and not app.running)
app.resetbut.invoke();pump();check('Vollständiger Reset',app.p==m.Params() and app.t==0)
root.geometry('1000x645');pump(.3);shot('QM02_Kompakt_1000x645.png');check('Kompakt alle Controls',all(w.winfo_viewable() for w in [*app.entries.values(),app.resetbut,*app.chargebuttons.values()]))
root.geometry('1800x950');pump(.3);app.timescale.set(3);pump();shot('QM02_UV_1800x950.png')
check('Keine Callback-Ausnahmen',not errors);print(errors);root.destroy();print('FINAL',sum(checks),'/',len(checks));assert all(checks)
