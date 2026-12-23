#!/usr/bin/env python3
"""QM08 – Einphotonen-Mach-Zehnder und wechselwirkungsfreie Messung (abstrakter Absorber)."""
from __future__ import annotations
from dataclasses import dataclass, replace
import math
import time
import sys
import unittest
import tkinter as tk
from tkinter import ttk
import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle, FancyArrowPatch, Polygon, Arc
from matplotlib.ticker import FuncFormatter, MaxNLocator
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Embedded in each standalone simulation. Tk's Unicode mathematical alphabet
# falls back to another font on Windows, so draw math labels with MathText.
import tkinter as _tk
import tkinter.ttk as _ttk
import tkinter.font as _tkfont
import matplotlib as _mpl
from matplotlib import font_manager as _font_manager
from matplotlib.mathtext import MathTextParser as _MathTextParser
from PIL import Image as _Image, ImageTk as _ImageTk, ImageColor as _ImageColor
from functools import lru_cache as _lru_cache
import numpy as _np

UI_FONT = "DejaVu Sans"
_math_parser = _MathTextParser("agg")

def setup_math_typography(root):
    """Select a sans font available to both Tk and Matplotlib."""
    global UI_FONT
    available = {x.casefold():x for x in _tkfont.families(root)}
    for preferred in ("Arial","DejaVu Sans","Liberation Sans"):
        if preferred.casefold() not in available: continue
        try:
            _font_manager.findfont(_font_manager.FontProperties(family=[preferred]),fallback_to_default=False)
        except ValueError: continue
        UI_FONT = preferred
        break
    _mpl.rcParams.update({"font.family":"sans-serif","font.sans-serif":[UI_FONT,"DejaVu Sans"],
        "mathtext.fontset":"custom","mathtext.rm":UI_FONT,
        "mathtext.it":UI_FONT+":italic","mathtext.bf":UI_FONT+":bold",
        "mathtext.sf":UI_FONT,"mathtext.cal":UI_FONT+":italic",
        "mathtext.tt":UI_FONT,"mathtext.fallback":"stixsans","mathtext.default":"it"})
    _math_rgba.cache_clear()
    return UI_FONT

@_lru_cache(maxsize=256)
def _math_rgba(line, size, dpi, color, family):
    prop=_font_manager.FontProperties(family=[family],size=size,weight="normal")
    parsed=_math_parser.parse(line,dpi=dpi,prop=prop)
    alpha=_np.asarray(parsed.image,dtype=_np.uint8)
    rgba=_np.empty((alpha.shape[0],alpha.shape[1],4),dtype=_np.uint8)
    rgba[:,:,:3]=_ImageColor.getrgb(color)[:3];rgba[:,:,3]=alpha
    return _Image.fromarray(rgba,"RGBA")

