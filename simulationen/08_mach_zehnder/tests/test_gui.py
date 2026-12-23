import importlib.util,sys,time,os,tkinter as tk
from pathlib import Path
from PIL import ImageGrab
import numpy as np
here=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('qm08',here.parent/'mach_zehnder.py');m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m);root=tk.Tk();errors=[];root.report_callback_exception=lambda exc,val,tb:errors.append(str(val));app=m.App(root);root.update()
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
check('Startwert Dunkelport',app.p==m.Params() and np.allclose(m.probabilities(app.p),[1,0,0]))
app.single.invoke();pump();check('Ein Photon, Detektor A',np.array_equal(app.counts,[1,0,0]))
app.batch.invoke();pump();check('100 Photonen exakt A',np.array_equal(app.counts,[101,0,0]));shot('QM08_Dunkelport_1320x716.png')
ent('phi','180');check('Phase 180°, Statistik zurückgesetzt und Dunkelport vertauscht',np.allclose(m.probabilities(app.p),[0,1,0]) and app.counts.sum()==0)
app.single.invoke();pump();check('Ein Photon am B',np.array_equal(app.counts,[0,1,0]))
app.scales['phi'].set(90);pump();check('Phase 90° per Slider',np.allclose(m.probabilities(app.p),[.5,.5,0]) and app.entries['phi'].get()=='90')
app.cal.invoke();pump();check('Dunkelport-Kalibrierung',app.p==m.Params() and app.counts.sum()==0)
app.flagbuttons['upper'].invoke();pump();check('Ein Absorber, 25/25/50 und Zeugenbedingung',np.allclose(m.probabilities(app.p),[.25,.25,.5]) and m.witness(app.p) and app.paths[0].get_linestyle()==':')
app.batch.invoke();pump();check('Statistik Summe 100',app.counts.sum()==100);shot('QM08_Absorber_1320x716.png')
app.flagbuttons['lower'].invoke();pump();app.single.invoke();check('Beide Absorber: Absorption',np.array_equal(app.counts,[0,0,1]));shot('QM08_BeideAbsorber_1320x716.png')
app.flagbuttons['upper'].invoke();pump();check('Unterer Absorber symmetrisch',np.allclose(m.probabilities(app.p),[.25,.25,.5]))
app.cal.invoke();app.flagbuttons['recombine'].invoke();pump();check('T2 entfernt, 50/50',np.allclose(m.probabilities(app.p),[.5,.5,0]) and not app.split2.get_visible());shot('QM08_Offen_1320x716.png')
ent('rate','20');check('Rate synchron',app.p.rate==20)
app.play.invoke();pump(.35);check('Kontinuierliche Serie',app.running and app.counts.sum()>0)
app.play.invoke();n=app.counts.sum();pump(.12);check('Pause hält Statistik',not app.running and app.counts.sum()==n)
app.clearbut.invoke();check('Statistik löschen',app.counts.sum()==0 and app.event is None)
ent('phi','NaN');check('Ungültiger Wert',app.p.phi==0 and bool(app.status.cget('text')))
app.resetbut.invoke();check('Vollständiger Reset',app.p==m.Params() and app.counts.sum()==0)
root.geometry('1000x645');pump(.3);app.flagbuttons['upper'].invoke();app.batch.invoke();shot('QM08_Kompakt_1000x645.png');check('Kompakt alle Controls',all(w.winfo_viewable() for w in [*app.entries.values(),*app.flagbuttons.values(),app.resetbut]))
root.geometry('1800x950');pump(.3);shot('QM08_Absorber_1800x950.png')
check('Keine Callback-Ausnahmen',not errors);print(errors);root.destroy();print('FINAL',sum(checks),'/',len(checks));assert all(checks)
