import tkinter as tk,sys,pathlib,time,os, numpy as np
from matplotlib.patches import FancyArrowPatch
from PIL import ImageGrab
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parent))
from compton import Simulation
r=tk.Tk();a=Simulation(r);errors=[];r.report_callback_exception=lambda t,v,tb:errors.append(str(v));n=0
def flush():r.update_idletasks();r.update();r.update_idletasks()
def check(x):
 global n
 assert x;n+=1

def shot(s):
 flush();x,y=r.winfo_rootx(),r.winfo_rooty();w,h=r.winfo_width(),r.winfo_height();ImageGrab.grab(xdisplay=os.environ['DISPLAY']).crop((x,y,x+w,y+h)).save(p/s)
for w,h in [(1000,660),(1336,738),(1600,900)]:
 r.geometry(f'{w}x{h}+10+10');flush();a.draw();flush();shot(f'QM04_{w}x{h}.png');check(all(x.get_tightbbox(a.canvas.get_renderer()).x0>=-1 and x.get_tightbbox(a.canvas.get_renderer()).x1<=a.fig.bbox.width+1 for x in a.ax));check(a.reset_button.winfo_rooty()+a.reset_button.winfo_height()<r.winfo_rooty()+h)
for w,b in [(25,0),(1000,1),(25,90),(1,180),(25,180)]:
 a.change('w',w);a.change('b',b);flush()
 check(all(len(x.texts)<=1 for x in a.ax[:2]))
 check(all(np.isfinite(v) for x in a.ax[:2] for v in x.get_xlim()+x.get_ylim()))
 check('Elektron:' in a.vector_read.get())
 if b==0:check('kein Rückstoß' in a.vector_read.get())
 shot(f'QM04_Winkel_{w}pm_{b}Grad.png')
a.sliders['b'].set(180);flush();check(a.p['b']==180);shot('QM04_Rueckstreuung.png');a.entries['w'].focus_force();a.entries['w'].delete(0,'end');a.entries['w'].insert(0,'3,0');a.entries['w'].event_generate('<Return>');flush();check(a.p['w']==3);check(a.fields['w'].get()=='3');a.begin.invoke();flush();check(a.progress==0);a.play.invoke();r.after(600,r.quit);r.mainloop();check(a.progress>0);a.play.invoke();flush();check(not a.running);a.reset_button.invoke();flush();check(a.p['w']==25 and a.p['b']==90 and a.progress==1);check(not errors);print(f'{n}/{n} GUI Prüfgruppen');a.close()
