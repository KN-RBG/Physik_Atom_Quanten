#!/usr/bin/env python3
"""QM14 – Radiale Schrödinger-Gleichung, SciPy-freie Finite-Differenzen und Matching."""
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



from functools import lru_cache
INK="#253946"; BLUE="#246da3"; RED="#ba3b42"; GREEN="#21815e"; PURPLE="#805ca4"; GREY="#7a8791"; GRID="#e0e6ea"; BG="#f2f6f9"; WHITE="#ffffff"
RY=13.605693122994; A0=.0529177210903; HSTEP=.025; RMAX=120.
@dataclass(frozen=True)
class Params:
    Z:int=1
    ell:int=0
    n:int=1
    coarse:float=-13.6
    fine:float=0.
    view:float=30.
    raw:bool=False
    def __post_init__(self):
        if not (1<=self.Z<=3 and 0<=self.ell<=3 and self.ell+1<=self.n<=5 and -14*self.Z**2<=self.coarse<=-.5*self.Z**2 and abs(self.fine)<=.1*self.Z**2 and 10<=self.view<=120):raise ValueError("Parameter")
    @property
    def energy(self):return self.coarse+self.fine
    @property
    def eps(self):return self.energy/(RY*self.Z**2)
def potential(r,l):return -2/np.asarray(r)+l*(l+1)/np.asarray(r)**2
@lru_cache(maxsize=8)
def grid(l,h=HSTEP,rmax=RMAX):
    n=round(rmax/h);r=np.linspace(0,rmax,n+1);V=potential(r[1:-1],l);d=2/h**2+V
    return r,V,d
def sturm(e,d,h):
    off2=1/h**4;pv=float(d[0]-e);count=int(pv<0)
    for v in d[1:]:
        if abs(pv)<1e-14:pv=-1e-14
        pv=float(v-e)-off2/pv;count+=int(pv<0)
    return count
@lru_cache(maxsize=64)
def eigenvalue(l,n,h=HSTEP,rmax=RMAX):
    r,V,d=grid(l,h,rmax);idx=n-l-1;lo=-1.1;hi=-.005
    if sturm(hi,d,h)<=idx:raise ValueError("Eigenwert außerhalb Gittergrenze")
    for _ in range(45):
        mid=(lo+hi)/2
        if sturm(mid,d,h)<=idx:lo=mid
        else:hi=mid
    return (lo+hi)/2
def matching(l,e,h=HSTEP,rmax=RMAX):
    """Second-order FD recurrence with regular u(0)=0 and Dirichlet u(R)=0.
    Forward/backward branches scaled independently; no normalization of arbitrary trials.
    """
    r,V,d=grid(l,h,rmax);N=len(r);coef=2+h*h*(V-e)
    f=np.zeros(N);f[1]=h**(l+1)
    for i in range(1,N-1):f[i+1]=coef[i-1]*f[i]-f[i-1]
    b=np.zeros(N);b[-2]=1.
    for i in range(N-2,0,-1):b[i-1]=coef[i-1]*b[i]-b[i+1]
    dis=1+e*l*(l+1);turn=(1+math.sqrt(max(0,dis)))/(-e) if e<0 else rmax*.5
    i0=int(round(np.clip(turn,1.5,rmax*.75)/h));span=round(.75/h)
    idx=np.arange(max(3,i0-span),min(N-3,i0+span)+1)
    # Choose away from either branch zero, not using an analytical eigenfunction.
    ff=np.abs(f[idx]);bb=np.abs(b[idx]);score=ff/max(ff.max(),1e-300)*bb/max(bb.max(),1e-300);i=int(idx[np.argmax(score)])
    # Wronskian of adjacent grid points, normalized to finite scale.
    fs=f[i:i+2]/max(np.linalg.norm(f[i:i+2]),1e-300);bs=b[i:i+2]/max(np.linalg.norm(b[i:i+2]),1e-300)
    # In discrete equation logarithmic derivative mismatch is directly equivalent.
    residual=float(fs[0]*bs[1]-fs[1]*bs[0])
    left=f[:i+1]/f[i];right=b[i:]/b[i];joint=np.concatenate((left,right[1:]))
    scale=max(np.max(abs(joint)),1e-300);trial=joint/scale
    rawlog=np.log10(np.maximum(abs(f),1e-300)/max(np.max(abs(f[:i+1])),1e-300))
    return dict(r=r,i=i,trial=trial,rawlog=rawlog,residual=residual,forward=f,backward=b)
