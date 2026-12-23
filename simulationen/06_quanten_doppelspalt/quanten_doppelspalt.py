#!/usr/bin/env python3
"""06 – Quantenphysikalisches Doppelspaltexperiment, JG1/JG2.
Einzelereignisse, Born-Wahrscheinlichkeit, verschlossene oder markierte Wege.
Python 3, NumPy, Matplotlib, Tkinter, Pillow.
"""
from __future__ import annotations
import math,time
import numpy as np
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter,MaxNLocator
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


NAVY="#203248";INK="#253946";BG="#f5f7fa";MUTED="#536477";GRID="#dce4ec";BLUE="#1759a7";GREEN="#16805d";ORANGE="#b56c18";PURPLE="#805ca4";RED="#b6383d"
H=6.62607015e-34;M=9.1093837139e-31;E=1.602176634e-19;C=299792458.
def fmt(v,n=3):
    v=float(v)
    if abs(v)<.5*10**(-n):v=0.
    return (f"{v:.{n}f}".rstrip("0").rstrip(".") if n else f"{v:.0f}").replace(".",",").replace("-","−")
def electron_lambda(U):
    K=E*U;return H/math.sqrt(2*M*K*(1+K/(2*M*C*C))) # m
def quantum_components(x_mm,lam,b1,b2,d,L):
    # SI geometry, x in mm. Common amplitude factor scaled by d to remain finite.
    u=np.asarray(x_mm)*1e-3/(lam*L);phase=np.pi*d*u
    return (b1/d*np.sinc(b1*u)*np.exp(1j*phase),b2/d*np.sinc(b2*u)*np.exp(-1j*phase))
def quantum_raw(x,lam,b1,b2,d,L,slits="both",which=False):
    a,b=quantum_components(x,lam,b1,b2,d,L)
    if slits=="left":return abs(a)**2
    if slits=="right":return abs(b)**2
    return abs(a)**2+abs(b)**2 if which else abs(a+b)**2
def classical_raw(x,b1,b2,d,L,slits="both"):
    # Gaussian angular spread and slit-dependent effective blur (geometrical model).
    # Approximate uniform aperture variance b²/12; x/d/b in mm.
    sig=lambda b:math.sqrt((3*L)**2+b*b/12)
    def one(b,mean):
        sd=sig(b);return b*np.exp(-.5*((np.asarray(x)-mean)/sd)**2)/(math.sqrt(2*np.pi)*sd)
    a=one(b1,-d/2);b=one(b2,d/2)
    return a if slits=="left" else b if slits=="right" else a+b
def normalized(x,y):
    norm=np.trapezoid(y,x)
    if not norm>0:raise ValueError("Keine Wahrscheinlichkeitsmasse")
    return y/norm
def distribution(mode,p,slits,which):
    if mode=="classical":
        d,b1,b2,L=(p[k] for k in ("d","b1","b2","L"));half=d/2+5*max(math.hypot(3*L,b1/math.sqrt(12)),math.hypot(3*L,b2/math.sqrt(12)));x=np.linspace(-half,half,6001)
        raw=classical_raw(x,b1,b2,d,L,slits);mix=classical_raw(x,b1,b2,d,L,"both")
        lam=None
    else:
        L=p["L"];scale=1e-6 if mode=="photon" else 1e-9;d,b1,b2=(p[k]*scale for k in ("d","b1","b2"))
        lam=p["lam"]*1e-9 if mode=="photon" else electron_lambda(p["U"])
        # Show at least five central fringes and two single-slit lobes, sampled finely.
        half=1000*lam*L*max(2/min(b1,b2),5/d);x=np.linspace(-half,half,12001)
        raw=quantum_raw(x,lam,b1,b2,d,L,slits,which);mix=quantum_raw(x,lam,b1,b2,d,L,which=True)
    y=normalized(x,raw);m=normalized(x,mix)
    c=np.r_[0,np.cumsum((y[1:]+y[:-1])/2*np.diff(x))];c/=c[-1]
    return x,y,m,c,lam
