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
def glyph(name,angle,location=None,channel_note=None):
 lines=[l for l in a.sketch.lines if l.get_gid()==name+"-axis"]
 check(len(lines)==1,"visible axis "+name)
 line=lines[0];x,y=line.get_data();actual=math.degrees(math.atan2(float(y[1]-y[0]),float(x[1]-x[0])))
 check(abs((actual-angle+90)%180-90)<1e-8,"orientation "+name+" "+str(angle))
 disc=next(p for p in a.sketch.patches if p.get_gid()==name+"-disc")
 check(np.allclose(disc.center,((x[0]+x[1])/2,(y[0]+y[1])/2)),"local center "+name)
 if location is not None:check(np.allclose(disc.center,location),"beam position "+name)
 label=next(t for t in a.sketch.texts if t.get_gid()==name+"-label")
 check(mt(angle)+r"^\circ" in label.get_text(),"degree display "+name)
 if channel_note is not None:check(channel_note in label.get_text(),"selection label "+name)
 box=label.get_window_extent(a.canvas.get_renderer());bounds=a.sketch.get_window_extent(a.canvas.get_renderer())
 check(box.x0>=bounds.x0-1 and box.x1<=bounds.x1+1 and box.y0>=bounds.y0-1 and box.y1<=bounds.y1+1,"label fits "+name)
 check(not box.overlaps(disc.get_window_extent(a.canvas.get_renderer())),"no label on disc "+name)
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
# User feedback: verify actual rendered axes, not just model variables.
root.geometry("1000x690+0+0");flush();a.reset();flush()
glyph("P0",45);glyph("P1",0);glyph("P2",90);glyph("P3",45,(4.65,2.1),"außerhalb")
for ang in (0,45,90,135,180):
 for key,name in (("a1","P1"),("a2","P2"),("theta","P3")):
  a.sliders[key].set(ang);flush();check(a.p[key]==ang,"slider "+key+" "+str(ang));glyph(name,ang,(4.65,2.10) if name=="P3" else None,"außerhalb" if name=="P3" else None)
 glyph("P0",45)
 if ang in (0,45,90,135):shot(f"QM07_Filter_{ang}Grad_1000")
for key,name,ang in (("a1","P1",27.5),("a2","P2",113.5),("theta","P3",67.5)):
 enter(key,fmt(ang,1));check(a.p[key]==ang,"decimal input "+key);glyph(name,ang,(4.65,2.10) if name=="P3" else None,"außerhalb" if name=="P3" else None)
a.mode_box.current(1);a.mode_box.event_generate("<<ComboboxSelected>>");flush();glyph("P3",67.5,(3.45,2.10),"Kanal +");shot("QM07_Filter_Plus_1000")
a.mode_box.current(2);a.mode_box.event_generate("<<ComboboxSelected>>");flush();glyph("P3",157.5,(3.45,2.10),"Kanal −");label=next(t.get_text() for t in a.sketch.texts if t.get_gid()=="P3-label");check(r"\theta="+mt(67.5)+r"^\circ" in label,"orthogonal label includes analyzer setting");shot("QM07_Filter_Minus_1000")
for ang in (0,45,90,135):
 a.sliders["theta"].set(ang);flush();glyph("P3",(ang+90)%180,(3.45,2.10),"Kanal −")
a.analyzer_btn.invoke();flush();check(not any(l.get_gid()=="P3-axis" for l in a.sketch.lines) and any(t.get_gid()=="P3-disabled" for t in a.sketch.texts),"P3 removed and disabled");shot("QM07_Filter_Aus_1000")
a.analyzer_btn.invoke();flush();glyph("P3",135,(3.45,2.10),"Kanal +")
a.reset_btn.invoke();flush();glyph("P0",45);glyph("P1",0);glyph("P2",90);glyph("P3",45,(4.65,2.10),"außerhalb")
check(not errors,"no Tk callback errors "+str(errors));print(f"{count}/{count} PASS");root.destroy()
