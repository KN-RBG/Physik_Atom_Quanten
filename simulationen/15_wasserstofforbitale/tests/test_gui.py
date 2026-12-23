from pathlib import Path
import sys,time,tkinter as tk
from PIL import ImageGrab
here=Path(__file__).parent;sys.path.insert(0,str(here.parent));import wasserstofforbitale as m
r=tk.Tk();err=[];r.report_callback_exception=lambda t,v,tb:err.append(str(v));a=m.App(r);checks=[]
def check(s,c):assert c,s;checks.append(s);print("OK",s,flush=True)
def flush():
 for _ in range(3):r.update();time.sleep(.03)
def shot(n):
 flush();ImageGrab.grab(bbox=(r.winfo_rootx(),r.winfo_rooty(),r.winfo_rootx()+r.winfo_width(),r.winfo_rooty()+r.winfo_height())).save(here/n)
def enter(k,v):
 a.fields[k].focus_force();a.fields[k].delete(0,'end');a.fields[k].insert(0,v);a.fields[k].event_generate('<Return>');flush()
def choose(k,v):a.boxes[k].set(v);a.boxes[k].event_generate("<<ComboboxSelected>>");flush()
def invoke(btn):btn.invoke();flush()
def layout():
 rr=a.canvas.get_renderer();check("Axes labels inside figure",all(ax.xaxis.label.get_window_extent(rr).y0>=0 and ax.yaxis.label.get_window_extent(rr).x0>=0 for ax in (a.ax,a.rad)))
r.geometry("1366x768+0+0");flush();check("Initial",a.p==m.DEFAULT);layout();shot("QM15_Start_1366x768.png")
choose('n',3);choose('l',2);choose('m',2);check("Quantum numbers",a.p.n==3 and a.p.l==2 and a.p.m==2)
choose('plane',m.PLANES[1]);choose('view',m.VIEWS[1]);check("Signed view",a.view==m.VIEWS[1] and a.plane==m.PLANES[1]);shot("QM15_d_1366x768.png")
enter('offset','1,5');check("Offset field",a.p.offset==1.5);a.scales['zoom'].set(1.3);flush();check("Zoom slider",a.p.zoom==1.3)
choose('kind',m.TYPES[1]);check("Complex basis",a.kind==m.TYPES[1])
choose('view',m.VIEWS[2]);check("Hits enabled",a.cached is not None and str(a.fields['offset'].cget('state'))=='disabled')
enter('count','1500');check("Hit count",len(a.cached[1][0])==1500)
seed=a.seed;invoke(a.newbtn);check("New sample",a.seed==seed+1);shot("QM15_Treffer_1366x768.png")
choose('n',1);check("Valid quantum constraints",a.p.n==1 and a.p.l==0 and a.p.m==0)
invoke(a.resetbtn);check("Reset",a.p==m.DEFAULT and a.view==m.VIEWS[0] and a.kind==m.TYPES[0])
r.geometry("1000x660+0+0");flush();layout();shot("QM15_Kompakt_1000x660.png")
r.geometry("1920x1080+0+0");flush();layout();shot("QM15_Gross_1920x1080.png")
check("No callback errors",not err);print(len(checks),"GUI groups");r.destroy()