def sample_hits(x,c,n,rng):return np.interp(rng.random(n),c,x)
SP={
 "classical":[("d",r"$d$ / mm",10,40,1,20),("b1",r"$b_1$ / mm",1,8,.25,4),("b2",r"$b_2$ / mm",1,8,.25,4),("L",r"$L$ / m",.5,2,.05,1)],
 "photon":[("lam",r"$\lambda$ / nm",400,750,5,550),("d",r"$d$ / µm",80,400,5,150),("b1",r"$b_1$ / µm",8,60,1,30),("b2",r"$b_2$ / µm",8,60,1,30),("L",r"$L$ / m",.5,2,.05,1)],
 "electron":[("U",r"$U$ / V",20,2000,10,150),("d",r"$d$ / nm",80,400,5,150),("b1",r"$b_1$ / nm",8,60,1,30),("b2",r"$b_2$ / nm",8,60,1,30),("L",r"$L$ / m",.5,2,.05,1)]}
RATE=("rate","Treffer / s",1,500,1,40)
class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.root=root;self.tk=tk;self.ttk=ttk;setup_math_typography(root);root.title("06 – Quantenphysikalisches Doppelspaltexperiment");root.geometry("1326x722");root.minsize(1000,690);root.configure(bg=BG)
        sty=ttk.Style(root);sty.theme_use("clam");sty.configure(".",font=(UI_FONT,10),foreground=INK)
        for k in ("TFrame","TLabel","TLabelframe","TRadiobutton","TCheckbutton"):sty.configure(k,background=BG)
        sty.configure("TLabelframe.Label",font=(UI_FONT,12,"bold"),foreground=NAVY,background=BG);sty.configure("Sub.TLabel",font=(UI_FONT,10),foreground=MUTED)
        ttk.Label(root,text="06 – Quantenphysikalisches Doppelspaltexperiment",font=(UI_FONT,19,"bold"),foreground=NAVY).pack(anchor="w",padx=12,pady=(5,0))
        self.sub=tk.StringVar();ttk.Label(root,textvariable=self.sub,style="Sub.TLabel").pack(anchor="w",padx=12,pady=(0,5))
        self.status=tk.StringVar();ttk.Label(root,textvariable=self.status,style="Sub.TLabel").pack(side="bottom",fill="x",padx=10,pady=2)
        body=ttk.Frame(root);body.pack(fill="both",expand=True,padx=7,pady=2);left=ttk.Frame(body,width=340);left.pack(side="left",fill="y",padx=(0,7));left.pack_propagate(False)
        m=ttk.LabelFrame(left,text="Objekte",padding=3);m.pack(fill="x");self.mode=tk.StringVar(value="photon");self.rad={}
        for k,t in [("classical","Kugeln (klassisch)"),("photon","Photonen"),("electron","Elektronen")]:
            w=ttk.Radiobutton(m,text=t,variable=self.mode,value=k,command=self.change_mode);w.pack(anchor="w");self.rad[k]=w
        sl=ttk.LabelFrame(left,text="Spalte",padding=3);sl.pack(fill="x");self.slits=tk.StringVar(value="both");self.srad={}
        for k,t in [("left","Links"),("right","Rechts"),("both","Beide")]:
            w=ttk.Radiobutton(sl,text=t,variable=self.slits,value=k,command=self.new_experiment);w.pack(side="left",expand=True);self.srad[k]=w
        self.par=ttk.LabelFrame(left,text="Versuchsparameter",padding=3);self.par.pack(fill="x");self.par.columnconfigure(1,weight=1)
        v=ttk.LabelFrame(left,text="Auswertung",padding=3);v.pack(fill="x")
        self.which=tk.BooleanVar(value=False);self.whichcheck=ttk.Checkbutton(v,text="Wegmarkierung (keine Interferenz)",variable=self.which,command=self.new_experiment);self.whichcheck.pack(anchor="w")
        self.theory=tk.BooleanVar(value=True);self.theorycheck=ttk.Checkbutton(v,text="Theoriekurve",variable=self.theory,command=self.redraw);self.theorycheck.pack(anchor="w")
        self.compare=tk.BooleanVar(value=False);self.comparecheck=ttk.Checkbutton(v,text="Inkohärente Summe zum Vergleich",variable=self.compare,command=self.redraw);self.comparecheck.pack(anchor="w")
        anim=ttk.LabelFrame(left,text="Einzelereignisse",padding=3);anim.pack(fill="x")
        bar=ttk.Frame(anim);bar.pack(fill="x");self.buttons={}
        for i,(tag,t,cmd) in enumerate([("play","Start",self.play),("one","+1",lambda:self.add(1)),("many","+100",lambda:self.add(100)),("clear","Anfang",self.clear),("reset","Startwerte",self.reset)]):
            w=ttk.Button(bar,text=t,width=1,command=cmd);w.grid(row=i//3,column=i%3,sticky="ew",padx=1,pady=1);bar.columnconfigure(i%3,weight=1,uniform="btn");self.buttons[tag]=w
        self.rateframe=ttk.Frame(anim);self.rateframe.pack(fill="x");self.rateframe.columnconfigure(1,weight=1)
        self.read=tk.StringVar();MathLabel(anim,textvariable=self.read,size=9).pack(anchor="w",pady=2)
        self.fig=Figure(figsize=(8,6),dpi=100,facecolor="white");self.fig.subplots_adjust(left=.13,right=.97,top=.93,bottom=.12,wspace=.31,hspace=.46)
        gs=self.fig.add_gridspec(2,2,height_ratios=[1,1.05]);self.ax0=self.fig.add_subplot(gs[0,0]);self.ax1=self.fig.add_subplot(gs[0,1]);self.ax2=self.fig.add_subplot(gs[1,:]);self.canvas=FigureCanvasTkAgg(self.fig,master=body);self.canvas.get_tk_widget().pack(side="left",fill="both",expand=True)
        self.params={m:{z[0]:z[-1] for z in sp} for m,sp in SP.items()};self.rate=40;self.rng=np.random.default_rng();self.running=False;self.job=None;self.busy=False;self.acc=0.;self.hits=np.empty(0);self.yhits=np.empty(0);self.total=0;self.spec={};self.vars={};self.entries={};self.scales={}
        self.change_mode();root.protocol("WM_DELETE_WINDOW",self.close)
    @property
    def p(self):return self.params[self.mode.get()]
    def row(self,parent,i,z):
        k,l,lo,hi,step,d=z;self.spec[k]=z;MathLabel(parent,text=l).grid(row=i,column=0,sticky="w")
        v=self.tk.StringVar();self.vars[k]=v;sc=self.ttk.Scale(parent,from_=lo,to=hi,length=100,command=lambda raw,k=k:self.slider(k,raw));sc.grid(row=i,column=1,sticky="ew",padx=3);self.scales[k]=sc
        e=self.ttk.Entry(parent,width=8,justify="right",textvariable=v);e.grid(row=i,column=2);self.entries[k]=e;e.bind("<Return>",lambda ev,k=k:self.commit(k));e.bind("<FocusOut>",lambda ev,k=k:self.commit(k))
    def change_mode(self):
        self.stop();self.busy=True
        for parent in (self.par,self.rateframe):
            for w in parent.winfo_children():w.destroy()
        self.spec={};self.vars={};self.entries={};self.scales={}
        for i,z in enumerate(SP[self.mode.get()]):self.row(self.par,i,z)
        self.row(self.rateframe,0,RATE);self.whichcheck.state(["disabled"] if self.mode.get()=="classical" else ["!disabled"])
        self.sub.set("Kursstufe JG1/JG2 · Klassische Mischung bzw. kohärente Wahrscheinlichkeitsamplituden; Einzelereignisse zufällig.")
        self.busy=False;self.sync();self.new_experiment()
    def sync(self):
        self.busy=True
        for k,v in self.vars.items():val=self.rate if k=="rate" else self.p[k];v.set(fmt(val,5));self.scales[k].set(val)
        self.busy=False
    def set(self,k,v):
        if k=="rate":self.rate=v;self.sync();return
        if v==self.p[k]:self.sync();return
        self.p[k]=v;self.sync();self.new_experiment()
    def slider(self,k,raw):
        if self.busy or k not in self.vars:return
        lo,hi,step=self.spec[k][2:5];self.set(k,min(hi,max(lo,lo+round((float(raw)-lo)/step)*step)))
    def commit(self,k):
        if self.busy or k not in self.vars:return
        try:
            v=float(self.vars[k].get().replace(",",".").replace("−","-"));lo,hi=self.spec[k][2:4]
            if not math.isfinite(v) or not lo<=v<=hi:raise ValueError
        except ValueError:self.sync();self.status.set("Ungültige Eingabe – zulässigen Bereich beachten.");return
        self.set(k,v)
    def stop(self):
        self.running=False
        if self.job is not None:self.root.after_cancel(self.job);self.job=None
        self.buttons["play"].configure(text="Start")
    def play(self):
        if self.running:self.stop();return
        self.running=True;self.last=time.monotonic();self.buttons["play"].configure(text="Pause");self.tick()
    def tick(self):
        self.job=None
        if not self.running:return
        now=time.monotonic();self.acc+=(now-self.last)*self.rate;self.last=now;n=int(self.acc);self.acc-=n
        if n:self.add(n)
        self.root.update_idletasks();self.job=self.root.after(65,self.tick)
    def new_experiment(self):
        self.stop();self.x,self.y,self.mix,self.cdf,self.lam=distribution(self.mode.get(),self.p,self.slits.get(),self.which.get());self.clear()
        self.status.set("Neue Verteilung – bisherige Treffer zurückgesetzt.")
    def clear(self):
        self.stop();self.hits=np.empty(0);self.yhits=np.empty(0);self.total=0;self.acc=0;self.redraw()
    def add(self,n):
        n=min(int(n),50000-self.total)
        if n<=0:self.stop();self.status.set("50 000 Treffer erreicht – Anfang für neue Messung.");return
        self.status.set("")
        hit=sample_hits(self.x,self.cdf,n,self.rng);self.hits=np.r_[self.hits,hit];self.yhits=np.r_[self.yhits,self.rng.random(n)];self.total+=n;self.redraw_hits()
    def reset(self):
        self.stop();self.params={m:{z[0]:z[-1] for z in sp} for m,sp in SP.items()};self.rate=40;self.mode.set("photon");self.slits.set("both");self.which.set(False);self.theory.set(True);self.compare.set(False);self.change_mode()
    def close(self):self.stop();self.root.destroy()
    def axes(self,a,title,xlab,ylab):
        a.clear();a.set_title(title,fontsize=11,color=NAVY,pad=7);a.set_xlabel(xlab,fontsize=10);a.set_ylabel(ylab,fontsize=10);a.tick_params(labelsize=9)
        for axis in (a.xaxis,a.yaxis):axis.set_major_locator(MaxNLocator(5));axis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,3)))
        a.grid(True,color=GRID,linewidth=.7);a.set_axisbelow(True)
    def redraw(self):
        a=self.ax0;a.clear();a.set_title("Doppelspalt (Schema, keine Quantenbahn)",fontsize=10,color=NAVY,pad=5);a.set_xlim(-.15,3.15);a.set_ylim(-1.3,1.35);a.axis("off")
        a.scatter([0],[0],s=90,c=ORANGE);a.text(0,-.22,"Quelle",ha="center",fontsize=9)
        # Show alternatives, never a realized quantum path. Both ports labeled as x<0/x>0.
        for sy,tag in [(-.45,"left"),(.45,"right")]:
            enabled=self.slits.get() in (tag,"both");a.plot([0,1.4],[0,sy],color=BLUE,ls="--",alpha=.7 if enabled else .1)
            if enabled:
                for q in [-.8,0,.8]:a.plot([1.4,2.85],[sy,q],color=BLUE,ls="--",alpha=.32)
            else:a.plot([1.4,1.4],[sy-.12,sy+.12],color=INK,lw=6)
            a.text(1.48,sy,"1" if tag=="left" else "2",fontsize=9,va="center")
        for lo,hi in [(-1.15,-.57),(-.33,.33),(.57,1.15)]:a.plot([1.4,1.4],[lo,hi],c=INK,lw=5)
        a.plot([2.85,2.85],[-1.15,1.15],c=INK,lw=2);a.text(2.85,-1.23,"Schirm",ha="center",fontsize=9);a.text(1.4,-1.23,"Spalte",ha="center",fontsize=9);a.text(2.15,1.06,r"$L$",ha="center",fontsize=10)
        desc="Klassische Alternativen" if self.mode.get()=="classical" else "Wegmarkierung: Alternativen unterscheidbar" if self.which.get() and self.slits.get()=="both" else "Quantenwege nicht festgelegt"
        a.text(1.48,.88,desc,ha="center",fontsize=8,color=MUTED)
        self.redraw_hits()
    def redraw_hits(self):
        a=self.ax1;a.clear();a.set_title("Schirm: einzelne zufällige Treffer",fontsize=11,color=NAVY,pad=7);a.set_facecolor("#14202a");a.set_xlim(self.x[0],self.x[-1]);a.set_ylim(0,1);a.set_yticks([]);a.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,2)));a.set_xlabel(r"$x$ / mm",fontsize=10)
        if self.total:a.scatter(self.hits[-15000:],self.yhits[-15000:],s=3,c="#e9e9ff",alpha=.57,linewidths=0);a.scatter(self.hits[-1],self.yhits[-1],s=17,c="#ffbd56",linewidths=0,zorder=3)
        b=self.ax2;self.axes(b,"Trefferstatistik und theoretische Wahrscheinlichkeitsdichte",r"$x$ / mm",r"$w$ / mm$^{-1}$")
        # Fixed bins, use counts/(N bin width), matched normalized density.
        nb=120
        if self.lam is not None:
            step=1000*self.lam*self.p["L"]/(self.p["d"]*(1e-6 if self.mode.get()=="photon" else 1e-9));nb=max(120,int(math.ceil((self.x[-1]-self.x[0])/step*8)))
        bins=np.linspace(self.x[0],self.x[-1],nb+1)
        if self.total:
            counts,_=np.histogram(self.hits,bins);b.stairs(counts/(self.total*np.diff(bins)),bins,fill=True,color="#a5bdd6",label="Trefferstatistik",alpha=.8)
        if self.theory.get():b.plot(self.x,self.y,c=GREEN,lw=2,label="Theorie (Born-Regel)" if self.mode.get()!="classical" else "Theorie (klassisch)")
        if self.compare.get():b.plot(self.x,self.mix,c=ORANGE,lw=1.5,ls="--",label="Unterscheidbare Wege")
        # For small N scale with actual counts; no clipping.
        b.set_xlim(self.x[0],self.x[-1]);b.set_ylim(bottom=0)
        if b.get_legend_handles_labels()[0]:b.legend(loc="upper right",fontsize=8)
        text="Treffer: "+str(self.total)+(" (letzte 15000 sichtbar)" if self.total>15000 else "")
        if self.lam is not None:text+="\n$\\lambda$ = "+fmt(self.lam*1e9,5)+" nm"
        self.read.set(text);self.canvas.draw_idle()
if __name__=="__main__":
    import tkinter as tk
    root=tk.Tk();App(root);root.mainloop()
