import tkinter as tk,sys,pathlib,time,os
from PIL import ImageGrab
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parent))
from quantenkorrelation import Simulation,MODES,GUIDES
r=tk.Tk();a=Simulation(r);errors=[];r.report_callback_exception=lambda t,v,tb:errors.append(str(v));n=0
def flush():r.update_idletasks();r.update();r.update_idletasks()
def check(x):
 global n
 assert x;n+=1

def shot(s):
 flush();x,y=r.winfo_rootx(),r.winfo_rooty();w,h=r.winfo_width(),r.winfo_height();ImageGrab.grab(xdisplay=os.environ['DISPLAY']).crop((x,y,x+w,y+h)).save(p/s)
for w,h in [(1000,660),(1336,738),(1600,900)]:
 r.geometry(f'{w}x{h}+10+10');flush();a.draw();flush();shot(f'QM10_{w}x{h}.png');check(all(x.get_tightbbox(a.canvas.get_renderer()).x0>=-1 and x.get_tightbbox(a.canvas.get_renderer()).x1<=a.fig.bbox.width+1 for x in a.ax));check(a.reset_button.winfo_rooty()+a.reset_button.winfo_height()<r.winfo_rooty()+h)
r.geometry('1000x660+10+10');flush()
for i in range(5):
 a.mode_var.set(MODES[i]);a.mode_box.event_generate('<<ComboboxSelected>>');flush();check(a.mode==i);check(len(a.out)==1000);check(a.guide.get()==GUIDES[i]);check(a.next.winfo_rooty()+a.next.winfo_height()<=r.winfo_rooty()+r.winfo_height());shot(f'QM10_Modus{i}.png')
a.mode_var.set(MODES[2]);a.mode_box.event_generate('<<ComboboxSelected>>');flush();a.sliders['b'].set(90);flush();check(a.p['b']==90);a.entries['a'].focus_force();a.entries['a'].delete(0,'end');a.entries['a'].insert(0,'45,5');a.entries['a'].event_generate('<Return>');flush();check(a.p['a']==45.5);check(a.fields['a'].get()=='45,5');old=a.out.copy();a.new.invoke();flush();check((old!=a.out).any());a.begin.invoke();flush();check(a.progress==0);a.play.invoke();r.after(600,r.quit);r.mainloop();check(a.progress>0);a.play.invoke();flush();check(not a.running);a.reset_button.invoke();flush();check(a.mode==0 and a.p['a']==0 and a.p['b']==22.5 and a.progress==1);a.next.invoke();flush();check(a.mode==1);a.next.invoke();flush();check(a.mode==2)
for k,x in enumerate((0,45,90)):
 a.angle_buttons[k].invoke();flush();check(a.p['a']==0 and a.p['b']==x);shot(f'QM10_Winkel{x}.png')
a.prev.invoke();flush();check(a.mode==1);check(not errors);print(f'{n}/{n} GUI Prüfgruppen');a.close()
