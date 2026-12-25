import tkinter as tk,sys,pathlib,time,os
from PIL import ImageGrab
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parent))
from elektronenkonfiguration import Simulation,configuration,valid,ORDER,LETTERS
r=tk.Tk();a=Simulation(r);errors=[];r.report_callback_exception=lambda t,v,tb:errors.append(str(v));n=0
def flush():r.update_idletasks();r.update();r.update_idletasks()
def check(x,label=''):
 global n
 assert x,label;n+=1
 print('PASS',n,label,flush=True)
def shot(s):
 flush();x,y=r.winfo_rootx(),r.winfo_rooty();w,h=r.winfo_width(),r.winfo_height();ImageGrab.grab(xdisplay=os.environ['DISPLAY']).crop((x,y,x+w,y+h)).save(p/s)
def mode(name):
 a.mode_buttons[name].invoke();flush()
 check(a.mode.get()==name,'Modellwahl '+name)
 check(a.entries['Z'].winfo_ismapped()==(name=='elements'),'Z nur im Elementemodell')
 check(all(bool(a.entries[k].winfo_ismapped())==(name=='hydrogen') for k in ('ni','li','mi','nf','lf','mf')),'Quantenzahlen nur bei H')
 check(len(a.fig.axes)==2 and ('Wasserstoff' in a.ax[0].get_title())==(name=='hydrogen'),'Nur passende Diagramme')
def resize_check(w,h,name):
 r.geometry(f'{w}x{h}+10+10');flush();a.draw();flush()
 shot(f'QM16_{name}_{w}x{h}.png')
 check(all(x.get_tightbbox(a.canvas.get_renderer()).x0>=-1 and x.get_tightbbox(a.canvas.get_renderer()).x1<=a.fig.bbox.width+1 for x in a.ax),'Plotgrenzen '+str(w))
 check(a.reset_button.winfo_ismapped() and a.reset_button.winfo_rooty()+a.reset_button.winfo_height()<r.winfo_rooty()+h,'Bedienelemente sichtbar '+str(w))
 if name=='elements':
  check(a.element_heading.winfo_width()>=a.element_heading.winfo_reqwidth(),'Überschrift nicht abgeschnitten')
  shot(f'QM16_{w}x{h}.png')
flush()
check(a.mode.get()=='elements','Default Elemente')
for name in ('elements','hydrogen'):
 mode(name)
 for w,h in [(1000,660),(1336,738),(1600,900)]:resize_check(w,h,name)
mode('elements');labels={t.get_text():t.get_position()[1] for t in a.ax[0].texts}
levels=[labels[f"{n}{LETTERS[l]}"] for n,l in ORDER]
check(all(levels[i]<levels[i+1] for i in range(len(levels)-1)),'Aufbaufolge unten nach oben')
a.sliders['Z'].set(24);flush();check(a.p['Z']==24 and configuration(24)[4,0]==1,'Chrom');shot('QM16_Chrom.png')
a.sliders['Z'].set(29);flush();check(a.p['Z']==29 and configuration(29)[3,2]==10,'Kupfer');shot('QM16_Kupfer.png')
a.entries['Z'].focus_force();a.entries['Z'].delete(0,'end');a.entries['Z'].insert(0,'36,0');a.entries['Z'].event_generate('<Return>');flush()
check(a.p['Z']==36 and a.fields['Z'].get()=='36','Z-Direkteingabe und synchroner Slider')
a.begin.invoke();flush();check(a.progress==0,'Anfang');check(sum(t.get_text()=='' for t in a.ax[0].texts)==1,'Anfang: keine Elektronen')
a.play.invoke();r.after(600,r.quit);r.mainloop();check(a.progress>0,'Aufbauanimation')
check(any(t.get_text()=='' and getattr(t,'xy',(0,99))[1]<levels[1] for t in a.ax[0].texts),'Aufbau startet unten')
mode('hydrogen');check(not a.running and a.progress==1,'Modellwechsel stoppt Animation')
check(a.p['Z']==36 and 'Z=1' in a.ax[0].get_title(),'H immer Z=1, Elementwahl bleibt getrennt')
check(any('Emission:' in t.get_text() for t in a.ax[1].texts),'Erlaubte Emission')
a.begin.invoke();flush();check(not any(t.get_text()=='' for t in a.ax[0].texts),'H-Anfang ohne Übergangspfeil')
a.play.invoke();r.after(600,r.quit);r.mainloop();check(any(t.get_text()=='' for t in a.ax[0].texts),'H-Animation: Übergangspfeil sichtbar')
a.play.invoke();flush();check(not a.running,'Pause')
a.sliders['ni'].set(1);flush();check(a.p['li']==0 and a.p['mi']==0,'Anfangsquantenzahlen begrenzt')
a.sliders['nf'].set(5);flush();a.sliders['lf'].set(4);flush();a.sliders['mf'].set(-4);flush()
check(valid(int(a.p['nf']),int(a.p['lf']),int(a.p['mf'])),'Endquantenzahlen begrenzt')
check(any('nicht erfüllt' in t.get_text() for t in a.ax[1].texts) and not any(t.get_text()=='' for t in a.ax[0].texts),'Verboten: kein E1-Pfeil')
shot('QM16_Verboten.png')
mode('elements');check(a.p['Z']==36 and 'Kr' in a.ax[0].get_title(),'Elementwahl persistent')
mode('hydrogen');check(a.p['ni']==1 and a.p['nf']==5 and a.p['mf']==-4,'H-Einstellung persistent')
a.reset_button.invoke();flush();check(a.mode.get()=='hydrogen' and a.p['Z']==6 and a.p['ni']==3 and a.p['li']==1 and a.p['nf']==2 and a.p['lf']==0 and a.progress==1,'Startwerte bei gewähltem Modell')
check(not errors,'Keine Callback-Fehler')
print(f'{n}/{n} GUI Prüfgruppen');a.close()
