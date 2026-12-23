#!/usr/bin/env python3
"""05 – Elektronenbeugung und de Broglie, JG1/JG2.
Start: python elektronenbeugung.py
Python 3, Tkinter, NumPy, Matplotlib (Pillow).
--test: analytical model tests.
"""
from __future__ import annotations
from dataclasses import dataclass, replace
import math
import sys
import time
import unittest
import numpy as np
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter, MaxNLocator, FixedLocator
import re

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



INK="#253946"; NAVY="#193c58"; BLUE="#1759a7"; GREEN="#16805d"; RED="#b6383d"
PURPLE="#805ca4"; MUTED="#536477"; GRID="#dce4ec"; BG="#f2f6f9"; WHITE="#ffffff"; BORDER="#d4dfe8"
SUPERS=str.maketrans("-+0123456789","⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹")
PI=math.pi
def fmt(x,digits=3,scientific=True):
    x=float(x)
    if math.isnan(x): return "—"
    if math.isinf(x): return "∞" if x>0 else "−∞"
    if scientific and x and (abs(x)<10**(-digits) or abs(x)>=1e5):
        e=math.floor(math.log10(abs(x)))
        return fmt(x/10**e,digits,False)+" · 10"+str(e).translate(SUPERS)
    if abs(x)<.5*10**(-digits):x=0.
    return f"{x:.{digits}f}".rstrip("0").rstrip(".").replace(".",",").replace("-","−") if digits else str(round(x)).replace("-","−")

def parse_entry(text):
    text=text.strip().replace(",",".").replace("−","-").replace(" ","")
    if "·10" in text:
        mant,exponent=text.split("·10",1)
        normal=str.maketrans("⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹","-+0123456789")
        e=int(exponent.translate(normal))
        if abs(e)>300:raise ValueError('Exponent außerhalb des zulässigen Bereichs.')
        return float(mant)*10.**e
    return float(text)

def mathnum(x,digits=3):
    text=fmt(x,digits)
    if " · 10" in text:
        mant,e=text.split(" · 10",1)
        e=e.translate(str.maketrans("⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹","-+0123456789"))
        mant=mant.replace(",", "{,}").replace("−","-")
        return r"$"+mant+r"\cdot 10^{"+e+"}$"
    return text

def math_wrap(text, max_chars):
    """Wrap plain words while preserving each complete MathText span."""
    chunks=re.findall(r"\$[^$]*\$|[^$\s]+|\s+",text)
    lines=[];line="";width=0
    for part in chunks:
        estimate=(len(re.sub(r"\\(?:mathrm|varphi|pi|Delta|hat|zeta)|[{}_^\$]","",part))+1
                  if part.startswith("$") else len(part))
        if not part.isspace() and width+estimate>max_chars and line.strip():
            lines.append(line.rstrip());line="";width=0
        if not line and part.isspace():continue
        line+=part;width+=estimate
    if line:lines.append(line.rstrip())
    return "\n".join(lines)

def entryfmt(value):
    return fmt(value,4,True)

H=6.62607015e-34;E=1.602176634e-19;M=9.1093837139e-31;C=299792458.;D=np.array([213.,123.])*1e-12
LIMITS={'U':(1.,10.,.1),'L':(8.,20.,.1),'meas':(0.,200.,.1)}
@dataclass(frozen=True)
class Params:
    U:float=4.
    L:float=13.5
    rel:bool=True
    plane:bool=False
    ring:int=0
    diameter:bool=False
    meas:float=10.
    def __post_init__(self):
        for k,(lo,hi,_) in LIMITS.items():
            n=getattr(self,k)
            if not math.isfinite(n) or not lo<=n<=hi:raise ValueError(f"{k}: zulässig {fmt(lo)} bis {fmt(hi)}.")
        if self.ring not in (0,1):raise ValueError('Ungültiger Ring.')
