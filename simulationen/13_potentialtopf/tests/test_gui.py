import sys,os,time
from pathlib import Path
import tkinter as tk
from PIL import ImageGrab
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from potentialtopf import *
path=Path(__file__).parent;root=tk.Tk();errors=[];root.report_callback_exception=lambda t,v,tb:errors.append(str(v));a=App(root);count=0
def check(cond,label):
 global count
 assert cond,label
 count+=1;print("PASS",label)
def flush():root.update();root.update_idletasks()
def shot(name):
 flush();ImageGrab.grab(bbox=(root.winfo_rootx(),root.winfo_rooty(),root.winfo_rootx()+root.winfo_width(),root.winfo_rooty()+root.winfo_height())).save(path/(name+".png"))
def enter(k,value):
 a.entries[k].focus_force();flush();a.fields[k].set(str(value));a.entries[k].event_generate("<Return>");flush()
for w,h in [(1000,660),(1336,738),(1600,900)]:
 root.geometry(f"{w}x{h}+0+0");flush();a.reset();flush()
 check(a.reset_btn.winfo_rooty()+a.reset_btn.winfo_height()<=root.winfo_rooty()+h and a.read_label.winfo_rooty()+a.read_label.winfo_height()<=root.winfo_rooty()+h and a.time_check.winfo_reqwidth()<=a.time_check.winfo_width(),"controls visible "+str(w));shot(f"QM13_Start_{w}")
 check(a.scan() and str(a.entries["pos"].cget("state"))=="disabled","default eigenvalue scan")
 check(not a.show_im.get() and [l.get_label() for l in a.wax.lines].count("Imaginärteil")==0,"imaginary part hidden")
 a.im_check.invoke();flush();check(a.show_im.get() and [l.get_label() for l in a.wax.lines].count("Imaginärteil")==1,"imaginary part toggle on")
 a.im_check.invoke();flush();check(not a.show_im.get() and [l.get_label() for l in a.wax.lines].count("Imaginärteil")==0,"imaginary part toggle off")
 initial_ylim=a.eax.get_ylim()
 enter("n1",4);check(a.p["n1"]==4 and a.eax.get_ylim()==initial_ylim,"fixed energy scale")
 a.rewind_btn.invoke();flush();check(a.p["n1"]==1 and a.cycles==0,"scan rewind")
 a.time_check.invoke();flush();check(not a.scan() and str(a.entries["pos"].cget("state"))=="normal","optional eigenphase")
 enter("pos",25);check(a.cycles==.25,"phase seek "+str(a.cycles))
 a.im_check.invoke();flush();check(max(abs(a.wax.lines[-1].get_ydata()))>0.1,"imaginary curve in phase mode")
 shot(f"QM13_Phase_{w}")
 a.reset_btn.invoke();flush()
 enter("L","0,85");check(a.p["L"]==.85,"decimal L")
 enter("L","NaN");check(a.p["L"]==.85,"invalid")
 enter("L",99);check(a.p["L"]==5,"clamp")
 a.sliders["L"].set(.5);flush();check(a.p["L"]==.5,"slider")
 enter("n1",2);check(a.p["n1"]==2 and a.p["n2"]!=2,"distinct eigenstates")
 a.mode_box.current(1);a.mode_box.event_generate("<<ComboboxSelected>>");flush();check(a.mode.get()==MODES[1] and str(a.entries["n2"].cget("state"))=="normal","superposition")
 for k,v in [("n2",1),("p",35),("phase",30),("lo",10),("hi",70)]:
  enter(k,v);check(a.p[k]==v,"entry "+k)
 enter("pos",125);check(a.cycles==1.25 and a.read_label.winfo_rooty()+a.read_label.winfo_height()<=root.winfo_rooty()+h and not a.time_check.winfo_ismapped(),"seek, full superposition values and controls");shot(f"QM13_Superposition_{w}")
 a.rewind_btn.invoke();flush();check(a.cycles==0,"rewind")
 enter("speed",".25");a.play.invoke();time.sleep(.18);flush();check(a.running and 0<a.cycles<2,"play")
 a.play.invoke();v=a.cycles;time.sleep(.12);flush();check(not a.running and a.cycles==v,"pause")
 enter("lo",100);check(a.p["lo"]==a.p["hi"],"interval bound")
 enter("hi",0);check(a.p["hi"]==a.p["lo"],"interval reversed")
 shot(f"QM13_Grenzfall_{w}")
 a.reset_btn.invoke();flush();check(a.p==DEFAULT and a.mode.get()==MODES[0] and not a.running,"full reset")
# Real timer: preview discrete levels, pause, then continue to final n=8.
a.reset_btn.invoke();flush();enter("speed",2);a.play.invoke()
root.after(1800,root.quit);root.mainloop();check(a.running and a.p["n1"]>=2 and a.cycles==0,"real timer progresses in eigenvalues, no phase oscillation")
a.play.invoke();flush();v=a.p["n1"];root.after(850,root.quit);root.mainloop();check(not a.running and a.p["n1"]==v,"scan pause")
shot("QM13_Eigenwertreihe_1600")
a.play.invoke();root.after(6500,root.quit);root.mainloop();check(not a.running and a.p["n1"]==8 and a.cycles==0,"scan stops at n=8")
a.play.invoke();flush();check(a.running and a.p["n1"]==1,"restart from completed scan")
a.reset_btn.invoke();flush();check(not a.show_im.get() and a.scan() and a.p==DEFAULT,"complete new controls reset")
check(not errors,"no Tk callback errors "+str(errors));print(f"{count}/{count} PASS");root.destroy()
