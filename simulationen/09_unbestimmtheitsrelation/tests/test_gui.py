from pathlib import Path
import sys,time,tkinter as tk
from PIL import ImageGrab
here=Path(__file__).parent;sys.path.insert(0,str(here.parent));import unbestimmtheitsrelation as m
r=tk.Tk();err=[];r.report_callback_exception=lambda t,v,tb:err.append(str(v));a=m.App(r);checks=[]
def check(s,c):assert c,s;checks.append(s);print("OK",s,flush=True)
def flush():
 for _ in range(3):r.update();time.sleep(.03)
def shot(n):
 flush();ImageGrab.grab(bbox=(r.winfo_rootx(),r.winfo_rooty(),r.winfo_rootx()+r.winfo_width(),r.winfo_rooty()+r.winfo_height())).save(here/n)
def enter(k,v):
 a.fields[k].focus_force();a.fields[k].delete(0,'end');a.fields[k].insert(0,v);a.fields[k].event_generate('<Return>');flush()
def choose(v):a.modebox.set(v);a.modebox.event_generate("<<ComboboxSelected>>");flush()
def invoke(btn):btn.invoke();flush()
def pump(t):r.after(round(t*1000),r.quit);r.mainloop()
def layout():
 rr=a.canvas.get_renderer();check("Axes labels inside figure",all(ax.xaxis.label.get_window_extent(rr).y0>=0 and ax.yaxis.label.get_window_extent(rr).x0>=0 for ax in (a.wave,a.loc,a.mom)))
r.geometry("1366x768+0+0");flush();check("Initial",a.p==m.DEFAULT);layout();shot("QM09_Start_1366x768.png")
for k,v in [('width','0,3'),('k0','5'),('chirp','2')]:
 enter(k,v);check("Direct "+k,abs(getattr(a.p,k)-float(v.replace(',','.')))<1e-8)
invoke(a.fftbtn);check("FFT enabled",a.fft.get() and len(a.mom.lines)>=2)
shot("QM09_Gauss_FFT.png")
choose(m.MODES[1]);check("Slit disables chirp",a.mode==m.MODES[1] and str(a.fields['chirp'].cget('state'))=='disabled')
check("Slit explains divergence","divergiert" in a.info.get());check("Slit labels and sharp edges","rechteckig" in a.mode and "abrupt" in a.explain.get() and len(a.loc.patches)>=2);shot("QM09_Spalt_1366x768.png")
invoke(a.wavebtn);check("Wave hidden",not a.waves.get());invoke(a.wavebtn)
invoke(a.markbtn);check("Markers hidden",not a.widthmark.get());invoke(a.markbtn)
a.scales['width'].set(1.2);flush();check("Slider width",a.p.width==1.2)
invoke(a.playbtn);pump(.7);invoke(a.playbtn);check("Animation changes width",a.p.width!=1.2 and not a.running)
w=a.p.width;pump(.2);check("Pause retains width",a.p.width==w)
invoke(a.resetbtn);check("Reset",a.p==m.DEFAULT and a.mode==m.MODES[0])
r.geometry("1000x660+0+0");flush();layout();shot("QM09_Kompakt_1000x660.png")
choose(m.MODES[1]);layout();enter('width','0,15');check("Spalt vergrößert sichtbar",a.loc.get_xlim()==(-.4,.4));shot("QM09_Spalt_1000x660.png");invoke(a.resetbtn)
r.geometry("1920x1080+0+0");flush();layout();shot("QM09_Gross_1920x1080.png")
check("No callback errors",not err);print(len(checks),"GUI groups");r.destroy()
