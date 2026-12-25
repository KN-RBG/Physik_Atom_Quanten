#!/usr/bin/env python3
"""12 – Franck-Hertz-Versuch, qualitatives Modell für die Kursstufe.
Kein Geräteentwurf; ideales Anregungsmodell Hg (4,9 eV).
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
EX=4.9
def fmt(v,n=3):
    v=float(v)
    if abs(v)<.5*10**(-n):v=0.
    return (f"{v:.{n}f}".rstrip("0").rstrip(".") if n else f"{v:.0f}").replace(".",",").replace("-","−")
def effective(U,K):return max(0.,U-K)
# Illustrative current envelope in a space-charge-like rising regime.
# Arbitrary educational normalization (50 nA at 25 V effective acceleration),
# not a measured characteristic or calibrated tube model.
U_MAX=28.0
I_REF=50.0

def supply(U,K):return I_REF*(effective(U,K)/25.)**1.5 # nA

def peak_indices(us,vs):
    """Resolve visible local maxima; tiny numerical ripples are not peaks."""
    us,vs=np.asarray(us),np.asarray(vs)
    if len(us)<3 or not np.any(vs>0):return np.array([],int)
    tol=.004*max(vs)
    peaks=[]
    for i in np.flatnonzero((vs[1:-1]>vs[:-2])&(vs[1:-1]>=vs[2:]))+1:
        left=vs[(us>=us[i]-EX/2)&(us<=us[i])]
        right=vs[(us>=us[i])&(us<=us[i]+EX/2)]
        if vs[i]-min(left)<tol or vs[i]-min(right)<tol:continue
        if peaks and us[i]-us[peaks[-1]]<EX/2:
            if vs[i]>vs[peaks[-1]]:peaks[-1]=i
        else:peaks.append(i)
    return np.array(peaks,int)
# Finite free path in a uniform model field; fraction of the acceleration length.
# The same exponential waiting-distance model drives trajectories and the mean curve.
FREE_PATH=.075
STEPS=160
NODES,WEIGHTS=np.polynomial.legendre.leggauss(10)
def collisions(E0,U,K,gas,seed=0):
    A=effective(U,K)
    if not gas or A==0:return []
    rng=np.random.default_rng(seed);xs=[];pos=0.
    # A previous collision reduces energy by EX; the next collision can only
    # occur at or after both the next threshold and the previous event.
    for j in range(1,1+int((E0+A)/EX)):
        threshold=max(0.,(j*EX-E0)/A,pos)
        pos=threshold+rng.exponential(FREE_PATH)
        if pos>1:break
        xs.append(pos)
    return xs
def exit_energy(E0,U,K,gas,seed=0):
    return max(0.,E0+effective(U,K)-EX*len(collisions(E0,U,K,gas,seed)))
def fractions(us,G,K,w,gas,steps=STEPS):
    """Mean transmission via a probability-conserving finite-path model.
    Split integration of the initial energies at the transmission threshold,
    then Gauss quadrature. Each finite path cell allows at most one collision.
    """
    us=np.atleast_1d(np.asarray(us,float));A=np.maximum(0,us-K)
    if not gas:
        if w==0:return (A>=G-1e-12).astype(float)
        t=np.clip((G-A)/w,0,1);return 1-3*t*t+2*t*t*t
    if G<=0:return np.ones_like(A)
    if w==0:
        starts=np.zeros((len(us),1));weights=np.ones_like(starts)
    else:
        cut=np.clip(G+EX*np.ceil((A-G)/EX)-A,0,w)
        edges=np.stack([np.zeros_like(cut),cut,np.full_like(cut,w)],axis=1)
        widths=np.diff(edges,axis=1)
        starts=(edges[:,:-1,None]+widths[:,:,None]*(NODES[None,None,:]+1)/2).reshape(len(us),-1)
        weights=(widths[:,:,None]*WEIGHTS[None,None,:]/(2*w)).reshape(len(us),-1)
        z=starts/w;weights*=6*z*(1-z)
    A=A[:,None,None];starts=starts[:,:,None]
    ns=np.arange(1+int((float(A.max())+w)/EX))
    prob=np.zeros((len(us),starts.shape[1],len(ns)));prob[:,:,0]=1.
    # Threshold location for each possible *next* collision.
    threshold=np.divide((ns+1)*EX-starts,A,out=np.full_like(starts+ns,np.inf),where=A>0)
    dx=1/steps
    for i in range(steps):
        L=np.clip((i+1)*dx-np.maximum(i*dx,threshold),0,dx)
        gain=prob*(-np.expm1(-L/FREE_PATH))
        gain[:,:,-1]=0.
        prob-=gain
        prob[:,:,1:]+=gain[:,:,:-1]
    trans=(starts+A-ns*EX>=G-1e-12)
    return np.clip(np.sum(np.sum(prob*trans,axis=2)*weights,axis=1),0,1)
def fraction(U,G,K,w,gas):
    return float(fractions([U],G,K,w,gas)[0])
def current(U,G,K,w,gas):return supply(U,K)*fraction(U,G,K,w,gas)
@_lru_cache(maxsize=24)
def curve(G,K,w,gas):
    us=np.linspace(0,U_MAX,int(U_MAX*20)+1)
    return us,np.array([supply(u,K) for u in us])*fractions(us,G,K,w,gas)
def energy_profile(E0,U,G,K,gas,seed=0):
    A=effective(U,K);positions=collisions(E0,U,K,gas,seed);xs=[0.];es=[E0];lost=0.
    for pos in positions:
        x=min(1.,pos);xs.extend([x,x]);es.extend([max(0,E0+A*x-lost),max(0,E0+A*x-lost-EX)]);lost+=EX
    end=max(0.,E0+A-lost);xs.append(1.);es.append(end)
    collect=end>=G-1e-12
    final=1.25 if collect or G==0 else 1+.25*end/G
    xs.append(final);es.append(max(0.,end-G) if collect else 0.)
    return np.array(xs),np.array(es),positions,collect,final
SPECS=[("U",r"$U_\mathrm{B}$ / V",0,U_MAX,.1,12),("G",r"$U_\mathrm{G}$ / V",0,3,.05,1.5),("K",r"$U_\mathrm{K}$ / V",0,2,.05,.5),("w",r"$w$ / eV",0,1.5,.05,1.5),("speed","Tempo / ×",.25,3,.25,1)]
class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.root=root;self.tk=tk;self.ttk=ttk;setup_math_typography(root);root.title("12 – Franck-Hertz-Versuch");root.geometry("1326x722");root.minsize(1000,690);root.configure(bg=BG)
        sty=ttk.Style(root);sty.theme_use("clam");sty.configure(".",font=(UI_FONT,10),foreground=INK)
        for k in ("TFrame","TLabel","TLabelframe","TRadiobutton","TCheckbutton"):sty.configure(k,background=BG)
        sty.configure("TLabelframe.Label",font=(UI_FONT,12,"bold"),foreground=NAVY,background=BG);sty.configure("Sub.TLabel",font=(UI_FONT,10),foreground=MUTED)
        ttk.Label(root,text="12 – Franck-Hertz-Versuch",font=(UI_FONT,19,"bold"),foreground=NAVY).pack(anchor="w",padx=12,pady=(5,0))
        ttk.Label(root,text="Kursstufe JG1/JG2 · Diskrete Anregungsenergie von Hg-Atomen (4,9 eV) · idealisiertes Modell",style="Sub.TLabel").pack(anchor="w",padx=12,pady=(0,5))
        self.status=tk.StringVar();ttk.Label(root,textvariable=self.status,style="Sub.TLabel").pack(side="bottom",fill="x",padx=10,pady=2)
        body=ttk.Frame(root);body.pack(fill="both",expand=True,padx=7,pady=2);left=ttk.Frame(body,width=340);left.pack(side="left",fill="y",padx=(0,7));left.pack_propagate(False)
        m=ttk.LabelFrame(left,text="Versuch",padding=4);m.pack(fill="x");self.gas=tk.BooleanVar(value=True);self.rad={}
        for val,t in [(True,"Quecksilberdampf (Hg)"),(False,"Vakuum")]:
            w=ttk.Radiobutton(m,text=t,variable=self.gas,value=val,command=self.change_mode);w.pack(anchor="w");self.rad[val]=w
        self.compare=tk.BooleanVar(value=False);self.comparecheck=ttk.Checkbutton(m,text="Beide Kennlinien anzeigen",variable=self.compare,command=self.render);self.comparecheck.pack(anchor="w")
        self.peakmarks=tk.BooleanVar(value=True);self.peakcheck=ttk.Checkbutton(m,text="Abstände der Strommaxima",variable=self.peakmarks,command=self.render);self.peakcheck.pack(anchor="w")
        par=ttk.LabelFrame(left,text="Versuchsparameter",padding=4);par.pack(fill="x");par.columnconfigure(1,weight=1)
        self.p={z[0]:z[-1] for z in SPECS};self.vars={};self.scales={};self.entries={};self.spec={z[0]:z for z in SPECS};self.busy=True
        for i,z in enumerate(SPECS):
            k,l,lo,hi,step,d=z;MathLabel(par,text=l).grid(row=i,column=0,sticky="w");v=tk.StringVar();self.vars[k]=v
            sc=ttk.Scale(par,from_=lo,to=hi,length=100,command=lambda raw,k=k:self.slider(k,raw));sc.grid(row=i,column=1,sticky="ew",padx=3);self.scales[k]=sc
            e=ttk.Entry(par,width=8,justify="right",textvariable=v);e.grid(row=i,column=2);self.entries[k]=e;e.bind("<Return>",lambda ev,k=k:self.commit(k));e.bind("<FocusOut>",lambda ev,k=k:self.commit(k))
        ttk.Label(par,text="w: Breite der Startenergieverteilung",style="Sub.TLabel").grid(row=5,column=0,columnspan=3,sticky="w")
        anim=ttk.LabelFrame(left,text="Elektron / Messreihe",padding=4);anim.pack(fill="x");bar=ttk.Frame(anim);bar.pack(fill="x");self.buttons={}
        for i,(tag,t,cmd) in enumerate([("play","Start",self.play),("next","Neues Elektron",self.new_electron),("rewind","Anfang",self.rewind),("measure","Messpunkt",self.measure),("clear","Messreihe löschen",self.clear_measurements),("reset","Startwerte",self.reset)]):
            w=ttk.Button(bar,text=t,width=1,command=cmd);w.grid(row=i//2,column=i%2,sticky="ew",padx=1,pady=1);bar.columnconfigure(i%2,weight=1,uniform="btn");self.buttons[tag]=w
        self.scan=tk.BooleanVar(value=False);self.scancheck=ttk.Checkbutton(anim,text="Beschleunigungsspannung scannen",variable=self.scan,command=self.scan_changed);self.scancheck.pack(anchor="w")
        lf=ttk.LabelFrame(left,text="Auswertung",padding=4);lf.pack(fill="x");self.read=tk.StringVar();MathLabel(lf,textvariable=self.read,size=9).pack(anchor="w")
        self.fig=Figure(figsize=(8,6),dpi=100,facecolor="white");self.fig.subplots_adjust(left=.13,right=.97,top=.93,bottom=.12,wspace=.31,hspace=.46)
        gs=self.fig.add_gridspec(2,2,height_ratios=[1,1.1]);self.ax0=self.fig.add_subplot(gs[0,0]);self.ax1=self.fig.add_subplot(gs[0,1]);self.ax2=self.fig.add_subplot(gs[1,:]);self.canvas=FigureCanvasTkAgg(self.fig,master=body);self.canvas.get_tk_widget().pack(fill="both",expand=True)
        self.rng=np.random.default_rng();self.E0=self.p["w"]/2;self.seed=0;self.tau=0.;self.running=False;self.job=None;self.measurements=[];self.busy=False;self.sync();self.render();self.status.set("Endliche freie Stoßwege: Auch an Stromminima erreichen einige Elektronen den Auffänger.");root.protocol("WM_DELETE_WINDOW",self.close)
    def sync(self):
        self.busy=True
        for k,v in self.vars.items():v.set(fmt(self.p[k],5));self.scales[k].set(self.p[k])
        self.busy=False
    def slider(self,k,raw):
        if self.busy:return
        lo,hi,step=self.spec[k][2:5];self.set(k,min(hi,max(lo,lo+round((float(raw)-lo)/step)*step)))
    def commit(self,k):
        if self.busy:return
        try:
            v=float(self.vars[k].get().replace(",",".").replace("−","-"));lo,hi=self.spec[k][2:4]
            if not math.isfinite(v) or not lo<=v<=hi:raise ValueError
        except ValueError:self.sync();self.status.set("Ungültige Eingabe – zulässigen Bereich beachten.");return
        self.set(k,v)
    def set(self,k,v):
        if k=="speed":self.p[k]=v;self.sync();return
        if math.isclose(v,self.p[k],rel_tol=0,abs_tol=1e-10):self.sync();return
        self.stop();self.p[k]=v;self.tau=0
        if k=="w":self.E0=v/2
        if k!="U":self.measurements=[];self.status.set("Messreihe wegen geänderten Modellparametern zurückgesetzt.")
        self.sync();self.render()
    def change_mode(self):
        self.stop();self.tau=0.;self.render()
    def scan_changed(self):self.status.set("Spannungsscan: visualisiert statische Zustände, keine reale Zeitmessung." if self.scan.get() else "Animation eines repräsentativen Elektrons.")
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
        now=time.monotonic();dt=(now-self.last)*self.p["speed"];self.last=now;self.tau+=dt*.4
        if self.tau>=1:self.tau%=1;self.E0=float(self.rng.beta(2,2)*self.p["w"]);self.seed=int(self.rng.integers(0,2**32))
        if self.scan.get():
            self.p["U"]=min(U_MAX,self.p["U"]+dt*2);self.sync()
            if self.p["U"]>=U_MAX:self.stop()
        self.render();self.root.update_idletasks()
        if self.running:self.job=self.root.after(85,self.tick)
    def new_electron(self):
        self.stop();self.tau=0;self.E0=float(self.rng.beta(2,2)*self.p["w"]);self.seed=int(self.rng.integers(0,2**32));self.render()
    def rewind(self):
        self.stop();self.tau=0;self.render()
    def measure(self):
        p=self.p;n=400;f=fraction(p["U"],p["G"],p["K"],p["w"],self.gas.get());v=supply(p["U"],p["K"])*self.rng.binomial(n,f)/n
        self.measurements.append((p["U"],v,self.gas.get()));self.status.set("Virtueller Messpunkt: 400 zufällige Durchgänge.");self.render()
    def clear_measurements(self):self.measurements=[];self.status.set("Messreihe gelöscht.");self.render()
    def reset(self):
        self.stop();self.p={z[0]:z[-1] for z in SPECS};self.gas.set(True);self.compare.set(False);self.peakmarks.set(True);self.scan.set(False);self.E0=self.p["w"]/2;self.seed=0;self.tau=0;self.measurements=[];self.sync();self.render()
    def close(self):self.stop();self.root.destroy()
    def axes(self,a,title,xlab,ylab):
        a.clear();a.set_title(title,fontsize=11,color=NAVY,pad=7);a.set_xlabel(xlab,fontsize=10);a.set_ylabel(ylab,fontsize=10);a.tick_params(labelsize=9)
        for axis in (a.xaxis,a.yaxis):axis.set_major_locator(MaxNLocator(5));axis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,2)))
        a.grid(True,color=GRID,linewidth=.7);a.set_axisbelow(True)
    def render(self):
        p=self.p;U,G,K,w=(p[k] for k in ("U","G","K","w"));gas=self.gas.get();x,e,coll,ok,end=energy_profile(self.E0,U,G,K,gas,self.seed)
        progress=self.tau;back=not ok and progress>.75;pos=end*(progress/.75 if progress<=.75 else 1) if not back else end-(end-1)*(progress-.75)/.25
        if ok:pos=end*progress
        col=GREEN if ok else RED
        a=self.ax0;a.clear();a.set_title("Röhre (Schema) und Anregung",fontsize=10,color=NAVY);a.set_xlim(-.09,1.36);a.set_ylim(-1.0,.95);a.axis("off")
        for xx,lab in [(0,"Kathode"),(1,"Netz"),(1.25,"Auffänger")]:a.plot([xx,xx],[-.48,.48],c=INK,lw=3,ls="--" if xx==1 else "-");a.text(xx,-.70 if xx==1.25 else -.55,lab,ha="center",va="top",fontsize=9)
        a.plot([0,1.25],[0,0],c=MUTED,lw=.8,ls=":");a.text(.5,.63,r"$U_\mathrm{B}$",ha="center",fontsize=10);a.text(1.125,.63,r"$U_\mathrm{G}$",ha="center",fontsize=10)
        if gas:
            # fixed dots purely schematic; only threshold collision markers are events.
            for xx in np.linspace(.08,.92,9):
                for yy in [-.27,.27]:a.scatter(xx,yy,s=14,facecolor="#dce7ed",edgecolor="#849eac")
            for z in coll:
                reached=pos>=z or back
                a.scatter(z,0,s=65,facecolors="none",edgecolors=ORANGE,linewidth=1.6,alpha=1 if reached else .4);a.annotate("★",(z,.14),ha="center",color=ORANGE,fontsize=10,alpha=1 if reached else .4)
        a.scatter(pos,0,s=60,c=col,zorder=6,alpha=1 if supply(U,K)>0 else .2);a.text(.62,-.90,"Kein Emissionsstrom im Modell" if supply(U,K)==0 else "Erreicht Auffänger" if ok else "Wird im Gegenfeld zurückgeworfen",ha="center",color=col,fontsize=9)
        a=self.ax1;self.axes(a,"Kinetische Energie",r"$x/l_\mathrm{B}$",r"$E_\mathrm{kin}$ / eV")
        a.plot(x,e,c=BLUE,lw=2);a.axvline(1,c=MUTED,ls=":");a.axhline(G,c=RED,ls="--",lw=1,label=r"$eU_\mathrm{G}$")
        a.scatter(pos,np.interp(pos,x,e),c=col,s=30,zorder=5);a.set_xlim(0,1.27);a.set_ylim(0,max(6,1.12*max(e),G+.4));a.legend(loc="upper right",fontsize=8)
        b=self.ax2;self.axes(b,"Modellkennlinie (keine Messdaten) und virtuelle Messpunkte",r"$U_\mathrm{B}$ / V",r"$I_\mathrm{A}$ / nA")
        us=np.linspace(0,U_MAX,int(U_MAX*20)+1)
        for g,c,t in [(False,MUTED,"Vakuum"),(True,BLUE,"Hg-Dampf")]:
            if self.compare.get() or g==gas:b.plot(*curve(G,K,w,g),c=c,lw=2 if g==gas else 1.4,ls="-" if g else "--",label=t)
            points=[(u,v) for u,v,gg in self.measurements if gg==g]
            if points and (self.compare.get() or g==gas):b.scatter(*np.array(points).T,s=22,c=c,marker="x",label=t+" Messung")
        I=current(U,G,K,w,gas);b.scatter(U,I,c=RED,s=35,zorder=5);b.axvline(U,c=RED,alpha=.5,ls=":");b.set_xlim(0,U_MAX)
        ymax=supply(U_MAX,K);b.set_ylim(0,1.15*ymax)
        if self.peakmarks.get() and (self.compare.get() or gas):
            ux,iy=curve(G,K,w,True);peaks=peak_indices(ux,iy)
            if len(peaks)>1:
                b.scatter(ux[peaks],iy[peaks],s=20,facecolors="white",edgecolors=BLUE,zorder=4)
                for i,j in zip(peaks,peaks[1:]):
                    y=max(iy[i],iy[j])+.045*ymax
                    b.plot([ux[i],ux[i]],[iy[i],y],c=MUTED,lw=.75,ls=":")
                    b.plot([ux[j],ux[j]],[iy[j],y],c=MUTED,lw=.75,ls=":")
                    b.annotate("",xy=(ux[j],y),xytext=(ux[i],y),arrowprops=dict(arrowstyle="<->",color=MUTED,lw=.85))
                    b.annotate(fmt(ux[j]-ux[i],2)+" V",((ux[i]+ux[j])/2,y),xytext=(0,3),textcoords="offset points",ha="center",va="bottom",fontsize=8,color=INK)
        b.legend(loc="upper left",fontsize=8,ncol=2)
        self.read.set("Anregungen: "+str(len(coll))+"   ·   Messpunkte: "+str(len(self.measurements))+"\n$E_\\mathrm{Start}$ = "+fmt(self.E0,3)+" eV\n$E_\\mathrm{Netz}$ = "+fmt(exit_energy(self.E0,U,K,gas,self.seed),3)+" eV\n$ I_\\mathrm{A}$ = "+fmt(I,3)+" nA")
        self.canvas.draw_idle()
if __name__=="__main__":
    import tkinter as tk
    root=tk.Tk();App(root);root.mainloop()
