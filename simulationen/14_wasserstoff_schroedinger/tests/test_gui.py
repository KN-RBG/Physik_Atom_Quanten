import importlib.util,sys,time,os,tkinter as tk
from pathlib import Path
from PIL import ImageGrab
import numpy as np
here=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('qm14',here.parent/'wasserstoff_schroedinger.py');m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m);root=tk.Tk();errors=[];root.report_callback_exception=lambda exc,val,tb:errors.append(str(val));app=m.App(root);root.update()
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
check('Startwert Rateversuch',app.p==m.Params() and not app.q['near'] and app.q['density'] is None);shot('QM14_Rateversuch_1320x716.png')
app.eigen.invoke();pump();check('Eigenwert numerisch übernimmt normierte Lösung',app.q['near'] and app.q['nodes']==0 and abs(m.integral(app.q['density'],app.q['r'])-1)<1e-10);shot('QM14_1s_1320x716.png')
app.rawcheck.invoke();pump();check('Rohintegration separat',app.p.raw and 'Auswärtsintegration' in app.sax.get_title(loc='left'));shot('QM14_Rohintegration_1320x716.png')
app.rawcheck.invoke();ent('n','2');app.eigen.invoke();pump();check('2s Eigenwert und ein Knoten',app.q['near'] and app.q['nodes']==1);shot('QM14_2s_1320x716.png')
ent('ell','1');app.eigen.invoke();pump();check('2p Eigenwert und null Knoten',app.q['near'] and app.q['nodes']==0);shot('QM14_2p_1320x716.png')
ent('ell','3');app.eigen.invoke();pump();check('n dynamisch zulässig, 4f',app.p.n==4 and app.q['nodes']==0)
ent('Z','3');check('Z-Skalierung der Energie',app.p.Z==3 and app.q['near'] and abs(app.p.energy-m.eigenvalue(3,4)*m.RY*9)<1e-8)
app.bohr.invoke();pump();check('Bohr-Vergleichswert',abs(app.p.energy+m.RY*9/16)<1e-10)
ent('fine','0,001');check('Feinwert direkt, Rateversuch ohne Dichte',app.p.fine==.001 and app.q['density'] is None)
app.scales['view'].set(60);pump(.3);check('Regler für radialen Ausschnitt',app.p.view==60 and app.ax.get_xlim()[1]==60)
ent('coarse','-8,5');check('Grobwert direkt synchron',app.p.coarse==-8.5 and app.vars['coarse'].get()==-8.5)
ent('n','2');check('Ungültiger n unter ell+1',app.p.n==4 and bool(app.status.cget('text')))
app.resetbut.invoke();pump();check('Vollständiger Reset',app.p==m.Params())
root.geometry('1000x645');pump(.3);app.eigen.invoke();pump();shot('QM14_Kompakt_1000x645.png');check('Kompakt Controls vollständig',all(w.winfo_viewable() for w in [*app.entries.values(),app.resetbut,app.eigen,app.bohr]))
root.geometry('1800x950');pump(.3);ent('n','3');app.eigen.invoke();pump();shot('QM14_3s_1800x950.png')
check('Keine Callback-Ausnahmen',not errors);print(errors);root.destroy();print('FINAL',sum(checks),'/',len(checks));assert all(checks)
