import tkinter as tk,sys,pathlib,time,os, math, numpy as np
from matplotlib.patches import FancyArrowPatch,Arc
from PIL import ImageGrab
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parent))
from compton import Simulation, GREEN, fmt, scatter
r=tk.Tk();a=Simulation(r);errors=[];r.report_callback_exception=lambda t,v,tb:errors.append(str(v));n=0
def flush():r.update_idletasks();r.update();r.update_idletasks()
def check(x):
 global n
 assert x;n+=1

def check_angle(b,target=None):
 text=a.ax[0].get_title();val=fmt(b,1).replace(',','{,}')
 check(r'\beta='+val+r'^\circ' in text)
 if target is not None:
  check('Scan; Ziel: $'+fmt(target,1)+r'^\circ$' in text)
 else:check('Scan;' not in text)
 arcs=[p for p in a.ax[0].patches if isinstance(p,Arc)]
 check((len(arcs)==1 and abs(arcs[0].theta2-b)<1e-8) if b>0 else not arcs)
 photons=[p for p in a.ax[0].patches if isinstance(p,FancyArrowPatch)]
 # Incoming photon first; outgoing photon second. Verify the actual vector direction.
 out=photons[1]._posA_posB[1]
 check(abs(math.degrees(math.atan2(out[1],out[0]))-b)<1e-8)
 check(abs(float(a.ax[2].collections[0].get_offsets()[0,0])-b)<1e-8)
 wp,e,ep,t,px,py=scatter(a.p['w'],b)
 check(abs(a.ax[3].patches[1].get_height()-ep/1000)<1e-8)
 title_bounds=a.ax[0].title.get_window_extent(a.canvas.get_renderer())
 check(title_bounds.x0>=0 and title_bounds.y0>=0 and title_bounds.x1<=a.fig.bbox.width+1 and title_bounds.y1<=a.fig.bbox.height+1)

def shot(s):
 flush();x,y=r.winfo_rootx(),r.winfo_rooty();w,h=r.winfo_width(),r.winfo_height();ImageGrab.grab(xdisplay=os.environ['DISPLAY']).crop((x,y,x+w,y+h)).save(p/s)
for w,h in [(1000,660),(1336,738),(1600,900)]:
 r.geometry(f'{w}x{h}+10+10');flush();a.draw();flush();shot(f'QM04_{w}x{h}.png');check(all(x.get_tightbbox(a.canvas.get_renderer()).x0>=-1 and x.get_tightbbox(a.canvas.get_renderer()).x1<=a.fig.bbox.width+1 for x in a.ax));check(a.reset_button.winfo_rooty()+a.reset_button.winfo_height()<r.winfo_rooty()+h)
for w,b in [(25,0),(1000,1),(25,90),(1,180),(25,180)]:
 a.change('w',w);a.change('b',b);flush()
 check(all(len(x.texts)<=1 for x in a.ax[:2]))
 check(all(np.isfinite(v) for x in a.ax[:2] for v in x.get_xlim()+x.get_ylim()))
 check('Elektron:' in a.vector_read.get());check_angle(b)
 if b==0:check('kein Rückstoß' in a.vector_read.get())
 shot(f'QM04_Winkel_{w}pm_{b}Grad.png')
a.sliders['b'].set(180);flush();check(a.p['b']==180);shot('QM04_Rueckstreuung.png');a.entries['w'].focus_force();a.entries['w'].delete(0,'end');a.entries['w'].insert(0,'3,0');a.entries['w'].event_generate('<Return>');flush();check(a.p['w']==3);check(a.fields['w'].get()=='3');a.begin.invoke();flush();check(a.progress==0);a.play.invoke();r.after(600,r.quit);r.mainloop();check(a.progress>0);a.play.invoke();flush();check(not a.running);check_angle(a.p['b']*a.progress,target=a.p['b']);shot('QM04_Winkelscan_Pause.png')
# Editing after pause or rewind must display the new angle and corresponding physical state immediately.
a.sliders['b'].set(47);flush();check(not a.running and a.progress==1 and a.p['b']==47);check_angle(47);shot('QM04_Winkel_Slider_47Grad.png')
r.geometry('1000x660+10+10');flush();a.begin.invoke();flush();check_angle(0,target=47);shot('QM04_Winkel_Anfang.png')
a.entries['b'].focus_force();a.entries['b'].delete(0,'end');a.entries['b'].insert(0,'123');a.entries['b'].event_generate('<Return>');flush();check(a.p['b']==123 and a.progress==1);check_angle(123);shot('QM04_Winkel_Zahleingabe_123Grad.png')
a.play.invoke();r.after(400,r.quit);r.mainloop();check(a.running and 0<a.progress<1);a.sliders['b'].set(60);flush();check(not a.running and a.progress==1 and a.p['b']==60);check_angle(60)
a.reset_button.invoke();flush();check(a.p['w']==25 and a.p['b']==90 and a.progress==1);check_angle(90);check(not errors);print(f'{n}/{n} GUI Prüfgruppen');a.close()
