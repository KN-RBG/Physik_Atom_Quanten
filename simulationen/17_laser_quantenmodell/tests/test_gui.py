import os,sys,pathlib,time,json,math,numpy as np,tkinter as tk
from PIL import ImageGrab
d=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent));import laser_quantenmodell as m
results=[]
def check(n,v):results.append({'name':n,'passed':bool(v)});print('OK' if v else 'FAIL',n,flush=True)
def flush():root.update_idletasks();root.update();root.update_idletasks()
def shot(n):
 flush();time.sleep(.12);im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']);x,y=root.winfo_rootx(),root.winfo_rooty();w,h=root.winfo_width(),root.winfo_height();im.crop((x,y,x+w,y+h)).save(d/n)
def ent(k,v):e=a.entries[k];e.focus_force();e.delete(0,'end');e.insert(0,str(v));e.event_generate('<Return>');flush()
def event(i):a.eventbox.set(m.EVENTS[i]);a.eventbox.event_generate('<<ComboboxSelected>>');flush()
def loop(t):
 start=time.monotonic()
 while time.monotonic()-start<t:flush();time.sleep(.025)
root=tk.Tk();err=[];root.report_callback_exception=lambda t,v,tb:err.append(str(v));a=m.App(root);root.geometry('1326x722+10+10');flush()
check('Start, drei Diagramme, Grundzustand',a.p==m.Params() and len(a.fig.axes)==3 and np.array_equal(a.pop,[1,0,0]));shot('QM17_Start_1366x768.png')
for k,v,w in [('pump','1,5',1.5),('stim','0,3',.3),('tempo','1,5',1.5)]:
 ent(k,v);check('Zahleingabe '+k,getattr(a.p,k)==w)
p=a.p;ent('pump','3');check('Ungültiger Wert abgelehnt',a.p==p)
for k,v in [('pump',1.2),('stim',.15),('tempo',2)]:
 a.scales[k].set(v);flush();check('Slider '+k,getattr(a.p,k)==v)
event(0);check('Absorption: einfallender Photonenzug',a.p.event==0 and len(a.axW.lines)==1);shot('QM17_Absorption_1366x768.png')
event(1);check('Spontan: unterschiedliche Phasen',a.p.event==1 and len(a.axW.lines)==2 and not np.allclose(a.axW.lines[0].get_ydata()-.7,a.axW.lines[1].get_ydata()-1.7));shot('QM17_Spontan_1366x768.png')
event(2);check('Stimuliert: gleiche Frequenz und Phase',a.p.event==2 and np.allclose(a.axW.lines[0].get_ydata()-.7,a.axW.lines[1].get_ydata()-1.7))
a.play.invoke();root.after(700,lambda:a.play.invoke() if a.running else None);loop(.9);check('Tatsächliche Animation und Pause',a.t>0 and not a.running and len(a.history)>1 and abs(sum(a.pop)-1)<1e-12)
v=a.pop.copy();t=a.t;loop(.2);check('Pause hält Zustand',np.array_equal(v,a.pop) and t==a.t)
a.play.invoke();root.after(4000,lambda:a.play.invoke() if a.running else None);loop(4.5)
check('Tatsächliche Besetzungsinversion durch Pumpen',a.pop[1]>a.pop[0] and abs(sum(a.pop)-1)<1e-12);shot('QM17_Inversion_1366x768.png')
a.pumpoff.invoke();flush();check('Pumpe aus ohne Sprung der Population',a.p.pump==0 and not a.running)
a.begin.invoke();flush();check('Anfang erhält Parameter und setzt Population zurück',a.p.pump==0 and a.t==0 and np.array_equal(a.pop,[1,0,0]))
a.reset_button.invoke();flush();check('Vollständiger Reset',a.p==m.Params() and a.t==0 and np.array_equal(a.pop,[1,0,0]))
for w,h,n in [(1000,690,'QM17_Kompakt_1000x690.png'),(1880,1020,'QM17_Breit_1920x1080.png')]:
 root.geometry(f'{w}x{h}+10+10');flush();shot(n);widgets=[a.eventbox,a.play,a.begin,a.reset_button,a.pumpoff,a.g.get_tk_widget(),*a.entries.values()];check('Controls sichtbar '+str(w),all(z.winfo_ismapped() and z.winfo_rootx()-root.winfo_rootx()+z.winfo_width()<=root.winfo_width() and z.winfo_rooty()-root.winfo_rooty()+z.winfo_height()<=root.winfo_height() for z in widgets))
check('Keine Callback-Fehler',not err);a.close();print('FINAL',sum(v['passed'] for v in results),'/',len(results));(d/'gui-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));sys.exit(0 if all(v['passed'] for v in results) else 1)
