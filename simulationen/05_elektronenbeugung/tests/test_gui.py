import os,sys,pathlib,time,json,math,numpy as np,tkinter as tk
from PIL import ImageGrab
from matplotlib.backend_bases import MouseEvent
d=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent));import elektronenbeugung as m
results=[]
def check(n,v):results.append({'name':n,'passed':bool(v)});print('OK' if v else 'FAIL',n,flush=True)
def flush():root.update_idletasks();root.update();root.update_idletasks()
def shot(n):
 flush();time.sleep(.12);im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']);x,y=root.winfo_rootx(),root.winfo_rooty();w,h=root.winfo_width(),root.winfo_height();im.crop((x,y,x+w,y+h)).save(d/n)
def ent(k,v):e=a.entries[k];e.focus_force();e.delete(0,'end');e.insert(0,str(v));e.event_generate('<Return>');flush()
def click(ax,x,y):
 px,py=ax.transData.transform((x,y));ev=MouseEvent('button_press_event',a.g,px,py,button=1);a.g.callbacks.process('button_press_event',ev);flush()
root=tk.Tk();err=[];root.report_callback_exception=lambda t,v,tb:err.append(str(v));a=m.App(root);root.geometry('1326x722+10+10');flush()
check('Startwerte, vier Diagramme',a.p==a.defaults and len(a.fig.axes)==4)
check('Innerer Modellring exakt rückgerechnet',math.isclose(a.current[2],a.current[1],rel_tol=1e-12));shot('QM05_Start_1366x768.png')
ent('U','2,5');check('Spannung direkt',a.p.U==2.5)
ent('L','15');check('Schirmentfernung direkt',a.p.L==15)
ent('meas','20,5');check('Messwert direkt',a.p.meas==20.5)
p=a.p;ent('U','0');check('Ungültiger Wert verworfen',a.p==p)
a.scales['U'].set(8);flush();check('Spannungsregler',a.p.U==8)
a.scales['L'].set(10);flush();check('Abstandsregler',a.p.L==10)
a.scales['meas'].set(12);flush();check('Messwertregler',a.p.meas==12)
r=a.current[0].copy();a.relcheck.invoke();flush();check('Klassische Näherung umschaltbar',not a.p.rel and np.all(a.current[0]>r))
a.relcheck.invoke();flush();check('Relativistisch zurück',a.p.rel and np.allclose(a.current[0],r))
a.planebox.set('Ebener Schirm');a.planebox.event_generate('<<ComboboxSelected>>');flush();check('Ebener Schirm und größere Radien',a.p.plane and np.all(a.current[0]>r))
a.ringbox.set('b – äußerer Ring');a.ringbox.event_generate('<<ComboboxSelected>>');flush();check('Äußerer Ring',a.p.ring==1)
a.take.invoke();flush();check('Modellring übernehmen exakt',math.isclose(a.current[2],a.current[1],rel_tol=1e-12))
rm=m.measured(a.p);a.diamcheck.invoke();flush();check('Durchmesserumstellung erhält Radius',a.p.diameter and math.isclose(a.p.meas,2*rm));shot('QM05_Eben_Durchmesser_1366x768.png')
a.diamcheck.invoke();flush();check('Radius zurück',not a.p.diameter and math.isclose(a.p.meas,rm))
click(a.axS,5,0);check('Messung durch Mausklick',abs(a.p.meas-5)<.2)
click(a.axR,4,12);check('Spannung per Klick',abs(a.p.U-4)<.2)
a.reset_button.invoke();flush();check('Vollständiger Reset',a.p==a.defaults)
ent('L','8');ent('meas','100');check('Kugelprojektion ungültig erkannt',math.isnan(a.current[2]) and 'außerhalb' in a.status.get())
a.reset_button.invoke();flush()
for w,h,n in [(1000,690,'QM05_Kompakt_1000x690.png'),(1880,1020,'QM05_Breit_1920x1080.png')]:
 root.geometry(f'{w}x{h}+10+10');flush();shot(n);widgets=[a.relcheck,a.planebox,a.ringbox,a.diamcheck,a.take,a.reset_button,a.g.get_tk_widget(),*a.entries.values()];check('Controls sichtbar '+str(w),all(z.winfo_ismapped() and z.winfo_rootx()-root.winfo_rootx()+z.winfo_width()<=root.winfo_width() and z.winfo_rooty()-root.winfo_rooty()+z.winfo_height()<=root.winfo_height() for z in widgets))
check('Keine Callback-Fehler',not err);root.destroy();print('FINAL',sum(v['passed'] for v in results),'/',len(results));(d/'gui-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));sys.exit(0 if all(v['passed'] for v in results) else 1)
