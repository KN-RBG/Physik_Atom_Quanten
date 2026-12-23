#!/usr/bin/env python3
"""15 – Wasserstofforbitale: normierte Ein-Elektron-Zustände."""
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
HBAR=6.62607015e-34/(2*np.pi);P_UNIT=HBAR/1e-9
from math import factorial,comb
def laguerre(q,a,x):
    return sum((-1)**j*comb(q+a,q-j)*x**j/factorial(j) for j in range(q+1))
def radial(n,l,r):
    r=np.asarray(r);rho=2*r/n
    return (2/n)**1.5*np.sqrt(factorial(n-l-1)/(2*n*factorial(n+l)))*np.exp(-rho/2)*rho**l*laguerre(n-l-1,2*l+1,rho)
def legendre(l,m,x):
    x=np.clip(x,-1,1);p=np.ones_like(x)
    for k in range(1,m+1):p*=-(2*k-1)*np.sqrt(np.maximum(0,1-x*x))
    if l==m:return p
    q=(2*m+1)*x*p
    for j in range(m+2,l+1):p,q=q,((2*j-1)*x*q-(j+m-1)*p)/(j-m)
    return q
def angular(l,m,c,phi,real=False):
    a=abs(m);y=np.sqrt((2*l+1)/(4*np.pi)*factorial(l-a)/factorial(l+a))*legendre(l,a,c)*np.exp(1j*a*phi)
    if real:return y.real if m==0 else np.sqrt(2)*(-1)**a*(y.real if m>0 else y.imag)
    return y if m>=0 else (-1)**a*y.conj()
def psi(n,l,m,x,y,z,real=False):
    r=np.sqrt(x*x+y*y+z*z);c=np.divide(z,r,out=np.ones_like(r),where=r>0)
    return radial(n,l,r)*angular(l,m,c,np.arctan2(y,x),real)
def sample(n,l,m,real,count,seed=12):
    rng=np.random.default_rng(seed);r=np.linspace(0,15*n*n,12001);p=r*r*radial(n,l,r)**2;cdf=np.r_[0,np.cumsum((p[1:]+p[:-1])*.5*np.diff(r))];cdf/=cdf[-1]
    rr=np.interp(rng.random(count),cdf,r);cs=[];ps=[];lim=(2*l+1)/(2*np.pi)
    while sum(map(len,cs))<count:
        c=rng.uniform(-1,1,count);phi=rng.uniform(0,2*np.pi,count);ok=rng.random(count)*lim<abs(angular(l,m,c,phi,real))**2;cs.append(c[ok]);ps.append(phi[ok])
    c=np.concatenate(cs)[:count];phi=np.concatenate(ps)[:count];s=np.sqrt(1-c*c)
    return rr*s*np.cos(phi),rr*s*np.sin(phi),rr*c,rr
def fmt(x,d=2):return f"{x:.{d}f}".rstrip("0").rstrip(".").replace(".",",").replace("-","−")
PL=(("x","z","y"),("x","y","z"),("y","z","x"))
PLANES=("xz-Ebene","xy-Ebene","yz-Ebene")
VIEWS=("Wahrscheinlichkeitsdichte","Re(ψ) – Vorzeichen / Phase","Trefferprojektion")
TYPES=("Reelle Orbitale","Komplexe Orbitale")
NAMES={1:{-1:r"$p_y$",0:r"$p_z$",1:r"$p_x$"},2:{-2:r"$d_{xy}$",-1:r"$d_{yz}$",0:r"$d_{z^2}$",1:r"$d_{xz}$",2:r"$d_{x^2-y^2}$"}}
@dataclass(frozen=True)
class Parameters:
    n:int=1;l:int=0;m:int=0;offset:float=0;zoom:float=1.;count:int=2000