def integral(v,r):return float(np.sum((v[:-1]+v[1:])*.5*np.diff(r)))
def state(p):
    numerical=eigenvalue(p.ell,p.n);theory=-1/p.n**2;matched_n=min(range(p.ell+1,6),key=lambda n:abs(p.eps-eigenvalue(p.ell,n)));near=abs(p.eps-eigenvalue(p.ell,matched_n))<5e-8
    q=matching(p.ell,p.eps)
    if near:
        u=q["trial"];norm=math.sqrt(integral(u*u,q["r"]));u=u/norm
        if u[np.argmax(abs(u))]<0:u=-u
        density=u*u;nodes=int(np.sum(u[1:q["i"]]*u[2:q["i"]+1]<0))
    else:u=q["trial"];density=None;nodes=None
    q.update(numeric=numerical,theory=theory,near=near,matched_n=matched_n if near else None,u=u,density=density,nodes=nodes)
    return q
def fmt(x,d=3):
    x=float(x)
    if abs(x)<1e-14:return "0"
    if abs(x)<10**(-d) or abs(x)>=1e5:
        e=math.floor(math.log10(abs(x)));return fmt(x/10**e,d)+r" $\cdot 10^{"+str(e)+"}$"
    return (f"{x:.{d}f}".rstrip("0").rstrip(".") if d else f"{x:.0f}").replace(".",",").replace("-","−")