def wavelength(U,rel=True):
    K=E*np.asarray(U,float)*1000;return H/np.sqrt(2*M*K*(1+K/(2*M*C*C)) if rel else 2*M*K)
def radii(p,U=None):
    lam=wavelength(p.U if U is None else U,p.rel);theta=np.arcsin(np.asarray(lam)[...,None]/(2*D));return p.L*10*(np.tan(2*theta) if p.plane else np.sin(2*theta))
def inverse(p,r,ring):
    """r in mm, λ in m; a spherical projection cannot exceed L."""
    ratio=np.asarray(r,float)/(p.L*10);ang=np.arctan(ratio) if p.plane else np.arcsin(np.clip(ratio,-1,1))
    return np.where((ratio>=0)&(p.plane|(ratio<=1)),2*D[ring]*np.sin(ang/2),np.nan)
def small_angle(p,r,ring):return np.asarray(r,float)/(p.L*10)*D[ring]
def measured(p):return p.meas/(2 if p.diameter else 1)
class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        setup_math_typography(root);self.tk,self.ttk=tk,ttk;self.root=root;self.p=Params();self.updating=False
        root.title('05 – Elektronenbeugung und de Broglie | JG1/JG2');sw,sh=root.winfo_screenwidth(),root.winfo_screenheight();root.geometry(f"{min(1340,sw-32)}x{min(790,sh-46)}+10+10");root.minsize(min(980,sw-20),min(620,sh-20));root.configure(bg=BG);root.columnconfigure(0,weight=1);root.rowconfigure(1,weight=1);self.style()
        h=tk.Frame(root,bg='#f5f7fa',padx=12,pady=8);h.grid(row=0,column=0,sticky='ew');tk.Label(h,text='05 – Elektronenbeugung und de Broglie',font=(UI_FONT,19,'bold'),bg='#f5f7fa',fg='#203248',anchor='w').pack(fill='x');tk.Label(h,text='Kursstufe JG1/JG2 · Virtuelle Materiewellenbeugung an Graphit',font=(UI_FONT,10),bg='#f5f7fa',fg='#536477',anchor='w').pack(fill='x')
        body=ttk.Frame(root,padding=(8,5));body.grid(row=1,column=0,sticky='nsew');body.rowconfigure(0,weight=1);body.columnconfigure(1,weight=1);left=ttk.Frame(body);left.grid(row=0,column=0,sticky='nsew',padx=(0,7));left.columnconfigure(0,weight=1);left.rowconfigure(2,weight=1)
        par=ttk.LabelFrame(left,text='Virtueller Versuch',padding=5);par.grid(row=0,column=0,sticky='ew',pady=(0,4));par.columnconfigure(1,weight=1);self.vars={};self.scales={};self.entries={}
        self.field(par,0,'U',r'$U$ / kV');self.field(par,1,'L',r'$L$ / cm')
        self.rel=tk.BooleanVar(value=True);self.relcheck=ttk.Checkbutton(par,text='Relativistische Wellenlänge',variable=self.rel,command=lambda:self.change('rel',self.rel.get()),style='Card.TCheckbutton');self.relcheck.grid(row=2,column=0,columnspan=3,sticky='w')
        self.plane=tk.StringVar(value='Kugelschirm (Projektion)');ttk.Label(par,text='Schirm',style='Card.TLabel').grid(row=3,column=0,sticky='w');self.planebox=ttk.Combobox(par,textvariable=self.plane,values=['Kugelschirm (Projektion)','Ebener Schirm'],state='readonly',width=22);self.planebox.grid(row=3,column=1,columnspan=2,sticky='ew');self.planebox.bind('<<ComboboxSelected>>',lambda _:self.change('plane',self.plane.get()=='Ebener Schirm'))
        MathLabel(par,text=r'$d_a=213$ pm (innen); $d_b=123$ pm (außen)'+'\n'+r'$2d\sin\varphi=\lambda$; 1. Ordnung.',style='Small.TLabel',color=MUTED).grid(row=4,column=0,columnspan=3,sticky='w')
        self.reset_button=ttk.Button(par,text='Startwerte',command=self.reset,style='Primary.TButton');self.reset_button.grid(row=5,column=0,columnspan=3,sticky='ew',pady=2)
        mes=ttk.LabelFrame(left,text='Virtuelle Messauswertung',padding=5);mes.grid(row=1,column=0,sticky='ew',pady=(0,4));mes.columnconfigure(1,weight=1)
        self.ring=tk.StringVar(value='a – innerer Ring');ttk.Label(mes,text='Ring',style='Card.TLabel').grid(row=0,column=0,sticky='w');self.ringbox=ttk.Combobox(mes,textvariable=self.ring,values=['a – innerer Ring','b – äußerer Ring'],state='readonly',width=21);self.ringbox.grid(row=0,column=1,columnspan=2,sticky='ew');self.ringbox.bind('<<ComboboxSelected>>',lambda _:self.change('ring',int(self.ring.get().startswith('b'))))
        self.diam=tk.BooleanVar(value=False);self.diamcheck=ttk.Checkbutton(mes,text='Durchmesser statt Radius',variable=self.diam,command=self.change_diameter,style='Card.TCheckbutton');self.diamcheck.grid(row=1,column=0,columnspan=3,sticky='w')
        self.measurelabel=tk.StringVar(value=r'$r$ / mm');self.field(mes,2,'meas',r'$r$ / mm',self.measurelabel)
        self.take=ttk.Button(mes,text='Modellring übernehmen',command=self.take_ring);self.take.grid(row=3,column=0,columnspan=3,sticky='ew',pady=2)
        self.measuretext=tk.StringVar();MathLabel(mes,textvariable=self.measuretext,style='Small.TLabel',color=MUTED).grid(row=4,column=0,columnspan=3,sticky='w')
        info=ttk.LabelFrame(left,text='Modell',padding=5);info.grid(row=2,column=0,sticky='nsew')
        MathLabel(info,text=r'$\lambda=h/p$; $E_\mathrm{kin}=eU$'+'\n'+r'$p=\sqrt{2m_e eU}$ (nichtrel.)'+'\n'+r'$pc=\sqrt{E_\mathrm{kin}(E_\mathrm{kin}+2m_ec^2)}$ (rel.)'+'\nKugelschirm: idealisierte Projektion.\nKeine realen Geräte-Einstellungen.',style='Small.TLabel',color=MUTED).pack(anchor='w')
        right=ttk.LabelFrame(body,text='Beugungsringe und Wellenlänge',padding=4);right.grid(row=0,column=1,sticky='nsew');right.columnconfigure(0,weight=1);right.rowconfigure(1,weight=1);self.readout=tk.StringVar();self.note=tk.StringVar();self.status=tk.StringVar()
        MathLabel(right,textvariable=self.readout,style='Card.TLabel',anchor='w').grid(row=0,column=0,sticky='ew',padx=3)
        self.fig=Figure(figsize=(7,5),dpi=100,facecolor=WHITE);gs=self.fig.add_gridspec(2,2,left=.10,right=.95,bottom=.12,top=.93,wspace=.36,hspace=.57)
        self.axG=self.fig.add_subplot(gs[0,0]);self.axS=self.fig.add_subplot(gs[0,1]);self.axR=self.fig.add_subplot(gs[1,0]);self.axW=self.fig.add_subplot(gs[1,1]);self.g=FigureCanvasTkAgg(self.fig,master=right);self.g.get_tk_widget().configure(width=400,height=280);self.g.get_tk_widget().grid(row=1,column=0,sticky='nsew');self.g.mpl_connect('button_press_event',self.clicked)
        MathLabel(right,textvariable=self.note,style='Small.TLabel',anchor='w',color=MUTED).grid(row=2,column=0,sticky='ew',padx=3)
        ttk.Label(root,textvariable=self.status,style='Status.TLabel',padding=(9,3),anchor='w').grid(row=2,column=0,sticky='ew')
        self.p=replace(self.p,meas=float(radii(self.p)[0]));self.defaults=self.p;self.sync();self.draw()
    def style(self):
        s=self.ttk.Style(self.root);s.theme_use('clam');s.configure('.',font=(UI_FONT,10),background=BG,foreground=INK);s.configure('TFrame',background=BG);s.configure('Card.TFrame',background=WHITE);s.configure('Card.TLabel',background=WHITE,foreground=INK);s.configure('Small.TLabel',background=WHITE,foreground=MUTED);s.configure('Status.TLabel',background='#e6eef4',foreground=MUTED);s.configure('TLabelframe',background=WHITE,bordercolor=BORDER,relief='solid',borderwidth=1);s.configure('TLabelframe.Label',background=WHITE,foreground=NAVY,font=(UI_FONT,12));s.configure('TButton',padding=(4,2),background='#eef4f8',foreground=INK,bordercolor='#afc2d0');s.map('TButton',background=[('active','#dcebf4')]);s.configure('Primary.TButton',background=BLUE,foreground=WHITE);s.configure('Card.TCheckbutton',background=WHITE,foreground=INK)
    def field(self,par,row,k,label,var=None):
        MathLabel(par,text=label,textvariable=var,style='Card.TLabel').grid(row=row,column=0,sticky='w',padx=3);v=self.tk.StringVar();self.vars[k]=v;lo,hi,_=LIMITS[k];sc=self.ttk.Scale(par,from_=lo,to=hi,length=100,command=lambda x,k=k:self.slider(k,x));sc.grid(row=row,column=1,sticky='ew',padx=3);self.scales[k]=sc;ent=self.ttk.Entry(par,width=8,textvariable=v,justify='right');ent.grid(row=row,column=2,padx=2);self.entries[k]=ent;ent.bind('<Return>',lambda _e,k=k:self.commit(k));ent.bind('<FocusOut>',lambda _e,k=k:self.commit(k));ent.bind('<Escape>',lambda _e:self.sync())
    def sync(self):
        self.updating=True
        try:
            self.rel.set(self.p.rel);self.plane.set('Ebener Schirm' if self.p.plane else 'Kugelschirm (Projektion)');self.ring.set('b – äußerer Ring' if self.p.ring else 'a – innerer Ring');self.diam.set(self.p.diameter);self.measurelabel.set(r'$D$ / mm' if self.p.diameter else r'$r$ / mm')
            for k in LIMITS:self.vars[k].set(entryfmt(getattr(self.p,k)));self.scales[k].set(getattr(self.p,k))
        finally:self.updating=False
    def change(self,k,v):
        try:p=replace(self.p,**{k:v})
        except (ValueError,TypeError) as e:self.status.set(str(e));self.sync();return
        if p!=self.p:self.p=p;self.draw()
        self.sync()
    def slider(self,k,x):
        if self.updating:return
        lo,hi,step=LIMITS[k];self.change(k,round(min(hi,max(lo,round((float(x)-lo)/step)*step+lo)),10))
    def commit(self,k):
        if self.updating or self.vars[k].get()==entryfmt(getattr(self.p,k)):return
        try:v=parse_entry(self.vars[k].get())
        except (ValueError,OverflowError):self.status.set('Bitte gültige Zahl eingeben.');self.sync();return
        self.change(k,v)
    def change_diameter(self):
        d=self.diam.get();value=measured(self.p)*(2 if d else 1)
        # A radius larger than 50 mm cannot fit diameter field; reject conversion instead of clamping.
        if value>200:self.status.set('Messwert außerhalb des Durchmesserbereichs.');self.sync();return
        self.p=replace(self.p,diameter=d,meas=value);self.sync();self.draw()
    def take_ring(self):self.change('meas',float(radii(self.p)[self.p.ring])*(2 if self.p.diameter else 1))
    def reset(self):self.p=self.defaults;self.sync();self.draw()
    def clicked(self,e):
        if e.button!=1 or e.xdata is None or e.ydata is None:return
        if e.inaxes==self.axS:self.change('meas',min(200,math.hypot(e.xdata,e.ydata)*(2 if self.p.diameter else 1)))
        elif e.inaxes in (self.axR,self.axW):self.change('U',max(1,min(10,e.xdata)))
    def axes(self,a,x,y):
        a.clear();a.set_xlabel(x,fontsize=9,labelpad=1);a.set_ylabel(y,fontsize=9,labelpad=2);a.tick_params(labelsize=8);a.grid(True,color=GRID,lw=.7);a.set_axisbelow(True);a.xaxis.set_major_locator(MaxNLocator(5));a.yaxis.set_major_locator(MaxNLocator(5));f=FuncFormatter(lambda v,_:mathnum(v,2));a.xaxis.set_major_formatter(f);a.yaxis.set_major_formatter(f)
        for sp in a.spines.values():sp.set_color(BORDER)
    def draw(self):
        p=self.p;rr=radii(p);lam=float(wavelength(p.U,p.rel));lr=float(wavelength(p.U,True));ln=float(wavelength(p.U,False));th=np.arcsin(lam/(2*D));rm=measured(p);lm=float(inverse(p,rm,p.ring));approx=float(small_angle(p,rm,p.ring));self.current=(rr,lam,lm,approx,th)
        a=self.axG;self.axes(a,r'$x$ / cm',r'$y$ / cm');a.set_title('Geometrie · Streuwinkel und Schirm',loc='left',fontsize=10,color=NAVY)
        L=p.L
        a.plot([-L*.25,0],[0,0],color=MUTED,lw=2);a.plot([0,0],[-.7,.7],color=NAVY,lw=3);a.text(0,-.8,'Graphit',ha='center',va='top',fontsize=8)
        colors=[BLUE,RED]
        if p.plane:a.plot([L,L],[-max(rr)/10*1.15,max(rr)/10*1.15],color=GREEN,lw=2.2)
        else:
            phi=np.linspace(-max(th)*2*1.2,max(th)*2*1.2,100);a.plot(L*np.cos(phi),L*np.sin(phi),color=GREEN,lw=2.2)
        for k,c in enumerate(colors):
            x=L if p.plane else L*math.cos(2*th[k]);y=rr[k]/10
            a.plot([0,x],[0,y],color=c,lw=1.6);a.plot([0,x],[0,-y],color=c,lw=1.6);a.plot([x,x],[0,y],ls=':',color=c,lw=1)
        a.plot([0,L],[0,0],color=MUTED,lw=.8,ls='--');a.set_xlim(-L*.29,L*1.07);a.set_ylim(-max(2,rr.max()/10*1.3),max(2,rr.max()/10*1.3));a.set_aspect('equal',adjustable='box')
        a=self.axS;self.axes(a,r'$x$ / mm',r'$y$ / mm');a.set_title('Schirm (anklickbar)',loc='left',fontsize=10,color=NAVY);phi=np.linspace(0,2*PI,361)
        span=max(rr.max()*1.25,rm*1.1,10)
        for k,c in enumerate(colors):a.plot(rr[k]*np.cos(phi),rr[k]*np.sin(phi),color=c,lw=2.2,label='Ring a' if k==0 else 'Ring b')
        a.plot(0,0,'o',color=NAVY,ms=4);a.plot(rm*np.cos(phi),rm*np.sin(phi),color=GREEN,lw=1.6,ls='--',label='Messwert');a.set_xlim(-span,span);a.set_ylim(-span,span);a.set_aspect('equal',adjustable='box')
        a=self.axR;self.axes(a,r'$U$ / kV',r'$r$ / mm');a.set_title('Ringradien über Spannung',loc='left',fontsize=10,color=NAVY);u=np.linspace(1,10,250);r=radii(p,u)
        for k,c in enumerate(colors):a.plot(u,r[:,k],color=c,lw=1.7,label='Ring a' if k==0 else 'Ring b');a.plot(p.U,rr[k],'o',color=c,ms=4)
        a.set_xlim(1,10);a.legend(fontsize=8,loc='best',framealpha=.9)
        a=self.axW;self.axes(a,r'$U$ / kV',r'$\lambda$ / pm');a.set_title('de-Broglie-Wellenlänge',loc='left',fontsize=10,color=NAVY);a.plot(u,wavelength(u,False)*1e12,color=MUTED,ls='--',label='nichtrel.');a.plot(u,wavelength(u,True)*1e12,color=PURPLE,lw=1.7,label='rel.');a.plot(p.U,lam*1e12,'o',color=PURPLE,ms=4)
        if math.isfinite(lm):a.plot(p.U,lm*1e12,'D',color=GREEN,ms=4,label='Messung')
        a.set_xlim(1,10);a.legend(fontsize=8,loc='best',framealpha=.9)
        self.readout.set(r'$\lambda_\mathrm{rel}$ = '+mathnum(lr*1e12,3)+' pm  |  '+r'$\lambda_\mathrm{nr}$ = '+mathnum(ln*1e12,3)+' pm  |  '+r'$\lambda_\mathrm{Modell}$ = '+mathnum(lam*1e12,3)+' pm')
        self.measuretext.set(r'$\lambda_\mathrm{exakt}$ = '+mathnum(lm*1e12,3)+' pm\n'+r'$\lambda_\mathrm{klein}$ = '+mathnum(approx*1e12,3)+' pm\n'+r'$r$ = '+mathnum(rm,2)+' mm; '+r'$D$ = '+mathnum(2*rm,2)+' mm')
        self.note.set(r'Blau: $r_a$ = '+mathnum(rr[0],2)+' mm; rot: '+r'$r_b$ = '+mathnum(rr[1],2)+' mm. Grün: virtueller Messwert.\n'+('Ebener Schirm: '+r'$r=L\tan(2\varphi)$' if p.plane else 'Kugelschirm (Projektion): '+r'$r=L\sin(2\varphi)$')+'; Klick in Diagramm zur Messung.')
        self.status.set('Messradius liegt außerhalb der Kugelprojektion.' if not math.isfinite(lm) else 'Erste Ordnung beider Graphit-Netzebenen; Ringe gleichermaßen schematisch, keine Intensitätsberechnung.')
        self.g.draw_idle()
