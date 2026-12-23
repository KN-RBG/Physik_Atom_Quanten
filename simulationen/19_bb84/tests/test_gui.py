import sys,os,time
from pathlib import Path
import tkinter as tk
from PIL import ImageGrab
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from bb84 import *
path=Path(__file__).parent;root=tk.Tk();errors=[];root.report_callback_exception=lambda t,v,tb:errors.append(str(v));a=App(root);count=0
def check(cond,label):
 global count
 assert cond,label
 count+=1;print("PASS",label)
def flush():root.update();root.update_idletasks()
def shot(name):
 flush();ImageGrab.grab(bbox=(root.winfo_rootx(),root.winfo_rooty(),root.winfo_rootx()+root.winfo_width(),root.winfo_rooty()+root.winfo_height())).save(path/(name+".png"))
def enter(k,value):
 a.entries[k].focus_force();a.fields[k].set(str(value));a.entries[k].event_generate("<Return>");flush()
def choose(cb,n):
 cb.current(n);cb.event_generate("<<ComboboxSelected>>");flush()
for w,h in [(1000,690),(1336,738),(1600,900)]:
 root.geometry(f"{w}x{h}+0+0");flush();a.reset();flush()
 check(a.reset_btn.winfo_rooty()+a.reset_btn.winfo_height()<=root.winfo_rooty()+h,"controls visible "+str(w))
 shot(f"QM19_Start_{w}")
 choose(a.abit_box,2);choose(a.abase_box,1);choose(a.bbase_box,1);check(a.selections()==(1,0,0),"fixed bit Z/Z")
 a.one_btn.invoke();flush();check(len(a.events)==1 and a.events[0,6]==1 and statistics(a.events)["errors"]==0,"single photon deterministic")
 shot(f"QM19_Einzel_{w}")
 choose(a.bbase_box,2);a.one_btn.invoke();flush();check(statistics(a.events)["sift"]==0,"basis mismatch")
 a.reset_btn.invoke();a.series_btn.invoke();flush();check(len(a.events)==100 and statistics(a.events)["errors"]==0,"100 no Eve")
 enter("eve","50,5");check(a.p["eve"]==50.5 and len(a.events)==0,"decimal Eve clears")
 enter("eve","NaN");check(a.p["eve"]==50.5,"invalid")
 enter("eve",999);check(a.p["eve"]==100,"clamp")
 a.sliders["eve"].set(100);flush();check(a.p["eve"]==100,"slider")
 a.large_btn.invoke();flush();check(len(a.events)==1000 and np.all(a.events[:,3]==1),"1000 intercept")
 enter("sample",20);a.sample_btn.invoke();flush();check(len(a.events)==1000 and len(a.sample_ids)>0 and len(a.sample_ids)==round(statistics(a.events)["sift"]*.2),"disclose matching basis sample")
 shot(f"QM19_Eve_{w}")
 a.series_btn.invoke();flush();check(len(a.events)==1100 and len(a.sample_ids)==0,"fresh sample invalidated")
 enter("speed",".25");a.play.invoke();time.sleep(.18);flush();check(a.running and len(a.events)>1100,"play")
 a.play.invoke();v=len(a.events);time.sleep(.12);flush();check(not a.running and len(a.events)==v,"pause")
 a.clear_btn.invoke();flush();check(len(a.events)==0,"clear")
 a.reset_btn.invoke();flush();check(a.p==DEFAULT and a.selections()==(None,None,None) and not a.running,"full reset")
check(not errors,"no Tk callback errors "+str(errors));print(f"{count}/{count} PASS");root.destroy()
