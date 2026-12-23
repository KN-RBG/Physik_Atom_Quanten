#!/usr/bin/env python3
"""QM02 – Hallwachs-Versuch, didaktisches Modell ohne reale UV-Geräteanleitung."""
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
H=6.62607015e-34;C0=299792458.;QE=1.602176634e-19;PHI=4.3;CAP=20e-12;V0=5.;DURATION=12.
@dataclass(frozen=True)
class Params:
    lam:float=254.
    intensity:float=1.
    tempo:float=1.
    charge:int=-1
    glass:bool=False
    def __post_init__(self):
        if not (200<=self.lam<=700 and 0<=self.intensity<=3 and .25<=self.tempo<=3 and self.charge in (-1,0,1)):raise ValueError("Parameter")
def model(p):
    eph=H*C0/(p.lam*1e-9)/QE;k=max(0.,eph-PHI);trans=not(p.glass and p.lam<400);emit=eph>PHI and trans
    return dict(eph=eph,k=k,trans=trans,emit=emit,rate=p.intensity if emit else 0.)
def voltage(p,t):
    t=np.asarray(t,float);z=model(p);v=p.charge*V0;k=z["k"];r=z["rate"]
    if r<=0 or v>=k:return np.zeros_like(t)+v
    cross=max(0.,-v/r)
    # Didactic escape-rate model: constant for negative plate, linearly decreasing
    # with positive retarding surface voltage, approaches stopping potential.
    positive=max(0.,v)
    return np.where(t<=cross,v+r*t,k-(k-positive)*np.exp(-r*np.maximum(0,t-cross)/k))
def escaped_count(p,t):return CAP*(voltage(p,t)-p.charge*V0)/QE
def fmt(x,d=3):
    x=float(x)
    if abs(x)<1e-12:return "0"
    if abs(x)<10**(-d) or abs(x)>=1e5:
        e=math.floor(math.log10(abs(x)));return fmt(x/10**e,d)+r" $\cdot 10^{"+str(e)+"}$"
    return (f"{x:.{d}f}".rstrip("0").rstrip(".") if d else f"{x:.0f}").replace(".",",").replace("-","−")
