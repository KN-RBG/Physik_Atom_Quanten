#!/usr/bin/env python3
"""09 – Orts-Impuls-Unbestimmtheit: Gaußpaket und scharfer Spalt."""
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
MODES=("Gaußpaket","Einzelspalt (ideal rechteckig)")
@dataclass(frozen=True)
class Parameters:
    width:float=.7 # sigma nm in Gaussian, b nm in slit
    k0:float=0. # p0/(hbar/nm)
    chirp:float=0.
DEFAULT=Parameters()
def gaussian_psi(x,p):return (2*np.pi*p.width**2)**(-.25)*np.exp(-np.asarray(x)**2/(4*p.width**2)+1j*p.k0*np.asarray(x)+1j*p.chirp*np.asarray(x)**2/(4*p.width**2))
def gaussian_stats(p):return p.width,math.sqrt(1+p.chirp**2)/(2*p.width)
def gaussian_density(k,p):
    sig=gaussian_stats(p)[1];return np.exp(-.5*((np.asarray(k)-p.k0)/sig)**2)/(np.sqrt(2*np.pi)*sig)
def slit_psi(x,p):return np.where(np.abs(x)<=p.width/2,np.exp(1j*p.k0*np.asarray(x))/np.sqrt(p.width),0.)
def slit_density(k,p):return p.width/(2*np.pi)*np.sinc((np.asarray(k)-p.k0)*p.width/(2*np.pi))**2
def slit_stats(p):return p.width/np.sqrt(12),2*np.pi/p.width
def fourier_fft(mode,p):
    # large power-of-two grid; centred unitary Fourier convention.
    x=np.arange(-16384,16384)*.002
    psi=gaussian_psi(x,p) if mode==MODES[0] else slit_psi(x,p)
    k=np.fft.fftshift(np.fft.fftfreq(len(x),.002))*2*np.pi
    phi=np.fft.fftshift(np.fft.fft(np.fft.ifftshift(psi)))*.002/np.sqrt(2*np.pi)
    return k,abs(phi)**2