PURPLE="#805ca4"
class ModelTests(unittest.TestCase):
    def test_lambda(self):self.assertAlmostEqual(float(wavelength(4,False)*1e12),19.3915,3);self.assertLess(wavelength(4,True),wavelength(4,False))
    def test_inverse(self):
        for plane in (0,1):
            for rel in (0,1):
                p=replace(Params(),plane=plane,rel=rel)
                for k,r in enumerate(radii(p)):self.assertAlmostEqual(float(inverse(p,r,k)/wavelength(p.U,rel)),1,12)
    def test_monotonic(self):
        p=Params();self.assertTrue(np.all(radii(p,1)>radii(p,10)));self.assertGreater(radii(p)[1],radii(p)[0])
    def test_bragg(self):
        p=Params();theta=np.arcsin(wavelength(p.U,p.rel)/(2*D));np.testing.assert_allclose(2*D*np.sin(theta),wavelength(p.U,p.rel))
    def test_radius_diameter(self):self.assertEqual(measured(replace(Params(),meas=40,diameter=True)),20)
def main():
    if '--test' in sys.argv:unittest.main(argv=[sys.argv[0]],verbosity=2)
    else:
        import tkinter as tk
        root=tk.Tk();App(root);root.mainloop()
if __name__=='__main__':main()