class App:
    specs=(("Z",r"Kernladungszahl $Z$",1,3,1,0),("ell",r"Bahndrehimpuls $\ell$",0,3,1,0),("n",r"Vergleichszustand $n$",1,5,1,0),("view",r"Darstellung bis $\rho=Zr/a_0$",10,120,1,0),("coarse",r"Energie Grobwert $E$ / eV",-14,-.5,.1,6),("fine",r"Feinwert $\Delta E$ / eV",-.1,.1,.0001,6))
    def __init__(self,root):
        setup_math_typography(root);self.root=root;self.p=Params();self.sync=False;self.pending=None;self.cache=None;self.last_text={}
        root.title("QM14 – Radiale Schrödinger-Gleichung");root.geometry("1320x716");root.minsize(1000,645);root.configure(bg=BG);sty=ttk.Style(root);sty.theme_use("clam")
        for typ in ("TFrame","TLabel","TButton","TCheckbutton","TEntry"):sty.configure(typ,background=BG,foreground=INK,font=(UI_FONT,10))
        head=tk.Frame(root,bg="#f5f7fa");head.pack(fill="x");tk.Label(head,text="QM14 – Radiale Schrödinger-Gleichung",fg="#203248",bg="#f5f7fa",font=(UI_FONT,17,"bold"),padx=10,pady=7).pack(side="left");tk.Label(head,text="Kursstufe JG1/JG2",fg="#536477",bg="#f5f7fa",font=(UI_FONT,10),padx=10).pack(side="right")
        ctl=ttk.Frame(root,padding=(10,3));self.vars={};self.entries={};self.scales={}
        for i,(k,label,lo,hi,step,d) in enumerate(self.specs):
            f=ttk.Frame(ctl,padding=(4,0));f.grid(row=i//4,column=i%4,columnspan=2 if k in ("coarse","fine") else 1,sticky="ew") if i<4 else f.grid(row=1,column=(i-4)*2,columnspan=2,sticky="ew")
            ctl.columnconfigure(i%4,weight=1);f.columnconfigure(0,weight=1);MathLabel(f,text=label,size=9,color=INK).grid(row=0,column=0,columnspan=2,sticky="w")
            v=tk.DoubleVar(value=getattr(self.p,k));self.vars[k]=v;sc=ttk.Scale(f,from_=lo,to=hi,variable=v,command=lambda val,key=k:self.slider(key,val));sc.grid(row=1,column=0,sticky="ew",pady=1);self.scales[k]=sc
            e=ttk.Entry(f,width=10 if k in ("coarse","fine") else 6,justify="right",font=(UI_FONT,10));e.insert(0,fmt(getattr(self.p,k),d));self.last_text[k]=e.get();e.grid(row=1,column=1,padx=(4,0));self.entries[k]=e;e.bind("<Return>",lambda ev,key=k:self.commit(key));e.bind("<FocusOut>",lambda ev,key=k:self.commit(key))
        options=ttk.Frame(root,padding=(10,2));self.eigen=ttk.Button(options,text="Numerischen Eigenwert übernehmen",command=self.take_eigen);self.eigen.pack(side="left",padx=4);self.bohr=ttk.Button(options,text="Bohr-Wert einsetzen",command=self.take_bohr);self.bohr.pack(side="left",padx=4)
        self.raw=tk.BooleanVar(value=False);self.rawcheck=ttk.Checkbutton(options,text="Rohintegration (log.)",variable=self.raw,command=lambda:self.change("raw",self.raw.get()));self.rawcheck.pack(side="left",padx=4)
        self.resetbut=ttk.Button(options,text="Startwerte",command=self.reset);self.resetbut.pack(side="left",padx=4);self.status=ttk.Label(options,text="",foreground=RED);self.status.pack(side="right")
        read=ttk.Frame(root,padding=(12,3));self.readvar=tk.StringVar();MathLabel(read,textvariable=self.readvar,size=9,color=INK).pack(side="left")
        ctl.pack(side="bottom",fill="x");options.pack(side="bottom",fill="x");read.pack(side="bottom",fill="x")
        self.figure=Figure(figsize=(12,5),dpi=100,facecolor=WHITE);gs=self.figure.add_gridspec(2,2,width_ratios=(1.15,1),left=.07,right=.95,bottom=.15,top=.89,hspace=.6,wspace=.31);self.ax=self.figure.add_subplot(gs[:,0]);self.pax=self.figure.add_subplot(gs[0,1]);self.sax=self.figure.add_subplot(gs[1,1]);self.canvas=FigureCanvasTkAgg(self.figure,master=root);self.canvas.get_tk_widget().pack(fill="both",expand=True,padx=8,pady=(4,2));self.syncvals();self.compute();self.draw()
    def bounds(self,k):
        _,_,lo,hi,step,d=next(x for x in self.specs if x[0]==k)
        if k=="n":lo=self.p.ell+1
        if k in ("coarse","fine"):lo*=self.p.Z**2;hi*=self.p.Z**2;step*=self.p.Z**2
        return lo,hi,step,d
    def syncvals(self):
        self.sync=True;self.raw.set(self.p.raw)
        for k,*_ in self.specs:
            lo,hi,_,_=self.bounds(k);self.scales[k].configure(from_=lo,to=hi);self.vars[k].set(getattr(self.p,k));self.fill(k)
        self.sync=False
    def fill(self,k):
        d=next(x[-1] for x in self.specs if x[0]==k);e=self.entries[k];e.delete(0,tk.END)
        # Input fields must stay parseable, including very small fine corrections.
        v=getattr(self.p,k);txt=(f"{v:.{d}f}".rstrip("0").rstrip(".") if d else f"{v:.0f}").replace(".",",").replace("-","−");e.insert(0,txt);self.last_text[k]=txt
    def compute(self):
        p=self.p;key=(p.Z,p.ell,p.n,p.energy)
        if key!=self.cache:self.q=state(p);self.cache=key
    def axes(self,a,title,xlabel,ylabel):
        a.set_title(title,loc="left",fontweight="bold",fontsize=10,color=INK,pad=4);a.set_xlabel(xlabel,fontsize=9,color=INK);a.set_ylabel(ylabel,fontsize=9,color=INK);a.tick_params(labelsize=8);a.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,2)));a.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,3)));a.grid(color=GRID,linewidth=.7);a.spines[["top","right"]].set_visible(False)
    def draw(self):
        self.compute();p=self.p;q=self.q;r=q["r"];i=q["i"];a=self.ax;a.clear();self.pax.clear();self.sax.clear();rho=r"Radialkoordinate $\rho$ = $Zr/a_0$"
        self.axes(a,"Radiale Lösung (Matching)",rho,r"$u$ (normiert in $\rho$)" if q["near"] else r"$u$ (willkürl. Maßstab)")
        if q["near"]:a.plot(r,q["u"],color=GREEN,lw=2,label="Normierte Eigenfunktion")
        else:
            a.plot(r[:i+1],q["u"][:i+1],color=BLUE,lw=2,label="Vom Ursprung")
            a.plot(r[i:],q["u"][i:],color=RED,lw=2,ls="--",label="Vom Außenrand")
        a.axhline(0,color=GREY,lw=.8);a.axvline(r[i],color=PURPLE,lw=1,ls=":",label="Matching-Punkt");a.set_xlim(0,p.view);a.legend(fontsize=8,loc="upper right")
        b=self.pax;self.axes(b,"Effektives Potential und Energie",rho,r"$E/(R_yZ^2)$");r1=r[1:-1];b.plot(r1,potential(r1,p.ell),color=INK,lw=1.5,label=r"$V_\mathrm{eff}$");b.axhline(p.eps,color=RED,lw=1.5,label="Suchwert");b.axhline(q["numeric"],color=GREEN,lw=1.2,ls="--",label="Eigenwert (numerisch)");b.set(xlim=(0,p.view),ylim=(-1.15,max(.25,min(2,float(np.max(potential(r1[r1>=.5],p.ell)))))));b.legend(fontsize=8,loc="upper right")
        c=self.sax
        if q["near"] and not p.raw:
            self.axes(c,"Radiale Aufenthaltswahrscheinlichkeit",rho,r"$|u|^2$ (pro $\rho$)");c.plot(r,q["density"],color=GREEN,lw=2);c.set_xlim(0,p.view);c.set_ylim(bottom=0)
        else:
            self.axes(c,"Empfindliche Auswärtsintegration",rho,r"$\log_{10}|u/u_\mathrm{ref}|$");m=(r>0)&(r<=p.view);v=q["rawlog"];c.plot(r[m],v[m],color=BLUE,lw=1.5);c.set_xlim(0,p.view);c.set_ylim(min(-5,float(np.min(v[m]))-1),max(2,float(np.max(v[m]))+1));c.axvline(r[i],color=PURPLE,ls=":",lw=1)
        E=q["numeric"]*RY*p.Z**2;Etheory=q["theory"]*RY*p.Z**2;note=r"Eigenfunktion $n$ = "+str(q["matched_n"])+": Integral von |u|² dρ = 1; radiale Knoten = "+str(q["nodes"]) if q["near"] else "Rateversuch: keine normierbare Lösung nachgewiesen; keine Wahrscheinlichkeitsdichte."
        self.readvar.set(r"$E$ = "+fmt(p.energy,6)+r" eV    $E_n$ (numerisch) = "+fmt(E,6)+r" eV    $E_n=-R_yZ^2/n^2$ = "+fmt(Etheory,6)+r" eV    $\Delta E$ = "+fmt(p.energy-E,6)+r" eV"+"\n"+note+"  Matching-Rest (normiert) = "+fmt(q["residual"],4)+r"; $r$ bis "+fmt(p.view*A0/p.Z)+r" nm."+"\nReduzierte Radialfunktion "+r"$u=rR$"+": regulär am Ursprung, am fernen Gitterrand null. Finite Differenzen; feste Kernmasse, keine Feinstruktur.")
        self.canvas.draw_idle()
    def change(self,k,v,defer=False):
        if getattr(self.p,k)==v:return
        vals=dict(self.p.__dict__);vals[k]=v
        if k=="Z":
            fac=(v/self.p.Z)**2;vals["coarse"]*=fac;vals["fine"]*=fac
        if k=="ell":vals["n"]=max(v+1,self.p.n)
        self.p=Params(**vals);self.syncvals()
        if self.pending is not None:self.root.after_cancel(self.pending);self.pending=None
        if defer:self.pending=self.root.after(120,self.redraw);return
        self.draw()
    def redraw(self):self.pending=None;self.draw()
    def slider(self,k,val):
        if self.sync:return
        lo,hi,step,d=self.bounds(k);v=min(hi,max(lo,round(lo+round((float(val)-lo)/step)*step,8)));self.change(k,int(v) if k in ("Z","ell","n") else v,True);self.status.configure(text="")
    def commit(self,k):
        if self.entries[k].get()==self.last_text.get(k):return
        try:
            v=float(self.entries[k].get().replace(",",".").replace("−","-"));lo,hi,step,d=self.bounds(k)
            if not math.isfinite(v) or not lo<=v<=hi:raise ValueError(k)
            self.change(k,round(v) if k in ("Z","ell","n") else v);self.status.configure(text="")
        except ValueError:self.status.configure(text="Ungültiger Wert – vorheriger Wert bleibt.")
        self.fill(k)
    def set_energy(self,E):
        if self.pending is not None:self.root.after_cancel(self.pending);self.pending=None
        self.p=replace(self.p,coarse=E,fine=0.);self.syncvals();self.draw()
    def take_eigen(self):self.set_energy(eigenvalue(self.p.ell,self.p.n)*RY*self.p.Z**2)
    def take_bohr(self):self.set_energy(-RY*self.p.Z**2/self.p.n**2)
    def reset(self):
        if self.pending is not None:self.root.after_cancel(self.pending);self.pending=None
        self.p=Params();self.syncvals();self.status.configure(text="");self.draw()
