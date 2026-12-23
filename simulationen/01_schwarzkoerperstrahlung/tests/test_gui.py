import sys,os,time
from pathlib import Path
import tkinter as tk
from PIL import ImageGrab
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from schwarzkoerperstrahlung import *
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
for w,h in [(1000,690),(1336,738),(1600,900)]:
 root.geometry(f"{w}x{h}+0+0");flush();a.reset();flush()
 check(a.reset_btn.winfo_rooty()+a.reset_btn.winfo_height()<=root.winfo_rooty()+h,"controls visible "+str(w));shot(f"QM01_Start_{w}")
 enter("T","2500,5");check(a.p["T"]==2500.5,"decimal T")
 enter("T2",4500);check(a.p["T2"]==4500,"T2")
 enter("T","NaN");check(a.p["T"]==2500.5,"invalid")
 enter("T",99);check(a.p["T"]==300,"clamp")
 a.sliders["T"].set(4000);flush();check(a.p["T"]==4000,"slider")
 a.compare_btn.invoke();flush();check(not a.compare.get() and str(a.entries["T2"].cget("state"))=="disabled","hide comparison")
 a.rj_btn.invoke();flush();check(not a.rj.get(),"RJ toggle")
 a.wien_btn.invoke();flush();check(a.wien.get(),"Wien toggle")
 a.mode_box.current(1);a.mode_box.event_generate("<<ComboboxSelected>>");flush();check("Frequenz" in a.specax.get_title(),"frequency mode");shot(f"QM01_Frequenz_{w}")
 a.log_btn.invoke();flush();check(a.specax.get_xscale()=="log" and a.specax.get_yscale()=="log","log scale");shot(f"QM01_Log_{w}")
 a.presets["Raum"].invoke();flush();check(a.p["T"]==300,"room preset")
 a.presets["Sonne"].invoke();flush();check(a.p["T"]==5772,"sun preset")
 a.reset_btn.invoke();flush();check(a.p==DEFAULT and a.mode.get()==MODES[0] and a.compare.get() and a.rj.get() and not a.wien.get() and not a.log.get(),"full reset")
check(not errors,"no Tk callback errors "+str(errors));print(f"{count}/{count} PASS");root.destroy()
