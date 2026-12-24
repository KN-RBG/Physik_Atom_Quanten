import tkinter as tk,sys,pathlib,time,os
from PIL import ImageGrab
p=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(p.parent))
from elektronenkonfiguration import Simulation,configuration,valid,ORDER,LETTERS
r=tk.Tk();a=Simulation(r);errors=[];r.report_callback_exception=lambda t,v,tb:errors.append(str(v));n=0
def flush():r.update_idletasks();r.update();r.update_idletasks()
def check(x):
 global n
 assert x;n+=1

def shot(s):
 flush();x,y=r.winfo_rootx(),r.winfo_rooty();w,h=r.winfo_width(),r.winfo_height();ImageGrab.grab(xdisplay=os.environ['DISPLAY']).crop((x,y,x+w,y+h)).save(p/s)
for w,h in [(1000,660),(1336,738),(1600,900)]:
 r.geometry(f'{w}x{h}+10+10');flush();a.draw();flush();shot(f'QM16_{w}x{h}.png');check(all(x.get_tightbbox(a.canvas.get_renderer()).x0>=-1 and x.get_tightbbox(a.canvas.get_renderer()).x1<=a.fig.bbox.width+1 for x in a.ax));check(a.reset_button.winfo_rooty()+a.reset_button.winfo_height()<r.winfo_rooty()+h)
labels={t.get_text():t.get_position()[1] for t in a.ax[0].texts}
levels=[labels[f"{n}{LETTERS[l]}"] for n,l in ORDER]
check(all(levels[i]<levels[i+1] for i in range(len(levels)-1)))
a.sliders['Z'].set(24);flush();check(a.p['Z']==24 and configuration(24)[4,0]==1);shot('QM16_Chrom.png');a.sliders['Z'].set(29);flush();check(a.p['Z']==29 and configuration(29)[3,2]==10);shot('QM16_Kupfer.png');a.sliders['ni'].set(1);flush();check(a.p['li']==0 and a.p['mi']==0);a.sliders['nf'].set(5);flush();a.sliders['lf'].set(4);flush();a.sliders['mf'].set(-4);flush();check(valid(int(a.p['nf']),int(a.p['lf']),int(a.p['mf'])));shot('QM16_Verboten.png');a.entries['Z'].focus_force();a.entries['Z'].delete(0,'end');a.entries['Z'].insert(0,'36,0');a.entries['Z'].event_generate('<Return>');flush();check(a.p['Z']==36);check(a.fields['Z'].get()=='36');a.begin.invoke();flush();check(a.progress==0);check(sum(t.get_text()=='' for t in a.ax[0].texts)==1);a.play.invoke();r.after(600,r.quit);r.mainloop();check(a.progress>0);check(any(t.get_text()=='' and getattr(t,'xy',(0,99))[1]<levels[1] for t in a.ax[0].texts));a.play.invoke();flush();check(not a.running);a.reset_button.invoke();flush();check(a.p['Z']==6 and a.p['ni']==3 and a.p['li']==1 and a.p['nf']==2 and a.p['lf']==0 and a.progress==1);check(not errors);print(f'{n}/{n} GUI Prüfgruppen');a.close()