class Tests(unittest.TestCase):
    def test_ground(self):self.assertLess(abs(eigenvalue(0,1)+1),.0002)
    def test_levels(self):
        for l in range(4):
            for n in range(l+1,6):self.assertLess(abs(eigenvalue(l,n)+1/n**2),.0002)
    def test_norm(self):
        for l,n in ((0,1),(0,3),(1,3),(3,4)):
            p=Params(ell=l,n=n,coarse=eigenvalue(l,n)*RY);q=state(p);self.assertTrue(q["near"]);self.assertAlmostEqual(integral(q["density"],q["r"]),1);self.assertEqual(q["nodes"],n-l-1);self.assertLess(abs(q["residual"]),1e-7)
    def test_other_eigen(self):
        p=Params(n=1,coarse=eigenvalue(0,2)*RY);q=state(p);self.assertEqual(q["matched_n"],2);self.assertEqual(q["nodes"],1)
    def test_trial(self):self.assertIsNone(state(Params())["density"])
    def test_z(self):
        p=Params(Z=3,coarse=-RY*9);self.assertAlmostEqual(p.eps,-1)
if __name__=="__main__":
    if "--test" in sys.argv:
        r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests));sys.exit(not r.wasSuccessful())
    root=tk.Tk();App(root);root.mainloop()
