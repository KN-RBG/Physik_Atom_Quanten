import os,sys,pathlib,time,json,math,numpy as np,tkinter as tk
from PIL import ImageGrab
from matplotlib.backend_bases import MouseEvent
d=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent));import wasserstoffspektrum as m
results=[]
def check(n,v):results.append({'name':n,'passed':bool(v)});print('OK' if v else 'FAIL',n,flush=True)
def flush():root.update_idletasks();root.update();root.update_idletasks()
def shot(n):
 flush();time.sleep(.12);im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']);x,y=root.winfo_rootx(),root.winfo_rooty();w,h=root.winfo_width(),root.winfo_height();im.crop((x,y,x+w,y+h)).save(d/n)
def ent(k,v):e=a.entries[k];e.focus_force();e.delete(0,'end');e.insert(0,str(v));e.event_generate('<Return>');flush()
def mode(i):a.modebox.set(m.MODES[i]);a.modebox.event_generate('<<ComboboxSelected>>');flush()
def click(ax,x,y):
 px,py=ax.transData.transform((x,y));ev=MouseEvent('button_press_event',a.g,px,py,button=1);a.g.callbacks.process('button_press_event',ev);flush()
def loop(t):
 start=time.monotonic()
 while time.monotonic()-start<t:flush();time.sleep(.02)
root=tk.Tk();err=[];root.report_callback_exception=lambda t,v,tb:err.append(str(v));a=m.App(root);root.geometry('1326x722+10+10');flush()
check('Start, vier Diagramme, H-alpha',a.p==m.Params() and len(a.fig.axes)==4 and abs(a.current[2]-656.47)<.1);shot('QM11_Start_1366x768.png')
for i in range(len(m.PRESETS)):
 a.presetbox.current(i);a.presetbox.event_generate('<<ComboboxSelected>>');flush()
 lo,hi,mo,ei=m.PRESET_VALUES[i];check('Beispiel '+str(i+1),(a.p.lower,a.p.upper,a.p.mode)==(lo,hi,mo) and bool(a.guide.get()))
a.reset_button.invoke();flush()
ent('upper','5');check('Oberes n direkt',a.p.upper==5)
ent('lower','3');check('Unteres n direkt',a.p.lower==3)
p=a.p;ent('lower','6');check('Ungültige Reihenfolge abgelehnt',a.p==p)
ent('upper','5,5');check('Nichtganzzahliges Niveau abgelehnt',a.p==p)
a.scales['lower'].set(2);flush();check('Unteres n Slider',a.p.lower==2)
a.scales['upper'].set(4);flush();check('Oberes n Slider',a.p.upper==4)
a.seriesbox.set(m.SERIES[2]);a.seriesbox.event_generate('<<ComboboxSelected>>');flush();check('Balmer-Serie',a.p.series==2 and len(m.lines(a.p.series))==8);shot('QM11_Balmer_1366x768.png')
a.zoomcheck.invoke();flush();check('Niveaubereich vergrößert',a.p.zoom and a.axE.get_ylim()[0]>-4)
a.zoomcheck.invoke();flush();check('Niveaubereich zurück',not a.p.zoom)
click(a.axV,656.47,.5);check('Linienspektrum per Klick auswählbar',a.p.lower==2 and a.p.upper==3)
mode(1);check('Absorption aktiviert Energieeingabe',a.entries['incoming'].instate(['!disabled']))
ent('incoming','1');check('Nichtresonantes Photon abgelehnt',not a.current[3])
a.match.invoke();flush();check('Resonanz-Preset exakt',a.current[3] and abs(a.p.incoming-a.current[0])<1e-12);shot('QM11_Absorption_1366x768.png')
a.play.invoke();root.after(700,lambda:a.play.invoke() if a.running else None);loop(.9);check('Animation startet und pausiert',0<a.phase<1 and not a.running)
a.begin.invoke();flush();check('Anfang setzt diskreten Anfangszustand',a.phase==0 and a.current[-1]==a.p.lower)
a.play.invoke();loop(2.5)
# Callback may be capped under load; allow time until full.
loop(1.5);check('Resonante Absorption endet im oberen Zustand',a.phase>=.5 and a.current[-1]==a.p.upper)
mode(2);ent('incoming','1');check('Stoßanregung zu wenig Energie',not a.current[3])
a.scales['incoming'].set(4);flush();check('Stoßangebot und Restenergie',a.current[3] and abs(a.current[5]-(4-a.current[0]))<1e-12);shot('QM11_Stoss_1366x768.png')
a.reset_button.invoke();flush();check('Vollständiger Reset',a.p==m.Params() and a.phase==0 and a.entries['incoming'].instate(['disabled']))
for w,h,n in [(1000,690,'QM11_Kompakt_1000x690.png'),(1880,1020,'QM11_Breit_1920x1080.png')]:
 root.geometry(f'{w}x{h}+10+10');flush();mode(1);shot(n);widgets=[a.modebox,a.seriesbox,a.zoomcheck,a.play,a.begin,a.reset_button,a.match,a.g.get_tk_widget(),*a.entries.values()];check('Controls sichtbar '+str(w),all(z.winfo_ismapped() and z.winfo_rootx()-root.winfo_rootx()+z.winfo_width()<=root.winfo_width() and z.winfo_rooty()-root.winfo_rooty()+z.winfo_height()<=root.winfo_height() for z in widgets))
check('Keine Callback-Fehler',not err);a.close();print('FINAL',sum(v['passed'] for v in results),'/',len(results));(d/'gui-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));sys.exit(0 if all(v['passed'] for v in results) else 1)