def fmt(x,d=3):return f"{x:.{d}f}".rstrip("0").rstrip(".").replace(".",",").replace("-","−") if d else str(round(x)).replace("-","−")
class App:
    def __init__(self,r):
        self.root=r;setup_math_typography(r);r.title("09 – Orts-Impuls-Unbestimmtheit");r.geometry("1366x768");r.minsize(1000,645);r.configure(bg=BG);s=ttk.Style(r);s.theme_use("clam");s.configure(".",font=(UI_FONT,10),background=BG,foreground=INK);s.configure("TButton",padding=4)
        self.p=DEFAULT;self.mode=MODES[0];self.phase=0.;self.running=False;self.last=time.monotonic();self.guard=True;self.fields={};self.vars={};self.scales={}
        head=ttk.Frame(r,padding=(10,6));head.pack(fill="x");ttk.Label(head,text="09 – Orts-Impuls-Unbestimmtheit",font=(UI_FONT,16,"bold"),foreground=NAVY).pack(anchor="w");ttk.Label(head,text="Fourierzusammenhang von Orts- und Impulsverteilung · keine reine Messstörung").pack(anchor="w")
        body=ttk.Frame(r,padding=(8,0,8,7));body.pack(fill="both",expand=True);left=ttk.Frame(body,width=285,padding=5);left.pack(side="left",fill="y");left.pack_propagate(False)
        self.modevar=tk.StringVar(value=self.mode);self.modebox=ttk.Combobox(left,textvariable=self.modevar,values=MODES,state="readonly");self.modebox.pack(fill="x",pady=3);self.modebox.bind("<<ComboboxSelected>>",self.change_mode)
        for k,lab,lo,hi in (("width",r"Ortsbreite $\Delta x$ in nm",.15,3),("k0",r"$p_0/(\hbar/\mathrm{nm})$",-12,12),("chirp",r"Quadratische Phase $\chi$",-3,3)):
            row=ttk.Frame(left);row.pack(fill="x",pady=5);l=MathLabel(row,text=lab,size=9);l.grid(row=0,column=0,sticky="w");setattr(self,k+"_label",l);v=tk.StringVar();e=ttk.Entry(row,textvariable=v,width=8);e.grid(row=0,column=1,sticky="e");row.columnconfigure(0,weight=1);sl=ttk.Scale(row,from_=lo,to=hi,command=lambda val,key=k:self.slide(key,val));sl.grid(row=1,column=0,columnspan=2,sticky="ew");self.fields[k]=e;self.vars[k]=v;self.scales[k]=sl;e.bind("<Return>",lambda ev,key=k:self.commit(key));e.bind("<FocusOut>",lambda ev,key=k:self.commit(key))
        self.waves=tk.BooleanVar(value=True);self.fft=tk.BooleanVar(value=False);self.widthmark=tk.BooleanVar(value=True)
        self.wavebtn=ttk.Checkbutton(left,text="Re/Im der Wellenfunktion zeigen",variable=self.waves,command=self.draw);self.wavebtn.pack(anchor="w")
        self.fftbtn=ttk.Checkbutton(left,text="Numerische FFT zeigen",variable=self.fft,command=self.draw);self.fftbtn.pack(anchor="w")
        self.markbtn=ttk.Checkbutton(left,text="Breitenmarkierungen zeigen",variable=self.widthmark,command=self.draw);self.markbtn.pack(anchor="w")
        self.playbtn=ttk.Button(left,text="Breite variieren – Start",command=self.toggle);self.playbtn.pack(fill="x",pady=4)
        self.resetbtn=ttk.Button(left,text="Standardwerte",command=self.reset);self.resetbtn.pack(fill="x",pady=4)
        self.status=tk.StringVar();ttk.Label(left,textvariable=self.status,foreground=RED,wraplength=265).pack(fill="x")
        ttk.Label(left,text="Die Animation variiert die Breite der Zustandspräparation, nicht die physikalische Zeit.",wraplength=265,justify="left").pack(anchor="w",pady=6)
        self.explain=tk.StringVar();ttk.Label(left,textvariable=self.explain,wraplength=265,justify="left",foreground=NAVY).pack(anchor="w")
        right=ttk.Frame(body,padding=(7,0,0,0));right.pack(side="left",fill="both",expand=True);self.info=tk.StringVar();MathLabel(right,textvariable=self.info,size=10,color=NAVY).pack(anchor="w",fill="x",pady=3)
        self.fig=Figure(figsize=(9,6),dpi=100,facecolor=WHITE);gs=self.fig.add_gridspec(2,2,left=.17,right=.95,top=.93,bottom=.16,wspace=.44,hspace=.48,height_ratios=[1,1.15]);self.wave=self.fig.add_subplot(gs[0,:]);self.loc=self.fig.add_subplot(gs[1,0]);self.mom=self.fig.add_subplot(gs[1,1]);self.canvas=FigureCanvasTkAgg(self.fig,master=right);self.canvas.get_tk_widget().pack(fill="both",expand=True)
        self.guard=False;self.sync();self.draw();r.after(90,self.tick)
    def sync(self):
        self.guard=True
        for k in self.vars:self.vars[k].set(fmt(getattr(self.p,k)));self.fields[k].xview_moveto(0);self.scales[k].set(getattr(self.p,k))
        self.modevar.set(self.mode);slit=self.mode==MODES[1];self.width_label._math_text=r"Spaltbreite $b$ in nm" if slit else r"Ortsbreite $\Delta x$ in nm";self.width_label._redraw_math()
        for w in (self.fields["chirp"],self.scales["chirp"]):w.configure(state="disabled" if slit else "normal")
        self.playbtn.configure(text="Breite variieren – Pause" if self.running else "Breite variieren – Start");self.guard=False
    def change_mode(self,e=None):self.mode=self.modevar.get();self.running=False;self.p=replace(self.p,chirp=0);self.sync();self.draw()
    def reset(self):
        self.mode=MODES[0];self.p=DEFAULT;self.phase=0;self.running=False;self.waves.set(True);self.fft.set(False);self.widthmark.set(True);self.status.set("");self.sync();self.draw()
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
        lo,hi={"width":(.15,3),"k0":(-12,12),"chirp":(-3,3)}[k]
        if not math.isfinite(v) or not lo<=v<=hi:raise ValueError("Wert außerhalb des vorgesehenen Bereichs.")
        self.running=False;self.p=replace(self.p,**{k:v});self.status.set("");self.sync();self.draw()
    def toggle(self):
        if not self.running:
            if abs(self.p.width-(.15+2.85*(.5-.5*np.cos(2*np.pi*self.phase))))>1e-8:self.phase=math.acos(np.clip(1-2*(self.p.width-.15)/2.85,-1,1))/(2*np.pi)
            self.last=time.monotonic()
        self.running=not self.running;self.sync()
    def tick(self):
        t=time.monotonic()
        if self.running:
            self.phase=(self.phase+min(.4,t-self.last)/7)%1;self.p=replace(self.p,width=.15+2.85*(.5-.5*np.cos(2*np.pi*self.phase)));self.sync();self.draw(True)
        self.last=t;self.root.after(85,self.tick)
    def draw(self,immediate=False):
        p=self.p;gauss=self.mode==MODES[0];dx,dk=gaussian_stats(p) if gauss else slit_stats(p);psi=gaussian_psi if gauss else slit_psi;dens=gaussian_density if gauss else slit_density
        if gauss:
            self.info.set(rf"$\Delta x={fmt(dx)}\,\mathrm{{nm}}$   $\Delta p={fmt(dk)}\,\hbar/\mathrm{{nm}}$   $\Delta x\Delta p={fmt(dx*dk)}\,\hbar$   $\geq\hbar/2$"+"\n"+rf"$p_0={fmt(p.k0)}\,\hbar/\mathrm{{nm}}$   $\chi={fmt(p.chirp)}$ · normierte Verteilungen")
            self.explain.set("Gaußpaket ohne quadratische Phase: minimale Unbestimmtheit. Eine quadratische Phase kann die Impulsbreite erhöhen, ohne die Ortsdichte zu ändern.")
        else:
            self.info.set(rf"$b={fmt(p.width)}\,\mathrm{{nm}}$   $\Delta x={fmt(dx)}\,\mathrm{{nm}}$   $p_\mathrm{{erste\,Nullstelle}}-p_0=\pm {fmt(dk)}\,\hbar/\mathrm{{nm}}$"+"\n"+r"Bei abrupten Kanten divergiert $\Delta p$. Nullstellenabstand $\ne\Delta p$.")
            self.explain.set("Ein ideal rechteckiger Einzelspalt der Breite b lässt innerhalb der Öffnung überall gleich viel durch; an den Kanten fällt die Wellenfunktion abrupt auf null. Die Impulsdichte hat lange Ausläufer. Die erste Nullstelle misst die Breite des Hauptmaximums, nicht die Standardabweichung Δp.")
        xrange=max(3,5*p.width) if gauss else max(.4,2*p.width)
        x=np.linspace(-xrange,xrange,2001);q=psi(x,p)
        krange=max(8,5*dk) if gauss else 3*dk;k=np.linspace(p.k0-krange,p.k0+krange,2001);y=dens(k,p)
        for a in (self.wave,self.loc,self.mom):a.clear();a.grid(color=GRID,linewidth=.7)
        if self.waves.get():
            self.wave.plot(x,q.real,color=BLUE,label=r"$\mathrm{Re}(\psi)$");self.wave.plot(x,q.imag,color=RED,label=r"$\mathrm{Im}(\psi)$");self.wave.plot(x,abs(q),color=MUTED,ls="--",label=r"$|\psi|$");self.wave.legend(loc="upper right",fontsize=8)
        else:self.wave.text(.5,.5,"Wellenfunktion ausgeblendet",transform=self.wave.transAxes,ha="center")
        self.wave.set_xlim(x[0],x[-1]);self.wave.set_xlabel(r"Ort $x$ in nm");self.wave.set_ylabel(r"$\psi$ in nm$^{-1/2}$");self.wave.set_title("Ortswellenfunktion",fontsize=11,color=NAVY)
        self.loc.plot(x,abs(q)**2,color=BLUE,lw=2);self.loc.fill_between(x,0,abs(q)**2,color=BLUE,alpha=.12);self.loc.set_xlim(x[0],x[-1]);self.loc.set_ylim(0,1.12*max(abs(q)**2));self.loc.set_xlabel(r"Ort $x$ in nm");self.loc.set_ylabel(r"$|\psi(x)|^2$ in nm$^{-1}$");self.loc.set_title("Ortswahrscheinlichkeitsdichte",fontsize=10,color=NAVY)
        if not gauss:
            self.loc.axvspan(x[0],-p.width/2,color=GRID,alpha=.55,zorder=0)
            self.loc.axvspan(p.width/2,x[-1],color=GRID,alpha=.55,zorder=0)
            self.loc.annotate("",xy=(p.width/2,.84/p.width),xytext=(-p.width/2,.84/p.width),arrowprops=dict(arrowstyle="<->",color=INK,lw=1.6))
            self.loc.text(0,.84/p.width,r"$b$",ha="center",va="bottom",fontsize=10,color=INK)
            self.loc.text(.04,.08,"Blende",transform=self.loc.transAxes,fontsize=8,color=MUTED)
            self.loc.text(.96,.08,"Blende",transform=self.loc.transAxes,ha="right",fontsize=8,color=MUTED)
            self.loc.set_title("Rechteckige Spaltöffnung · Ortsdichte",fontsize=10,color=NAVY)
        self.mom.plot(k,y,color=GREEN,lw=2,label="Analytisch");self.mom.fill_between(k,0,y,color=GREEN,alpha=.12)
        if self.fft.get():
            kk,ff=fourier_fft(self.mode,p);mask=(kk>=k[0])&(kk<=k[-1]);self.mom.plot(kk[mask],ff[mask],color=RED,ls="--",label="Numerische FFT")
        self.mom.set_xlim(k[0],k[-1]);self.mom.set_ylim(0,1.12*max(y));self.mom.set_xlabel(r"Impuls $p$ in $\hbar/\mathrm{nm}$");self.mom.set_ylabel(r"Impulsdichte je $\hbar/\mathrm{nm}$");self.mom.set_title("Impulswahrscheinlichkeitsdichte",fontsize=10,color=NAVY);self.mom.legend(loc="upper right",fontsize=8)
        if self.widthmark.get():
            for xx in [-dx,dx]:self.loc.axvline(xx,color=PURPLE,ls="--")
            for kk in [p.k0-dk,p.k0+dk]:self.mom.axvline(kk,color=PURPLE,ls="--")
            self.loc.text(.03,.94,r"$\pm\Delta x$",transform=self.loc.transAxes,va="top",color=PURPLE,fontsize=9);self.mom.text(.03,.94,r"$p_0\pm\Delta p$" if gauss else "1. Nullstellen",transform=self.mom.transAxes,va="top",color=PURPLE,fontsize=9)
        for ax in (self.wave,self.loc,self.mom):
            ax.xaxis.set_major_locator(MaxNLocator(5));ax.yaxis.set_major_locator(MaxNLocator(5));ax.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,3)));ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,3)))
        self.canvas.draw() if immediate else self.canvas.draw_idle()
def main():r=tk.Tk();App(r);r.mainloop()
if __name__=="__main__":main()