DEFAULT=Parameters()
class App:
 def __init__(self,r):
    self.root=r;setup_math_typography(r);r.title("15 – Wasserstofforbitale");r.geometry("1366x768");r.minsize(1000,645);r.configure(bg=BG);s=ttk.Style(r);s.theme_use("clam");s.configure(".",font=(UI_FONT,10),background=BG,foreground=INK);s.configure("TButton",padding=4)
    self.p=DEFAULT;self.kind=TYPES[0];self.plane=PLANES[0];self.view=VIEWS[0];self.guard=True;self.seed=12;self.fields={};self.vars={};self.scales={};self.boxes={};self.bvars={};self.cached=None
    head=ttk.Frame(r,padding=(10,6));head.pack(fill="x");ttk.Label(head,text="15 – Wasserstofforbitale",font=(UI_FONT,16,"bold"),foreground=NAVY).pack(anchor="w");ttk.Label(head,text="Normierte Zustände des Wasserstoffatoms · Wahrscheinlichkeitsdichte statt Elektronenbahn").pack(anchor="w")
    body=ttk.Frame(r,padding=(8,0,8,7));body.pack(fill="both",expand=True);left=ttk.Frame(body,width=285,padding=5);left.pack(side="left",fill="y");left.pack_propagate(False)
    for key,label,vals in (("n",r"Hauptquantenzahl $n$",tuple(range(1,5))),("l",r"Drehimpulsquantenzahl $l$",(0,)),("m",r"$m_l$ / Index der reellen Basis",(0,)),("kind","Orbitalbasis",TYPES),("plane","Schnittebene / Projektion",PLANES),("view","Darstellung",VIEWS)):
        MathLabel(left,text=label,size=9).pack(anchor="w");v=tk.StringVar();b=ttk.Combobox(left,textvariable=v,values=vals,state="readonly");b.pack(fill="x",pady=(0,3));b.bind("<<ComboboxSelected>>",lambda e,k=key:self.choose(k));self.boxes[key]=b;self.bvars[key]=v
    for k,lab,lo,hi in (("offset",r"Schnittversatz in $a_0$",-30,30),("zoom","Bildmaßstab",.5,2),("count","Trefferanzahl",100,5000)):
        row=ttk.Frame(left);row.pack(fill="x",pady=3);MathLabel(row,text=lab,size=9).grid(row=0,column=0,sticky="w");v=tk.StringVar();e=ttk.Entry(row,textvariable=v,width=8);e.grid(row=0,column=1,sticky="e");row.columnconfigure(0,weight=1);sl=ttk.Scale(row,from_=lo,to=hi,command=lambda val,key=k:self.slide(key,val));sl.grid(row=1,column=0,columnspan=2,sticky="ew");self.fields[k]=e;self.vars[k]=v;self.scales[k]=sl;e.bind("<Return>",lambda ev,key=k:self.commit(key));e.bind("<FocusOut>",lambda ev,key=k:self.commit(key))
    self.newbtn=ttk.Button(left,text="Neue Treffer",command=self.new_sample);self.newbtn.pack(fill="x",pady=3)
    self.resetbtn=ttk.Button(left,text="Standardwerte",command=self.reset);self.resetbtn.pack(fill="x",pady=3)
    self.status=tk.StringVar();ttk.Label(left,textvariable=self.status,foreground=RED,wraplength=260).pack(anchor="w")
    ttk.Label(left,text="Reelle Basis: ±m-Kombinationen.\nTreffer: keine Bahn.",wraplength=265,justify="left").pack(anchor="w",pady=4)
    right=ttk.Frame(body,padding=(7,0,0,0));right.pack(side="left",fill="both",expand=True);self.info=tk.StringVar();MathLabel(right,textvariable=self.info,size=10,color=NAVY).pack(anchor="w",fill="x",pady=3)
    self.fig=Figure(figsize=(9,6),dpi=100,facecolor=WHITE);gs=self.fig.add_gridspec(2,2,left=.12,right=.94,top=.92,bottom=.12,wspace=.31,hspace=.48,width_ratios=[1.35,1]);self.ax=self.fig.add_subplot(gs[:,0]);self.rad=self.fig.add_subplot(gs[0,1]);self.note=self.fig.add_subplot(gs[1,1]);self.canvas=FigureCanvasTkAgg(self.fig,master=right);self.canvas.get_tk_widget().pack(fill="both",expand=True)
    self.guard=False;self.sync();self.draw()
 def sync(self):
    self.guard=True;self.boxes["l"].configure(values=tuple(range(self.p.n)));self.boxes["m"].configure(values=tuple(range(-self.p.l,self.p.l+1)))
    for k,v in self.bvars.items():v.set(getattr(self.p,k) if k in ("n","l","m") else getattr(self,k))
    for k,v in self.vars.items():v.set(fmt(getattr(self.p,k)));self.fields[k].xview_moveto(0);self.scales[k].set(getattr(self.p,k))
    hit=self.view==VIEWS[2]
    for k in ("offset","count"):
        state="normal" if (k=="count")==hit else "disabled";self.fields[k].configure(state=state);self.scales[k].configure(state=state)
    self.newbtn.configure(state="normal" if hit else "disabled");self.guard=False
 def choose(self,k):
    if self.guard:return
    v=self.bvars[k].get()
    if k=="n":
        n=int(v);self.p=replace(self.p,n=n,l=min(self.p.l,n-1),m=int(np.clip(self.p.m,-min(self.p.l,n-1),min(self.p.l,n-1))))
    elif k=="l":
        l=int(v);self.p=replace(self.p,l=l,m=int(np.clip(self.p.m,-l,l)))
    elif k=="m":self.p=replace(self.p,m=int(v))
    else:setattr(self,k,v)
    self.sync();self.draw()
 def set_value(self,k,v):
    lo,hi={"offset":(-30,30),"zoom":(.5,2),"count":(100,5000)}[k]
    if not math.isfinite(v) or not lo<=v<=hi:raise ValueError("Wert außerhalb des vorgesehenen Bereichs.")
    self.p=replace(self.p,**{k:int(round(v)) if k=="count" else v});self.status.set("");self.sync();self.draw()
 def commit(self,k):
    if self.guard:return
    try:
        v=float(self.vars[k].get().replace(",",".").replace("−","-"))
        if abs(v-getattr(self.p,k))>1e-8:self.set_value(k,v)
    except ValueError as e:self.status.set(str(e));self.sync()
 def slide(self,k,v):
    if self.guard:return
    v=round(float(v),2)
    if abs(v-getattr(self.p,k))>1e-8:self.set_value(k,v)
 def new_sample(self):self.seed+=1;self.cached=None;self.draw()
 def reset(self):
    self.p=DEFAULT;self.kind=TYPES[0];self.plane=PLANES[0];self.view=VIEWS[0];self.seed=12;self.cached=None;self.status.set("");self.sync();self.draw()
 def draw(self):
    p=self.p;n,l,m=p.n,p.l,p.m;real=self.kind==TYPES[0];plane=PL[PLANES.index(self.plane)];lim=3.8*n*n/p.zoom
    name=str(n)+"spdf"[l]
    orient=NAMES.get(l,{}).get(m,"") if real else ""
    self.info.set(rf"Zustand {name}   $n={n}$   $l={l}$   "+(f"reelle Basis {m}" if real else rf"$m_l={m}$")+rf"   $E_n={fmt(-13.605693/n**2,3)}\,\mathrm{{eV}}$   $\langle r\rangle={fmt((3*n*n-l*(l+1))/2)}\,a_0$" + "\n" + (orient+" · " if orient else "")+rf"Radiale Knoten: {n-l-1}   ·   $\int |\psi|^2\,\mathrm{{d}}V=1$")
    for ax in (self.ax,self.rad,self.note):ax.clear()
    self.ax.set_title(self.view,fontsize=11,color=NAVY);self.ax.set_xlabel(rf"$ {plane[0]} $ in $a_0$");self.ax.set_ylabel(rf"$ {plane[1]} $ in $a_0$");self.ax.set_xlim(-lim,lim);self.ax.set_ylim(-lim,lim);self.ax.set_aspect("equal")
    r=np.linspace(0,5*n*n,1200);d=r*r*radial(n,l,r)**2;self.rad.plot(r,d,color=BLUE,lw=2,label="Radialverteilung");self.rad.fill_between(r,0,d,color=BLUE,alpha=.12)
    if self.view==VIEWS[2]:
        key=(n,l,m,real,p.count,self.seed)
        if self.cached is None or self.cached[0]!=key:self.cached=(key,sample(*key))
        x,y,z,rr=self.cached[1];co={"x":x,"y":y,"z":z};self.ax.scatter(co[plane[0]],co[plane[1]],s=3,c=BLUE,alpha=.35,edgecolors="none");self.rad.hist(rr,bins=36,density=True,color=GREEN,alpha=.35,label="Treffer")
        detail="Projektion aller Treffer auf die Ebene; kein Schnitt. Jeder Punkt ist eine unabhängige Stichprobe der dreidimensionalen Dichte. Nicht alle Treffer liegen im sichtbaren Ausschnitt."
    else:
        t=np.linspace(-lim,lim,301);u,v=np.meshgrid(t,t);co={plane[0]:u,plane[1]:v,plane[2]:np.full_like(u,p.offset)};f=psi(n,l,m,co["x"],co["y"],co["z"],real)
        if self.view==VIEWS[0]:
            data=abs(f)**2; self.ax.imshow(data,extent=(-lim,lim,-lim,lim),origin="lower",cmap="viridis",vmin=0,vmax=max(np.max(data),1e-12*np.max(radial(n,l,r)**2)));detail="Farben: dunkler = geringere Dichte, heller = höhere Dichte. Räumlicher Schnitt. Farbmaßstab relativ zum jeweiligen Schnitt."
        else:
            data=f.real;mx=max(np.max(abs(data)),1e-6*np.max(abs(radial(n,l,r))));self.ax.imshow(data,extent=(-lim,lim,-lim,lim),origin="lower",cmap="RdBu_r",vmin=-mx,vmax=mx);detail="Rot: positiver Realteil; Blau: negativer Realteil; Weiß: null. Vorzeichen/Phase ist keine elektrische Ladung. Komplexe Zustände: nur Realteil."
        self.ax.text(.02,.02,rf"$ {plane[2]}={fmt(p.offset)}\,a_0$",transform=self.ax.transAxes,fontsize=9,color=WHITE if self.view==VIEWS[0] else INK,bbox=dict(facecolor=MUTED if self.view==VIEWS[0] else WHITE,alpha=.8,edgecolor="none"))
    self.rad.axvline((3*n*n-l*(l+1))/2,color=PURPLE,ls="--",label=r"$\langle r\rangle$");self.rad.set_xlim(0,5*n*n);self.rad.set_xlabel(r"Radius $r$ in $a_0$");self.rad.set_ylabel(r"$r^2|R(r)|^2$ in $a_0^{-1}$");self.rad.set_title("Radiale Wahrscheinlichkeitsdichte",fontsize=10,color=NAVY);self.rad.grid(color=GRID,linewidth=.7);self.rad.legend(fontsize=8,loc="upper right")
    self.note.axis("off");import textwrap;self.note.text(0,.98,"Deutung",fontsize=11,color=NAVY,va="top");self.note.text(0,.82,"\n".join(textwrap.wrap(detail,32)),fontsize=10,color=INK,va="top");self.note.text(0,.2,r"$a_0\approx 0{,}0529\,\mathrm{nm}$",fontsize=10,color=NAVY,va="top")
    for ax in (self.ax,self.rad):
        for axis in (ax.xaxis,ax.yaxis):axis.set_major_locator(MaxNLocator(5));axis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x)))
    self.canvas.draw_idle()
def main():r=tk.Tk();App(r);r.mainloop()
if __name__=="__main__":main()
