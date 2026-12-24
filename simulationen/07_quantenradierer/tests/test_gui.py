import sys,os,time
from pathlib import Path
import tkinter as tk
from PIL import ImageGrab
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from quantenradierer import *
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
 check(a.reset_btn.winfo_rooty()+a.reset_btn.winfo_height()<=root.winfo_rooty()+h,"controls visible "+str(w))
 check("Michelson" in a.sketch.get_title(),"Michelson geometry")
 check(len(a.screen.images)==1 and len(a.screen.patches)==1,"circular theoretical screen")
 shot(f"QM07_Start_{w}")
 for k,v in [("a1","15,5"),("a2",60),("theta",30),("phase",-45)]:
  enter(k,v);check(a.p[k]==float(str(v).replace(",",".")),"entry "+k)
 enter("a2","NaN");check(a.p["a2"]==60,"invalid")
 enter("a2",999);check(a.p["a2"]==180,"clamp")
 a.sliders["a2"].set(90);flush();check(a.p["a2"]==90,"slider")
 a.presets["Parallel"].invoke();flush();check(a.p["a1"]==a.p["a2"]==0,"parallel")
 a.one_btn.invoke();flush();check(len(a.events)==1,"one photon")
 a.hundred_btn.invoke();flush();check(len(a.events)==101,"100 photons")
 a.presets["Orthogonal"].invoke();flush();check(a.p["a2"]==90 and len(a.events)==0,"orthogonal reset")
 a.add(1200);flush();a.mode_box.current(1);a.mode_box.event_generate("<<ComboboxSelected>>");flush();check(len(a.events)==1200 and a.mode.get()==MODES[1],"postselection preserves ensemble");shot(f"QM07_Plus_{w}")
 a.mode_box.current(2);a.mode_box.event_generate("<<ComboboxSelected>>");flush();check(len(a.events)==1200 and a.mode.get()==MODES[2],"complementary selection");shot(f"QM07_Minus_{w}")
 a.analyzer_btn.invoke();flush();check(a.mode.get()==MODES[0] and str(a.entries["theta"].cget("state"))=="disabled","analyzer off")
 a.analyzer_btn.invoke();flush();check(a.mode.get()==MODES[1],"P3 reinsert selects transmitted channel")
 a.analyzer_btn.invoke();flush()
 a.play.invoke();time.sleep(.2);flush();check(a.running and len(a.events)>0,"play")
 a.play.invoke();v=len(a.events);time.sleep(.12);flush();check(not a.running and len(a.events)==v,"pause")
 a.clear_btn.invoke();flush();check(len(a.events)==0,"clear")
 a.reset_btn.invoke();flush();check(a.p==DEFAULT and a.mode.get()==MODES[0] and a.analyzer.get() and not a.running,"full reset")
check(not errors,"no Tk callback errors "+str(errors));print(f"{count}/{count} PASS");root.destroy()
