from pathlib import Path
import sys,time
import tkinter as tk
from PIL import ImageGrab
here=Path(__file__).parent;sys.path.insert(0,str(here.parent));import photoeffekt as m
r=tk.Tk();err=[];r.report_callback_exception=lambda t,v,tb:err.append(str(v));a=m.App(r);checks=[]
def check(s,c):assert c,s;checks.append(s);print("OK",s,flush=True)
def flush():
 for _ in range(3):r.update();time.sleep(.03)
def shot(n):
 flush();ImageGrab.grab(bbox=(r.winfo_rootx(),r.winfo_rooty(),r.winfo_rootx()+r.winfo_width(),r.winfo_rooty()+r.winfo_height())).save(here/n)
def enter(k,v):
 a.fields[k].focus_force();a.fields[k].delete(0,'end');a.fields[k].insert(0,v);a.fields[k].event_generate('<Return>');flush()
def choose(box,v):box.set(v);box.event_generate("<<ComboboxSelected>>");flush()
def invoke(btn):btn.invoke();flush()
def pump(t):r.after(round(t*1000),r.quit);r.mainloop()
def layout():
 rr=a.canvas.get_renderer();check("Axes labels inside figure",all(ax.xaxis.label.get_window_extent(rr).y0>=0 and ax.yaxis.label.get_window_extent(rr).x0>=0 for ax in (a.iv,a.ef)))
r.geometry("1366x768+0+0");flush();check("Initial",a.p==m.DEFAULT and a.mode==m.MODES[0]);layout();shot("QM03_Start_1366x768.png")
for k,v in [('wavelength','400'),('irradiance','40'),('aperture','50'),('voltage','0,3')]:
 enter(k,v);check("Direct "+k,abs(getattr(a.p,k)-float(v.replace(',','.')))<1e-8)
a.scales['voltage'].set(.8);flush();check("Slider voltage",a.p.voltage==.8)
invoke(a.lightbtn);check("Light off",not a.p.light and m.saturation(a.p)==0);invoke(a.lightbtn)
choose(a.sourcebox,"LED");check("LED locks wavelength",a.p.source=="LED" and str(a.fields['wavelength'].cget('state'))=='disabled')
choose(a.ledbox,"Rot – 611 nm");invoke(a.measurebtn);check("K threshold rejects red",len(a.points)==0 and "Kein" in a.status.get())
choose(a.matbox,"Cäsium (Modell)");check("Material changes",a.p.material=="Cäsium (Modell)")
for label in m.LEDS:choose(a.ledbox,label);invoke(a.measurebtn)
check("Five LED measurements and fit",len(a.points)==5 and m.fit(a.points) is not None);shot("QM03_Messreihe_1366x768.png")
choose(a.modebox,m.MODES[1]);check("Holding mode disables counterpotential",str(a.fields['voltage'].cget('state'))=='disabled')
a.playbtn.invoke();pump(.8);invoke(a.playbtn);check("Holding real animation",a.t>0 and float(m.hold(a.p,a.t))>0);t=a.t;pump(.2);check("Pause retains time",a.t==t);shot("QM03_Haltepotential_1366x768.png")
invoke(a.rewindbtn);check("Rewind reaches zero",a.t==0);invoke(a.clearbtn);check("Clear measurements",not a.points)
invoke(a.resetbtn);check("Reset",a.p==m.DEFAULT and a.mode==m.MODES[0] and not a.points)
r.geometry("1000x660+0+0");flush();layout();shot("QM03_Kompakt_1000x660.png")
r.geometry("1920x1080+0+0");flush();layout();shot("QM03_Gross_1920x1080.png")
check("No callback errors",not err);print(len(checks),"GUI groups");r.destroy()
