#!/usr/bin/env python3
"""03 – Photoeffekt: Gegenspannungs- und Haltepotentialmethode."""
from __future__ import annotations
import math,time
import numpy as np
from dataclasses import dataclass,replace
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.ticker import FuncFormatter,MaxNLocator
from matplotlib.patches import Rectangle,Circle
INK="#253946"; NAVY="#193c58"; BLUE="#1759a7"; GREEN="#16805d"; RED="#b6383d"; PURPLE="#805ca4"; MUTED="#536477"; GRID="#dce4ec"; BG="#f2f6f9"; WHITE="#ffffff"; BORDER="#d4dfe8"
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
    heights=[max(round(size*dpi/72*1.18),im.height+2) for im in imgs]
    canvas=_Image.new("RGBA",(max(im.width for im in imgs)+3,sum(heights)))
    y=0
    for im,h in zip(imgs,heights):
        canvas.alpha_composite(im,(1,y+(h-im.height)//2));y+=h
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



import tkinter as tk
from tkinter import ttk
H=6.62607015e-34;C=299792458.;Q=1.602176634e-19
HC=H*C/Q*1e9
MATERIALS={"Kalium (Modell)":2.30,"Cäsium (Modell)":1.90,"Natrium (Modell)":2.75,"Zink (Modell)":4.30}
LEDS={"Blau – 472 nm":472.,"Grün 1 – 505 nm":505.,"Grün 2 – 525 nm":525.,"Gelb – 588 nm":588.,"Rot – 611 nm":611.}
MODES=("Gegenspannungsmethode","Haltepotentialmethode")
@dataclass(frozen=True)
class Parameters:
    wavelength:float=472.
    irradiance:float=70.
    aperture:float=100.
    voltage:float=0.
    material:str="Kalium (Modell)"
    light:bool=True
    source:str="Filter"
    led:str="Blau – 472 nm"
DEFAULT=Parameters()
def photon_energy(p):return HC/p.wavelength
def frequency(p):return C/(p.wavelength*1e-9)/1e14
def threshold(p):return MATERIALS[p.material]*Q/H/1e14
def kinetic(p):return max(0.,photon_energy(p)-MATERIALS[p.material])
def emitted(p):return p.light and kinetic(p)>1e-12 and p.irradiance>0 and p.aperture>0
def saturation(p):return 2*p.irradiance/100*(p.aperture/100)**2*p.wavelength/500 if emitted(p) else 0.
def current(p,U):
    U=np.asarray(U,dtype=float);E=kinetic(p)
    return saturation(p)*np.clip(1-U/E,0,1) if E>1e-12 else np.zeros_like(U)
def hold(p,t):
    E=kinetic(p);I=saturation(p);return E*(-np.expm1(-I*np.asarray(t)/E)) if E>1e-12 else np.zeros_like(np.asarray(t))
def measured(p):
    return round(kinetic(p),2) if emitted(p) else None
def fit(points):
    if len(points)<2 or np.ptp([r[0] for r in points])<1e-9:return None
    a,b=np.polyfit([r[0] for r in points],[r[1] for r in points],1)
    return a*Q/1e14,-b
def fmt(x,d=3):
    return f"{x:.{d}f}".rstrip("0").rstrip(".").replace(".",",").replace("-","−") if d else str(round(x)).replace("-","−")
def sci(v,d=3):
    if not v:return "0"
    exp=math.floor(math.log10(abs(v)));return fmt(v/10**exp,d)+r"\cdot10^{"+str(exp)+"}"
class App:
    def __init__(self,root):
        self.root=root;setup_math_typography(root);root.title("03 – Photoeffekt: Gegenspannung und Haltepotential")
        root.geometry("1366x768");root.minsize(1000,645);root.configure(bg=BG);s=ttk.Style(root);s.theme_use("clam");s.configure(".",font=(UI_FONT,10),background=BG,foreground=INK);s.configure("TButton",padding=3)
        self.p=DEFAULT;self.mode=MODES[0];self.t=0.;self.running=False;self.last=time.monotonic();self.points=[];self.guard=True;self.fields={};self.vars={};self.scales={}
        head=ttk.Frame(root,padding=(10,6));head.pack(fill="x");ttk.Label(head,text="03 – Photoeffekt: Gegenspannung und Haltepotential",font=(UI_FONT,16,"bold"),foreground=NAVY).pack(anchor="w");ttk.Label(head,text="Fotozelle · Lichtquanten · virtuelle Messreihe nach der Einstein-Gleichung").pack(anchor="w")
        body=ttk.Frame(root,padding=(8,0,8,7));body.pack(fill="both",expand=True)
        side=ttk.Frame(body,width=306);side.pack(side="left",fill="y");side.pack_propagate(False);sc=tk.Canvas(side,background=BG,highlightthickness=0);sc.pack(side="left",fill="both",expand=True);bar=ttk.Scrollbar(side,orient="vertical",command=sc.yview);bar.pack(side="right",fill="y");sc.configure(yscrollcommand=bar.set)
        pane=ttk.Frame(sc,padding=3);wid=sc.create_window(0,0,window=pane,anchor="nw");pane.bind("<Configure>",lambda e:sc.configure(scrollregion=sc.bbox("all")));sc.bind("<Configure>",lambda e:sc.itemconfigure(wid,width=e.width))
        self.modevar=tk.StringVar(value=self.mode);self.modebox=ttk.Combobox(pane,textvariable=self.modevar,values=MODES,state="readonly");self.modebox.pack(fill="x",pady=2);self.modebox.bind("<<ComboboxSelected>>",self.change_mode)
        self.mat=tk.StringVar(value=self.p.material);self.matbox=ttk.Combobox(pane,textvariable=self.mat,values=tuple(MATERIALS),state="readonly");self.matbox.pack(fill="x",pady=2);self.matbox.bind("<<ComboboxSelected>>",lambda e:self.material_changed())
        self.source=tk.StringVar(value=self.p.source);self.sourcebox=ttk.Combobox(pane,textvariable=self.source,values=("Filter","LED"),state="readonly");self.sourcebox.pack(fill="x",pady=2);self.sourcebox.bind("<<ComboboxSelected>>",self.source_changed)
        self.led=tk.StringVar(value=self.p.led);self.ledbox=ttk.Combobox(pane,textvariable=self.led,values=tuple(LEDS),state="readonly");self.ledbox.pack(fill="x",pady=2);self.ledbox.bind("<<ComboboxSelected>>",self.led_changed)
        for k,lab,lo,hi in (("wavelength",r"Wellenlänge $\lambda$ in nm",250,750),("irradiance",r"Bestrahlungsstärke $S$ in %",0,100),("aperture",r"Blendenöffnung $d/d_0$ in %",0,100),("voltage",r"Gegenspannung $U$ in V",-1,4)):
            row=ttk.Frame(pane);row.pack(fill="x");MathLabel(row,text=lab,size=9).grid(row=0,column=0,sticky="w");v=tk.StringVar();e=ttk.Entry(row,textvariable=v,width=8);e.grid(row=0,column=1,sticky="e");row.columnconfigure(0,weight=1);r=ttk.Scale(row,from_=lo,to=hi,command=lambda x,key=k:self.slide(key,x));r.grid(row=1,column=0,columnspan=2,sticky="ew");self.fields[k]=e;self.vars[k]=v;self.scales[k]=r;e.bind("<Return>",lambda ev,key=k:self.commit(key));e.bind("<FocusOut>",lambda ev,key=k:self.commit(key))
        self.light=tk.BooleanVar(value=True);self.lightbtn=ttk.Checkbutton(pane,text="Licht eingeschaltet",variable=self.light,command=self.light_changed);self.lightbtn.pack(anchor="w",pady=2)
        r=ttk.Frame(pane);r.pack(fill="x",pady=3);self.playbtn=ttk.Button(r,text="Start",command=self.toggle);self.playbtn.pack(side="left",fill="x",expand=True);self.rewindbtn=ttk.Button(r,text="Anfang",command=self.rewind);self.rewindbtn.pack(side="right",fill="x",expand=True)
        self.measurebtn=ttk.Button(pane,text="Idealen Messwert erfassen",command=self.record);self.measurebtn.pack(fill="x",pady=2);self.clearbtn=ttk.Button(pane,text="Messreihe löschen",command=self.clear);self.clearbtn.pack(fill="x",pady=2);self.resetbtn=ttk.Button(pane,text="Standardwerte",command=self.reset);self.resetbtn.pack(fill="x",pady=2)
        self.status=tk.StringVar();ttk.Label(pane,textvariable=self.status,foreground=RED,wraplength=275).pack(fill="x")
        ttk.Label(pane,text="Lichtquanten lösen Elektronen aus; bei gleicher Frequenz ändert mehr Licht die Rate, nicht die maximale Energie. LED als Lichtquelle, nicht als exakte Umkehrmessung; Röntgenspektrum siehe IF11. Parameterwechsel: neuer Versuch.",wraplength=275,justify="left").pack(anchor="w",pady=4)
        right=ttk.Frame(body,padding=(7,0,0,0));right.pack(side="left",fill="both",expand=True);self.info=tk.StringVar();MathLabel(right,textvariable=self.info,size=9,color=NAVY).pack(anchor="w",fill="x",pady=2)
        self.fig=Figure(figsize=(9,6),dpi=100,facecolor=WHITE);gs=self.fig.add_gridspec(2,2,left=.10,right=.95,top=.93,bottom=.13,wspace=.31,hspace=.42,height_ratios=[1,1.15]);self.cell=self.fig.add_subplot(gs[0,:]);self.iv=self.fig.add_subplot(gs[1,0]);self.ef=self.fig.add_subplot(gs[1,1]);self.canvas=FigureCanvasTkAgg(self.fig,master=right);self.canvas.get_tk_widget().pack(fill="both",expand=True)
        self.guard=False;self.sync();self.draw();root.after(90,self.tick)
    def sync(self):
        self.guard=True
        for k in self.vars:self.vars[k].set(fmt(getattr(self.p,k)));self.fields[k].xview_moveto(0);self.scales[k].set(getattr(self.p,k))
        self.modevar.set(self.mode);self.mat.set(self.p.material);self.source.set(self.p.source);self.led.set(self.p.led);self.light.set(self.p.light)
        self.ledbox.configure(state="readonly" if self.p.source=="LED" else "disabled")
        for k,disable in (("wavelength",self.p.source=="LED"),("voltage",self.mode==MODES[1])):
            for w in (self.fields[k],self.scales[k]):w.configure(state="disabled" if disable else "normal")
        self.playbtn.configure(text="Pause" if self.running else "Start");self.guard=False
    def changed(self,p,clear=False):
        self.p=p;self.running=False;self.t=0.;self.last=time.monotonic()
        if clear:self.points=[]
        self.status.set("");self.sync();self.draw()
    def change_mode(self,e=None):self.mode=self.modevar.get();self.changed(self.p)
    def material_changed(self):self.changed(replace(self.p,material=self.mat.get()),True)
    def source_changed(self,e=None):
        source=self.source.get();self.changed(replace(self.p,source=source,wavelength=LEDS[self.p.led] if source=="LED" else self.p.wavelength))
    def led_changed(self,e=None):self.changed(replace(self.p,led=self.led.get(),wavelength=LEDS[self.led.get()]))
    def light_changed(self):self.changed(replace(self.p,light=self.light.get()))
    def commit(self,k):
        if self.guard:return
        try:
            v=float(self.vars[k].get().replace(",",".").replace("−","-"))
            if abs(v-getattr(self.p,k))<.00051:return
            self.set_value(k,v)
        except ValueError as e:self.status.set(str(e));self.sync()
    def slide(self,k,v):
        if self.guard:return
        v=float(v)
        if abs(v-getattr(self.p,k))<1e-8:return
        try:self.set_value(k,round(v,2))
        except ValueError as e:self.status.set(str(e));self.sync()
    def set_value(self,k,v):
        limits={"wavelength":(250,750),"irradiance":(0,100),"aperture":(0,100),"voltage":(-1,4)}
        lo,hi=limits[k]
        if not math.isfinite(v) or not lo<=v<=hi:raise ValueError("Wert außerhalb des vorgesehenen Bereichs.")
        self.changed(replace(self.p,**{k:v}))
    def toggle(self):self.running=not self.running;self.last=time.monotonic();self.sync()
    def rewind(self):self.running=False;self.t=0;self.sync();self.draw()
    def tick(self):
        now=time.monotonic()
        if self.running:
            self.t=min(20,self.t+min(.3,now-self.last));self.draw(True)
            if self.t>=20:self.running=False;self.sync()
        self.last=now;self.root.after(85,self.tick)
    def record(self):
        U=measured(self.p)
        if U is None:self.status.set("Kein auswertbarer Photostrom.");return
        f=frequency(self.p);self.points=[row for row in self.points if abs(row[0]-f)>1e-10]+[(f,U)];self.points.sort()
        self.status.set("Idealer Messwert auf 0,01 V gerundet.");self.draw()
    def clear(self):self.points=[];self.status.set("");self.draw()
    def reset(self):self.mode=MODES[0];self.changed(DEFAULT,True)
    def draw(self,immediate=False):
        p=self.p;E=kinetic(p);U=p.voltage if self.mode==MODES[0] else float(hold(p,self.t));I=float(current(p,U));f=frequency(p);g=threshold(p);r=fit(self.points)
        msg=rf"$E_{{\\gamma}}={fmt(photon_energy(p))}\,\mathrm{{eV}}$   $E_{{\\mathrm{{A}}}}={fmt(MATERIALS[p.material])}\,\mathrm{{eV}}$   $f={fmt(f)}\cdot10^{{14}}\,\mathrm{{Hz}}$   $f_{{\\mathrm{{gr}}}}={fmt(g)}\cdot10^{{14}}\,\mathrm{{Hz}}$"
        # use single backslash MathText commands
        msg=msg.replace("\\\\","\\")
        self.info.set(msg+"\n"+rf"$E_{{\mathrm{{kin,max}}}}={fmt(E) if E>0 else 0}\,\mathrm{{eV}}$   $U_{{\mathrm{{max}}}}={fmt(E) if E>0 else 0}\,\mathrm{{V}}$   $U={fmt(U)}\,\mathrm{{V}}$   $I_{{\mathrm{{F}}}}={fmt(I)}\,\mathrm{{nA}}$"+("   $t="+fmt(self.t,1)+r"\,\mathrm{s}$" if self.mode==MODES[1] else "")+"\n"+(rf"Fit: $h={sci(r[0])}\,\mathrm{{Js}}$   $E_{{\mathrm{{A}}}}={fmt(r[1])}\,\mathrm{{eV}}$" if r else "Fit: mindestens zwei verschiedene Frequenzen mit Photostrom erfassen.")+("" if emitted(p) else " · Kein Photostrom"))
        for ax in (self.cell,self.iv,self.ef):ax.clear()
        ax=self.cell;ax.set_xlim(0,10);ax.set_ylim(0,3.8);ax.axis("off");ax.set_title("Fotozelle – schematische Elektronenbewegung",fontsize=11,color=NAVY)
        ax.add_patch(Rectangle((2.3,.55),6,2.7,facecolor="#f4f8fc",edgecolor=MUTED,lw=1.4));ax.plot([7.4,7.4],[.9,2.9],lw=6,color=MUTED);ax.text(7.5,3.05,"Fotokathode"+(" (+)" if U>0 else " (−)" if U<0 else ""),fontsize=9,ha="right")
        ax.plot([3.5,3.5],[.85,1.55],color=MUTED,lw=4);ax.plot([3.5,3.5],[2.25,2.95],color=MUTED,lw=4);ax.text(3.55,3.05,"Ringanode"+(" (−)" if U>0 else " (+)" if U<0 else ""),fontsize=9,ha="left")
        ax.text(.12,2.6,"Lichtquelle",fontsize=9);ax.plot([1.7,1.7],[.9,1.7-p.aperture*.003],color=MUTED,lw=5);ax.plot([1.7,1.7],[2.1+p.aperture*.003,2.9],color=MUTED,lw=5);ax.text(1.7,.65,"Blende",ha="center",fontsize=9)
        if p.light and p.aperture>0 and p.irradiance>0:
            col="#8e63c1" if p.wavelength<440 else "#28769d" if p.wavelength<490 else "#48a25e" if p.wavelength<560 else "#dc9a39" if p.wavelength<610 else RED
            for y in np.linspace(1.72,2.08,max(1,int(5*p.irradiance/100))):ax.annotate("",(7.25,y),(.3,y),arrowprops={"arrowstyle":"->","color":col,"lw":1.1})
        if emitted(p):
            frac=I/max(saturation(p),1e-12)
            for i in range(10):
                tt=(self.t*.7+i/10)%1.;energy=E*(i+.5)/10;reach=U<=0 or energy>=U;path=(1-tt if reach else abs(1-2*tt));xx=3.65+3.55*path if reach else 7.2-(3.55*min(1,energy/max(U,1e-12)))*(1-path)
                ax.add_patch(Circle((xx,1.05+(.19*i)),.052,color=BLUE))
        ax.annotate("",(3.55,.48),(7.35,.48),arrowprops={"arrowstyle":"<->","color":PURPLE});ax.text(5.45,.12,rf"$U={fmt(U)}\,\mathrm{{V}}$  · Konvention: positive Gegenspannung bremst",ha="center",fontsize=9,color=PURPLE)
        ax=self.iv;ax.grid(color=GRID);ax.set_title("Photostrom / Spannung",fontsize=10,color=NAVY)
        if self.mode==MODES[0]:
            us=np.unique(np.r_[np.linspace(-1,4,501),E]);ax.plot(us,current(p,us),color=BLUE,lw=1.8);ax.scatter([U],[I],color=RED,s=30);ax.axvline(E,color=PURPLE,ls="--");ax.set_xlim(-1,4);ax.set_xlabel(r"Gegenspannung $U$ in V");ax.set_ylabel(r"$I_\mathrm{F}$ in nA");ax.set_ylim(0,max(2.5,saturation(p)*1.1))
        else:
            tt=np.linspace(0,20,401);ax.plot(tt,hold(p,tt),color=BLUE,ls="--",alpha=.4);real=tt[tt<=self.t];real=np.r_[real,self.t];ax.plot(real,hold(p,real),color=BLUE,lw=2);ax.axhline(E,color=PURPLE,ls="--");ax.scatter([self.t],[U],color=RED,s=24);ax.set_xlabel(r"Zeit $t$ in s (Modell)");ax.set_ylabel(r"Haltepotential $U$ in V");ax.set_xlim(0,20);ax.set_ylim(0,max(1,E*1.12))
        ax=self.ef;ax.grid(color=GRID);ax.set_title("Virtuelle Messreihe",fontsize=10,color=NAVY);fq=np.linspace(3.8,12.2,300);law=H/Q*1e14*fq-MATERIALS[p.material];ax.plot(fq,np.where(law>=0,law,np.nan),color=GREEN,lw=1.6,label="Einstein");ax.axvline(g,color=MUTED,ls=":");ax.set_xlim(3.8,12.2);ax.set_ylim(-.2,3.7)
        if self.points:ax.scatter(*zip(*self.points),color=BLUE,label="Messwerte",s=27)
        if r:ax.plot(fq,r[0]/Q*1e14*fq-r[1],ls="--",color=RED,label="Fit")
        if emitted(p):ax.scatter([f],[E],color=PURPLE,s=22,label="aktuell")
        ax.set_xlabel(r"Frequenz $f$ in $10^{14}$ Hz");ax.set_ylabel(r"$E_{\mathrm{kin,max}}$ in eV");ax.legend(loc="upper left",fontsize=8)
        for ax in (self.iv,self.ef):
            ax.xaxis.set_major_locator(MaxNLocator(5));ax.yaxis.set_major_locator(MaxNLocator(5));ax.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,2)));ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,2)))
        self.canvas.draw() if immediate else self.canvas.draw_idle()
def main():
    r=tk.Tk();App(r);r.mainloop()
if __name__=="__main__":main()