class App:
    specs=(("lam",r"Wellenlänge $\lambda$ / nm",200,700,1,0),("intensity","Relative Photonenrate ×",0,3,.1,1),("tempo","Tempo ×",.25,3,.25,2))
    def __init__(self,root):
        setup_math_typography(root);self.root=root;self.p=Params();self.t=0.;self.running=False;self.last=0.;self.sync=False
        root.title("QM02 – Hallwachs-Versuch");root.geometry("1320x716");root.minsize(1000,645);root.configure(bg=BG)
        sty=ttk.Style(root);sty.theme_use("clam")
        for typ in ("TFrame","TLabel","TButton","TCheckbutton","TRadiobutton","TEntry"):sty.configure(typ,background=BG,foreground=INK,font=(UI_FONT,10))
        head=tk.Frame(root,bg="#f5f7fa");head.pack(fill="x");tk.Label(head,text="QM02 – Hallwachs-Versuch",fg="#203248",bg="#f5f7fa",font=(UI_FONT,17,"bold"),padx=10,pady=7).pack(side="left");tk.Label(head,text="Kursstufe JG1/JG2",fg="#536477",bg="#f5f7fa",font=(UI_FONT,10),padx=10).pack(side="right")
        ctl=ttk.Frame(root,padding=(10,3));self.vars={};self.entries={};self.scales={}
        for i,(k,label,lo,hi,step,d) in enumerate(self.specs):
            f=ttk.Frame(ctl,padding=(4,0));f.grid(row=0,column=i,sticky="ew");ctl.columnconfigure(i,weight=1);f.columnconfigure(0,weight=1);MathLabel(f,text=label,size=10,color=INK).grid(row=0,column=0,columnspan=2,sticky="w")
            v=tk.DoubleVar(value=getattr(self.p,k));self.vars[k]=v;sc=ttk.Scale(f,from_=lo,to=hi,variable=v,command=lambda val,key=k:self.slider(key,val));sc.grid(row=1,column=0,sticky="ew",pady=3);self.scales[k]=sc
            e=ttk.Entry(f,width=7,justify="right",font=(UI_FONT,10));e.insert(0,fmt(getattr(self.p,k),d));e.grid(row=1,column=1,padx=(4,0));self.entries[k]=e;e.bind("<Return>",lambda ev,key=k:self.commit(key));e.bind("<FocusOut>",lambda ev,key=k:self.commit(key))
        options=ttk.Frame(root,padding=(10,2));self.charge=tk.IntVar(value=-1);self.chargebuttons={}
        for label,k in (("Negativ geladen",-1),("Neutral",0),("Positiv geladen",1)):
            b=ttk.Radiobutton(options,text=label,value=k,variable=self.charge,command=lambda:self.change("charge",self.charge.get()));b.pack(side="left",padx=4);self.chargebuttons[k]=b
        self.glass=tk.BooleanVar(value=False);self.glasscheck=ttk.Checkbutton(options,text="Glasfilter",variable=self.glass,command=lambda:self.change("glass",self.glass.get()));self.glasscheck.pack(side="left",padx=4)
        self.uv=ttk.Button(options,text="UV (254 nm)",command=lambda:self.change("lam",254.));self.uv.pack(side="left",padx=3);self.visible=ttk.Button(options,text="Sichtbar (550 nm)",command=lambda:self.change("lam",550.));self.visible.pack(side="left",padx=3)
        self.status=ttk.Label(options,text="",foreground=RED);self.status.pack(side="right")
        bar=ttk.Frame(root,padding=(10,3));self.play=ttk.Button(bar,text="Start",command=self.toggle,width=9);self.play.pack(side="left",padx=4);self.begin=ttk.Button(bar,text="Anfang",command=self.rewind,width=10);self.begin.pack(side="left",padx=4);self.resetbut=ttk.Button(bar,text="Startwerte",command=self.reset,width=12);self.resetbut.pack(side="left",padx=4);self.timevar=tk.DoubleVar(value=0.);self.timescale=ttk.Scale(bar,from_=0,to=DURATION,variable=self.timevar,command=self.scrub);self.timescale.pack(side="left",fill="x",expand=True,padx=8);self.time_text=tk.StringVar();MathLabel(bar,textvariable=self.time_text,size=10,color=INK).pack(side="right",padx=4)
        read=ttk.Frame(root,padding=(12,3));self.readvar=tk.StringVar();MathLabel(read,textvariable=self.readvar,size=9,color=INK).pack(side="left")
        bar.pack(side="bottom",fill="x");ctl.pack(side="bottom",fill="x");options.pack(side="bottom",fill="x");read.pack(side="bottom",fill="x")
        self.figure=Figure(figsize=(12,5),dpi=100,facecolor=WHITE);gs=self.figure.add_gridspec(2,2,width_ratios=(1.15,1),left=.045,right=.94,bottom=.15,top=.9,hspace=.6,wspace=.24);self.ax=self.figure.add_subplot(gs[:,0]);self.vax=self.figure.add_subplot(gs[0,1]);self.nax=self.figure.add_subplot(gs[1,1]);self.canvas=FigureCanvasTkAgg(self.figure,master=root);self.canvas.get_tk_widget().pack(fill="both",expand=True,padx=8,pady=(4,2));self.build();self.render();root.after(50,self.tick)
    def axes(self,a,title,xlabel,ylabel):
        a.set_title(title,loc="left",fontweight="bold",fontsize=11,color=INK,pad=4);a.set_xlabel(xlabel,fontsize=9,color=INK);a.set_ylabel(ylabel,fontsize=9,color=INK);a.tick_params(labelsize=8);a.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,2)));a.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,2)));a.grid(color=GRID,linewidth=.7);a.spines[["top","right"]].set_visible(False)
    def build(self):
        a=self.ax;a.clear();self.vax.clear();self.nax.clear();a.set(xlim=(0,10),ylim=(0,8));a.set_aspect("equal",adjustable="box");a.axis("off");a.set_title("Prinzipbild – Zinkplatte und Elektroskop",loc="left",fontweight="bold",fontsize=11,color=INK)
        a.add_patch(Rectangle((.5,5.9),1.2,.9,color="#d7e3ed",ec=INK));a.text(1.1,7.15,"Lichtquelle",ha="center",color=INK,fontsize=10)
        a.add_patch(Rectangle((5.5,5.9),3.7,.3,fc="#a0a9b0",ec=INK));a.text(7.35,6.45,"Zinkplatte",ha="center",color=INK,fontsize=10)
        a.plot([7.35,7.35],[5.9,3.8],color=INK,lw=2);a.add_patch(Rectangle((6.1,1.15),2.5,3.25,fc="#f0f3f5",ec=INK,lw=1));a.plot([7.35,7.35],[3.8,2],color=INK,lw=2);self.needle,=a.plot([7.35,7.35],[3.8,2],color=RED,lw=2);a.text(7.35,.8,"Elektroskop (Betrag der Ladung)",ha="center",fontsize=9,color=INK)
        self.filter=Rectangle((3.45,5.4),.28,1.8,fc="#b5e3ef",ec=BLUE,alpha=.7);a.add_patch(self.filter);self.filtertext=a.text(3.6,7.45,"Glasfilter",ha="center",fontsize=9,color=BLUE)
        self.rays=[];self.particles=[];self.charges=[]
        for i in range(6):
            ray=FancyArrowPatch((1.7,6.35),(5.5,6.05),arrowstyle="-|>",mutation_scale=12,color=PURPLE,lw=1.2);a.add_patch(ray);self.rays.append(ray)
            dot=a.plot([],[],"o",color=BLUE,ms=5)[0];self.particles.append(dot)
            self.charges.append(a.text(5.8+i*.55,6.03,"",ha="center",va="center",fontsize=11,color=INK,fontweight="bold"))
        self.info=a.text(5.2,4.9,"",ha="center",color=INK,fontsize=10)
        self.axes(self.vax,"Ladungszustand der Platte",r"$t$ / s",r"Potential $U$ / V");self.vax.set(xlim=(0,DURATION),ylim=(-5.6,5.6));self.vax.axhline(0,color=GREY,lw=.9);self.vline,=self.vax.plot([],[],color=RED,lw=2);self.vdot,=self.vax.plot([],[],"o",color=RED,ms=4)
        self.axes(self.nax,"Entwichene Elektronen",r"$t$ / s",r"Anzahl $N$ / $10^9$");self.nax.set(xlim=(0,DURATION),ylim=(0,1.02));self.nline,=self.nax.plot([],[],color=BLUE,lw=2);self.ndot,=self.nax.plot([],[],"o",color=BLUE,ms=4)
    def render(self,draw=True):
        p=self.p;z=model(p);v=float(voltage(p,self.t));n=float(escaped_count(p,self.t));ts=np.linspace(0,self.t,max(2,int(40*self.t)+2));self.vline.set_data(ts,voltage(p,ts));self.vdot.set_data([self.t],[v]);self.nline.set_data(ts,escaped_count(p,ts)/1e9);self.ndot.set_data([self.t],[n/1e9]);self.nax.set_ylim(0,max(.1,float(escaped_count(p,DURATION))/1e9*1.12))
        self.filter.set_visible(p.glass);self.filtertext.set_visible(p.glass);raycol=PURPLE if p.lam<400 else GREEN if p.lam<590 else RED
        active=max(0,min(6,math.ceil(p.intensity*2)));esc=z["emit"] and p.intensity>0 and v<z["k"]-1e-5;returning=z["emit"] and p.intensity>0 and not esc
        for i,r in enumerate(self.rays):
            r.set_visible(i<active);r.set_color(raycol);r.set_positions((1.7,6.0+.12*i),(5.5 if z["trans"] else 3.45,5.95+.045*i))
            dot=self.particles[i];dot.set_visible(i<active and (esc or returning) and self.t>0);phase=(self.t*.9+i/6)%1;xx=5.65+phase*1.2 if esc else 5.65+.6*math.sin(math.pi*phase);yy=6.28+phase*1.0 if esc else 6.28+.5*math.sin(math.pi*phase);dot.set_data([xx],[yy])
            show=i<max(0,min(6,math.ceil(abs(v)/V0*6)));self.charges[i].set_text(("+" if v>0 else "−") if show else "");self.charges[i].set_color(RED if v>0 else BLUE)
        angle=math.radians(42*min(1,abs(v)/V0));self.needle.set_data([7.35,7.35+1.8*math.sin(angle)],[3.8,3.8-1.8*math.cos(angle)])
        msg="Kein Licht" if p.intensity==0 else "UV blockiert" if not z["trans"] else "Photonenergie zu klein" if not z["emit"] else "Elektronen entweichen" if esc else "Elektronen kehren zurück"
        self.info.set_text(msg);self.info.set_color(GREEN if esc else GREY)
        self.readvar.set(r"$E_\mathrm{Ph}=hc/\lambda$ = "+fmt(z["eph"])+r" eV    $W_A$ = 4,3 eV (Zn, Modellwert)    $E_\mathrm{kin,max}$ = "+fmt(z["k"])+r" eV    $U$ = "+fmt(v)+r" V    $Q$ = "+fmt(CAP*v*1e12)+r" pC    $N$ = "+fmt(n,2)+"\n"+msg+". Positive Ladung bleibt bei ausreichend positivem Potential; neutrale Platte kann sich schwach positiv aufladen.\nEntladungsdauer, Kapazität und Zeiger sind didaktische Modellwerte; kein realer UV-Aufbau.")
        self.sync=True;self.timevar.set(self.t);self.time_text.set(r"$t$ = "+fmt(self.t,2)+" s");self.sync=False
        if draw:self.canvas.draw_idle()
    def fill(self,k):
        d=next(x[-1] for x in self.specs if x[0]==k);e=self.entries[k];e.delete(0,tk.END);e.insert(0,fmt(getattr(self.p,k),d))
    def change(self,k,v):
        if getattr(self.p,k)==v:return
        self.p=replace(self.p,**{k:v});self.sync=True
        if k in self.vars:self.vars[k].set(v);self.fill(k)
        self.sync=False
        if k!="tempo":self.stop();self.t=0
        self.render()
    def slider(self,k,val):
        if self.sync:return
        _,_,lo,hi,step,d=next(x for x in self.specs if x[0]==k);self.change(k,min(hi,max(lo,round(lo+round((float(val)-lo)/step)*step,5))));self.status.configure(text="")
    def commit(self,k):
        try:
            v=float(self.entries[k].get().replace(",",".").replace("−","-"));_,_,lo,hi,step,d=next(x for x in self.specs if x[0]==k)
            if not math.isfinite(v) or not lo<=v<=hi:raise ValueError(k)
            self.change(k,round(lo+round((v-lo)/step)*step,5));self.status.configure(text="")
        except ValueError:self.status.configure(text="Ungültiger Wert – vorheriger Wert bleibt.")
        self.fill(k)
    def scrub(self,v):
        if self.sync:return
        self.stop();self.t=max(0,min(DURATION,float(v)));self.render()
    def toggle(self):
        if self.running:self.stop();return
        if self.t>=DURATION:self.t=0
        self.last=time.monotonic();self.running=True;self.play.configure(text="Pause")
    def stop(self):self.running=False;self.play.configure(text="Start")
    def rewind(self):self.stop();self.t=0.;self.render()
    def reset(self):
        self.stop();self.p=Params();self.t=0.;self.sync=True
        for k,*_ in self.specs:self.vars[k].set(getattr(self.p,k));self.fill(k)
        self.charge.set(self.p.charge);self.glass.set(self.p.glass);self.sync=False;self.status.configure(text="");self.render()
    def tick(self):
        now=time.monotonic();dt=max(0,now-self.last);self.last=now
        if self.running:
            self.t=min(DURATION,self.t+dt*self.p.tempo)
            if self.t>=DURATION:self.stop()
            self.render(draw=False);self.canvas.draw()
        self.root.after(65,self.tick)
class Tests(unittest.TestCase):
    def test_energy(self):self.assertAlmostEqual(model(Params())["eph"],1239.841984/254,places=7)
    def test_uv(self):self.assertGreater(voltage(Params(),10),-V0);self.assertLessEqual(voltage(Params(),12),model(Params())["k"])
    def test_glass(self):self.assertEqual(voltage(Params(glass=True),12),-V0)
    def test_visible(self):self.assertEqual(voltage(Params(lam=550),12),-V0)
    def test_positive(self):self.assertEqual(voltage(Params(charge=1),12),V0)
    def test_neutral(self):self.assertGreater(voltage(Params(charge=0),12),0)
    def test_flux(self):
        self.assertAlmostEqual(voltage(Params(intensity=2),2),voltage(Params(intensity=1),4));self.assertEqual(model(Params(intensity=0))["k"],model(Params())["k"])
    def test_charge_balance(self):self.assertAlmostEqual(escaped_count(Params(),4)*QE,CAP*(voltage(Params(),4)+V0))
if __name__=="__main__":
    if "--test" in sys.argv:
        r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests));sys.exit(not r.wasSuccessful())
    root=tk.Tk();App(root);root.mainloop()