def math_photo(master, text, size=10, color="#253946"):
    """Rendered, transparent mixed math/text; multiline values align left."""
    dpi=round(float(master.winfo_fpixels("1i")))
    content=str(text).splitlines() or [" "]
    imgs=[_math_rgba(line or " ",float(size),dpi,color,UI_FONT) for line in content]
    # Stable label height, enough space for descenders and subscripts.
    lineheight=max(round(size*dpi/72*1.35),max(im.height+3 for im in imgs))
    canvas=_Image.new("RGBA",(max(im.width for im in imgs)+3,lineheight*len(imgs)))
    for i,im in enumerate(imgs):canvas.alpha_composite(im,(1,i*lineheight+(lineheight-im.height)//2))
    return _ImageTk.PhotoImage(canvas,master=master)

class MathLabel(_ttk.Label):
    """MathText label with an optional StringVar; native Tk controls stay native."""
    def __init__(self,master,text="",textvariable=None,size=10,color="#253946",**kw):
        self._math_var=textvariable;self._math_text=text;self._math_size=size;self._math_color=color;self._math_last=None
        kw.pop("font",None);kw.pop("foreground",None)
        super().__init__(master,**kw)
        self._math_trace=None
        if textvariable is not None:self._math_trace=textvariable.trace_add("write",self._redraw_math)
        self._redraw_math()
        self.bind("<Destroy>",self._remove_math_trace,add="+")
    def _redraw_math(self,*_):
        new=str(self._math_var.get() if self._math_var is not None else self._math_text)
        if new==self._math_last:return
        self._math_last=new
        self._math_image=math_photo(self,new,self._math_size,self._math_color)
        self.configure(image=self._math_image)
    def _remove_math_trace(self,event):
        if event.widget is self and self._math_trace is not None:
            try:self._math_var.trace_remove("write",self._math_trace)
            except _tk.TclError:pass
            self._math_trace=None



INK="#253946"; BLUE="#246da3"; RED="#ba3b42"; GREEN="#21815e"; PURPLE="#805ca4"; GREY="#7a8791"; GRID="#e0e6ea"; BG="#f2f6f9"; WHITE="#ffffff"
B=np.array([[1,1j],[1j,1]],complex)/np.sqrt(2)
@dataclass(frozen=True)
class Params:
    phi:float=0.
    rate:float=5.
    upper:bool=False
    lower:bool=False
    recombine:bool=True
    def __post_init__(self):
        if not math.isfinite(self.phi) or not 0<=self.phi<=360 or not 1<=self.rate<=30:raise ValueError("Parameter")
def amplitudes(p):
    state=B@np.array([1.,0.]);state[0]*=np.exp(1j*math.radians(p.phi));pre=state.copy()
    state*=np.array([not p.upper,not p.lower]);out=B.conj().T@state if p.recombine else state
    return pre,state,out
def probabilities(p):
    pre,state,out=amplitudes(p);q=np.array([abs(out[0])**2,abs(out[1])**2,abs(pre[0])**2*int(p.upper)+abs(pre[1])**2*int(p.lower)])
    q=np.clip(q,0,1);q[np.abs(q)<1e-14]=0;return q/q.sum()
def witness(p):
    """At dark-port calibration, one absorber causes B click without absorption."""
    return p.recombine and (p.upper!=p.lower) and abs(math.sin(math.radians(p.phi)/2))<1e-12
def fmt(x,d=3):
    return (f"{float(x):.{d}f}".rstrip("0").rstrip(".") if d else f"{float(x):.0f}").replace(".",",").replace("-","−")
class App:
    specs=(("phi",r"Phasenunterschied $\varphi$ / °",0,360,1,0),("rate","Photonen pro s",1,30,1,0))
    def __init__(self,root):
        setup_math_typography(root);self.root=root;self.p=Params();self.running=False;self.sync=False;self.rng=np.random.default_rng(42);self.counts=np.zeros(3,int);self.credit=0.;self.last=time.monotonic();self.event=None;self.eventtime=0.
        root.title("QM08 – Mach-Zehnder-Interferometer");root.geometry("1320x716");root.minsize(1000,645);root.configure(bg=BG);sty=ttk.Style(root);sty.theme_use("clam")
        for typ in ("TFrame","TLabel","TButton","TCheckbutton","TEntry"):sty.configure(typ,background=BG,foreground=INK,font=(UI_FONT,10))
        head=tk.Frame(root,bg="#f5f7fa");head.pack(fill="x");tk.Label(head,text="QM08 – Mach-Zehnder-Interferometer",fg="#203248",bg="#f5f7fa",font=(UI_FONT,17,"bold"),padx=10,pady=7).pack(side="left");tk.Label(head,text="Kursstufe JG1/JG2",fg="#536477",bg="#f5f7fa",font=(UI_FONT,10),padx=10).pack(side="right")
        ctl=ttk.Frame(root,padding=(10,3));self.vars={};self.entries={};self.scales={}
        for i,(k,label,lo,hi,step,d) in enumerate(self.specs):
            f=ttk.Frame(ctl,padding=(4,0));f.grid(row=0,column=i,sticky="ew");ctl.columnconfigure(i,weight=1);f.columnconfigure(0,weight=1);MathLabel(f,text=label,size=10,color=INK).grid(row=0,column=0,columnspan=2,sticky="w")
            v=tk.DoubleVar(value=getattr(self.p,k));self.vars[k]=v;sc=ttk.Scale(f,from_=lo,to=hi,variable=v,command=lambda val,key=k:self.slider(key,val));sc.grid(row=1,column=0,sticky="ew",pady=3);self.scales[k]=sc
            e=ttk.Entry(f,width=7,justify="right",font=(UI_FONT,10));e.insert(0,fmt(getattr(self.p,k),d));e.grid(row=1,column=1,padx=(4,0));self.entries[k]=e;e.bind("<Return>",lambda ev,key=k:self.commit(key));e.bind("<FocusOut>",lambda ev,key=k:self.commit(key))
        options=ttk.Frame(root,padding=(10,2));self.flags={};self.flagbuttons={}
        for label,k in (("Absorber in Weg 1","upper"),("Absorber in Weg 2","lower"),("Zweiter Strahlteiler","recombine")):
            v=tk.BooleanVar(value=getattr(self.p,k));self.flags[k]=v;b=ttk.Checkbutton(options,text=label,variable=v,command=lambda key=k:self.change(key,self.flags[key].get()));b.pack(side="left",padx=4);self.flagbuttons[k]=b
        self.cal=ttk.Button(options,text="Dunkelport-Kalibrierung",command=self.calibrate);self.cal.pack(side="left",padx=3);self.status=ttk.Label(options,text="",foreground=RED);self.status.pack(side="right")
        bar=ttk.Frame(root,padding=(10,3));self.single=ttk.Button(bar,text="Ein Photon",command=lambda:self.fire(1));self.single.pack(side="left",padx=4);self.batch=ttk.Button(bar,text="100 Photonen",command=lambda:self.fire(100));self.batch.pack(side="left",padx=4);self.play=ttk.Button(bar,text="Serie starten",command=self.toggle,width=13);self.play.pack(side="left",padx=4);self.clearbut=ttk.Button(bar,text="Statistik löschen",command=self.clear);self.clearbut.pack(side="left",padx=4);self.resetbut=ttk.Button(bar,text="Startwerte",command=self.reset);self.resetbut.pack(side="left",padx=4)
        self.totalvar=tk.StringVar();MathLabel(bar,textvariable=self.totalvar,size=10,color=INK).pack(side="right",padx=4)
        read=ttk.Frame(root,padding=(12,3));self.readvar=tk.StringVar();MathLabel(read,textvariable=self.readvar,size=9,color=INK).pack(side="left")
        bar.pack(side="bottom",fill="x");ctl.pack(side="bottom",fill="x");options.pack(side="bottom",fill="x");read.pack(side="bottom",fill="x")
        self.figure=Figure(figsize=(12,5),dpi=100,facecolor=WHITE);gs=self.figure.add_gridspec(2,2,width_ratios=(1.35,1),left=.045,right=.95,bottom=.15,top=.89,hspace=.6,wspace=.27);self.ax=self.figure.add_subplot(gs[:,0]);self.pax=self.figure.add_subplot(gs[0,1]);self.sax=self.figure.add_subplot(gs[1,1]);self.canvas=FigureCanvasTkAgg(self.figure,master=root);self.canvas.get_tk_widget().pack(fill="both",expand=True,padx=8,pady=(4,2));self.build();self.render();root.after(50,self.tick)
    def axes(self,a,title):
        a.set_title(title,loc="left",fontweight="bold",fontsize=11,color=INK,pad=4);a.set_ylabel("Anteil / %",fontsize=9,color=INK);a.set_ylim(0,110);a.set_xticks(range(3),[r"$D_A$",r"$D_B$","Absorption"]);a.tick_params(labelsize=8);a.grid(axis="y",color=GRID,linewidth=.7);a.spines[["top","right"]].set_visible(False)
    def build(self):
        a=self.ax;a.clear();self.pax.clear();self.sax.clear();a.set(xlim=(0,11),ylim=(0,8));a.set_aspect("equal",adjustable="box");a.axis("off");a.set_title("Schematisches Einphotonen-Interferometer",loc="left",fontweight="bold",fontsize=11,color=INK)
        # Rays are possible amplitude channels, never a hidden classical trajectory.
        a.plot([.6,2.4],[3.7,3.7],color=INK,lw=2);a.plot([2.4,2.4,5.6],[3.7,6.1,6.1],color=RED,lw=2);a.plot([2.4,5.6],[3.7,3.7],color=BLUE,lw=2)
        self.paths=[a.plot([5.6,7.6],[6.1,6.1],color=RED,lw=2)[0],a.plot([5.6,7.6,7.6],[3.7,3.7,6.1],color=BLUE,lw=2)[0]]
        a.add_patch(Rectangle((.2,3.35),.6,.7,fc="#e4edf4",ec=INK));a.text(.5,2.95,"Quelle",ha="center",fontsize=9,color=INK);a.text(2.4,3.05,"T1",ha="center",fontsize=10,color=INK);a.text(2.4,6.5,"S1",ha="center",fontsize=10,color=INK);a.text(7.6,3.05,"S2",ha="center",fontsize=10,color=INK)
        for x,y in [(2.4,3.7),(2.4,6.1),(7.6,3.7)]:a.plot([x-.25,x+.25],[y-.25,y+.25],color=INK,lw=3)
        self.split2,=a.plot([7.35,7.85],[5.85,6.35],color=INK,lw=3);self.split2.set_visible(self.p.recombine);a.text(7.6,6.5,"T2" if self.p.recombine else "T2 entfernt",ha="center",fontsize=9,color=INK)
        self.phaseplate=Rectangle((4.6,5.84),.24,.52,fc="#dce8f1",ec=PURPLE);a.add_patch(self.phaseplate);self.phasetxt=a.text(4.7,6.7,r"$\varphi$ = "+fmt(self.p.phi,0)+"°",ha="center",fontsize=9,color=PURPLE)
        self.blocks=[]
        for x,y,flag in [(5.6,6.1,self.p.upper),(5.6,3.7,self.p.lower)]:
            k=Rectangle((x-.22,y-.4),.44,.8,fc=GREY,ec=INK);a.add_patch(k);k.set_visible(flag);self.blocks.append(k)
        a.text(3.55,5.8,"Weg 1",color=RED,fontsize=9);a.text(3.55,3.35,"Weg 2",color=BLUE,fontsize=9)
        self.outpaths=[a.plot([7.6,9.7],[6.1,6.1],color=GREEN,lw=2)[0],a.plot([7.6,7.6],[6.1,7.2],color=PURPLE,lw=2)[0]]
        self.detectors=[]
        for x,y,lab,col in [(9.7,6.1,r"$D_A$",GREEN),(7.6,7.2,r"$D_B$",PURPLE)]:
            r=Rectangle((x-.25,y-.25),.5,.5,fc="white",ec=col,lw=1.5);a.add_patch(r);a.text(x+.36,y,lab,color=col,fontsize=11,va="center");self.detectors.append(r)
        self.absorbtxt=a.text(5.5,2.1,"",ha="center",fontsize=11,color=RED);self.eventlabel=a.text(5.5,1.3,"",ha="center",fontsize=10,color=INK);a.text(5.5,.5,"Kohärente Wege sind Amplituden, keine festgelegten Flugbahnen.",ha="center",fontsize=9,color=GREY)
        for ax,ttl in [(self.pax,"Theoretische Wahrscheinlichkeiten"),(self.sax,"Gemessene relative Häufigkeiten")]:self.axes(ax,ttl)
        cols=[GREEN,PURPLE,GREY];self.pb=self.pax.bar(range(3),[0]*3,color=cols,width=.65);self.sb=self.sax.bar(range(3),[0]*3,color=cols,width=.65);self.pt=[self.pax.text(i,0,"",ha="center",fontsize=9) for i in range(3)];self.st=[self.sax.text(i,0,"",ha="center",fontsize=9) for i in range(3)]
    def render(self,draw=True):
        p=self.p;q=probabilities(p);n=int(self.counts.sum());freq=self.counts/n if n else np.zeros(3)
        for bars,txt,vals in [(self.pb,self.pt,q),(self.sb,self.st,freq)]:
            for i,v in enumerate(vals):bars[i].set_height(100*v);txt[i].set_position((i,min(105,100*v+3)));txt[i].set_text(fmt(100*v,1)+" %")
        active=self.event is not None and time.monotonic()-self.eventtime<.55
        for i,r in enumerate(self.detectors):r.set_facecolor([GREEN,PURPLE][i] if active and self.event==i else WHITE)
        self.absorbtxt.set_text("Absorption am idealen Marker" if active and self.event==2 else "")
        self.eventlabel.set_text(("Letztes Ereignis: "+["Detektor A","Detektor B","Absorption"][self.event]) if self.event is not None else "Noch kein Ereignis")
        # Highlight both open amplitude channels; do not animate a single classical path.
        for path,blocked in zip(self.paths,(p.upper,p.lower)):
            path.set_color(GREY if blocked else RED if path is self.paths[0] else BLUE);path.set_linestyle(":" if blocked else "-");path.set_alpha(.6 if blocked else 1)
        for path,prob,col in zip(self.outpaths,q[:2],(GREEN,PURPLE)):
            path.set_color(col if prob>1e-12 else GREY);path.set_linestyle("-" if prob>1e-12 else ":")
        self.totalvar.set(r"$N$ = "+str(n)+r"    $N_A$ = "+str(self.counts[0])+r"    $N_B$ = "+str(self.counts[1])+r"    $N_\mathrm{abs}$ = "+str(self.counts[2]))
        note="Dunkelport B: Klick beweist im idealen Modell einen Absorber, ohne Absorption." if witness(p) else "Dunkelport-Bedingung nur bei kalibrierter Phase, zweitem Strahlteiler und genau einem Absorber."
        self.readvar.set(r"$P_A$ = "+fmt(100*q[0],2)+r" %    $P_B$ = "+fmt(100*q[1],2)+r" %    $P_\mathrm{abs}$ = "+fmt(100*q[2],2)+" %    Summe = 100 %\n"+note+"\nStatistik: einzelne Zufallsereignisse gemäß Born-Regel; kohärente Überlagerung vor der Messung. Einstellungen setzen Statistik zurück.")
        if draw:self.canvas.draw_idle()
    def fire(self,n):
        outcomes=self.rng.choice(3,size=n,p=probabilities(self.p));self.counts+=np.bincount(outcomes,minlength=3);self.event=int(outcomes[-1]);self.eventtime=time.monotonic();self.render()
    def fill(self,k):
        d=next(x[-1] for x in self.specs if x[0]==k);e=self.entries[k];e.delete(0,tk.END);e.insert(0,fmt(getattr(self.p,k),d))
    def change(self,k,v):
        if getattr(self.p,k)==v:return
        self.p=replace(self.p,**{k:v});self.sync=True
        if k in self.vars:self.vars[k].set(v);self.fill(k)
        self.sync=False
        if k!="rate":self.stop();self.counts[:]=0;self.event=None;self.build()
        self.render()
    def slider(self,k,val):
        if self.sync:return
        _,_,lo,hi,step,d=next(x for x in self.specs if x[0]==k);self.change(k,min(hi,max(lo,round(float(val)))));self.fill(k);self.status.configure(text="")
    def commit(self,k):
        try:
            v=float(self.entries[k].get().replace(",",".").replace("−","-"));_,_,lo,hi,step,d=next(x for x in self.specs if x[0]==k)
            if not math.isfinite(v) or not lo<=v<=hi:raise ValueError(k)
            self.change(k,round(v));self.status.configure(text="")
        except ValueError:self.status.configure(text="Ungültiger Wert – vorheriger Wert bleibt.")
        self.fill(k)
    def stop(self):self.running=False;self.credit=0.;self.play.configure(text="Serie starten")
    def toggle(self):
        if self.running:self.stop();return
        self.running=True;self.last=time.monotonic();self.play.configure(text="Pause")
    def clear(self):self.stop();self.counts[:]=0;self.event=None;self.render()
    def syncvals(self):
        self.sync=True
        for k,*_ in self.specs:self.vars[k].set(getattr(self.p,k));self.fill(k)
        for k,v in self.flags.items():v.set(getattr(self.p,k))
        self.sync=False
    def calibrate(self):
        self.stop();self.p=replace(self.p,phi=0,upper=False,lower=False,recombine=True);self.counts[:]=0;self.event=None;self.syncvals();self.build();self.render()
    def reset(self):
        self.stop();self.p=Params();self.counts[:]=0;self.event=None;self.rng=np.random.default_rng(42);self.syncvals();self.status.configure(text="");self.build();self.render()
    def tick(self):
        now=time.monotonic();dt=max(0,now-self.last);self.last=now
        if self.running:
            self.credit+=dt*self.p.rate;n=int(self.credit)
            if n:self.credit-=n;self.fire(n)
        elif self.event is not None and .55<=now-self.eventtime<.7:self.render()
        self.root.after(65,self.tick)
class Tests(unittest.TestCase):
    def test_dark(self):np.testing.assert_allclose(probabilities(Params()),[1,0,0],atol=1e-12)
    def test_phase(self):np.testing.assert_allclose(probabilities(Params(phi=180)),[0,1,0],atol=1e-12)
    def test_block(self):
        for p in (Params(upper=True),Params(lower=True)):np.testing.assert_allclose(probabilities(p),[.25,.25,.5],atol=1e-12);self.assertTrue(witness(p))
    def test_both(self):np.testing.assert_allclose(probabilities(Params(upper=True,lower=True)),[0,0,1])
    def test_open(self):np.testing.assert_allclose(probabilities(Params(recombine=False)),[.5,.5,0])
    def test_norm(self):
        for phi in np.linspace(0,360,101):
            for upper in (False,True):
                for lower in (False,True):
                    for recombine in (False,True):self.assertAlmostEqual(probabilities(Params(phi=phi,upper=upper,lower=lower,recombine=recombine)).sum(),1)
if __name__=="__main__":
    if "--test" in sys.argv:
        r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests));sys.exit(not r.wasSuccessful())
    root=tk.Tk();App(root);root.mainloop()
