#!/usr/bin/env python3
"""17 – Laser als Quantensystem, JG1/JG2.
Start: python laser_quantenmodell.py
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

# Purely dimensionless classroom population model. No real device, field strength,
# optical power, feedback, engineering rate or exposure prediction.
R21=4.;R10=.25
EVENTS=('Absorption','Spontane Emission','Stimulierte Emission')
@dataclass(frozen=True)
class Params:
    pump:float=1.2
    stim:float=.15
    tempo:float=1.
    event:int=2
    def __post_init__(self):
        if not math.isfinite(self.pump) or not 0<=self.pump<=2:raise ValueError('Pumpe: 0 bis 2 Modellwerte.')
        if not math.isfinite(self.stim) or not 0<=self.stim<=2:raise ValueError('Stimulierung: 0 bis 2 Modellwerte.')
        if not math.isfinite(self.tempo) or not .25<=self.tempo<=2:raise ValueError('Tempo: 0,25 bis 2.')
        if self.event not in range(3):raise ValueError('Ungültiger Vorgang.')
def generator(p):
    """Columns are probabilities leaving a state. Pump and stimulation are
    abstract transition rates per unit of model time, not physical quantities."""
    P,S=p.pump,p.stim
    return np.array([[-P-S,R10+S,0],[S,-R10-S,R21],[P,0,-R21]],float)
def evolve(p,pop,dt):
    """Positivity-preserving uniformization for a three-state Markov chain.
    Split into bounded steps, use the Poisson series of a stochastic matrix."""
    if not math.isfinite(dt) or dt<0:raise ValueError('Ungültige Modellzeit.')
    v=np.asarray(pop,float).copy()
    if dt==0:return v
    A=generator(p);rate=float(np.max(-np.diag(A)));T=np.eye(3)+A/rate
    count=max(1,int(math.ceil(dt/.25)));h=dt/count;mu=rate*h
    for _ in range(count):
        term=v.copy();w=math.exp(-mu);out=w*term
        for k in range(1,32):
            term=T@term;w*=mu/k;out+=w*term
        v=out/np.sum(out)
    return v
def event_waves(event,x):
    """Illustrative equal-frequency phase comparisons, not physical fields."""
    x=np.asarray(x,float);w=np.cos(2*PI*x)
    if event==0:return w,np.full_like(x,np.nan)
    if event==1:return w,np.cos(2*PI*x+1.25)
    return w,w.copy()
PURPLE="#805ca4"
class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        setup_math_typography(root);self.tk,self.ttk=tk,ttk;self.root=root;self.p=Params();self.updating=False;self.closed=False;self.running=False;self.t=0.;self.pop=np.array([1.,0.,0.]);self.history=[(0.,*self.pop)];self.last=time.monotonic()
        root.title('17 – Laser als Quantensystem | JG1/JG2');sw,sh=root.winfo_screenwidth(),root.winfo_screenheight();root.geometry(f"{min(1340,sw-32)}x{min(790,sh-46)}+10+10");root.minsize(min(980,sw-20),min(620,sh-20));root.configure(bg=BG);root.columnconfigure(0,weight=1);root.rowconfigure(1,weight=1);self.style()
        h=tk.Frame(root,bg='#f5f7fa',padx=12,pady=8);h.grid(row=0,column=0,sticky='ew');tk.Label(h,text='17 – Laser als Quantensystem',font=(UI_FONT,19,'bold'),bg='#f5f7fa',fg='#203248',anchor='w').pack(fill='x');tk.Label(h,text='Kursstufe JG1/JG2 · Idealisierte drei Niveaus, Besetzungsinversion und Kohärenz',font=(UI_FONT,10),bg='#f5f7fa',fg='#536477',anchor='w').pack(fill='x')
        body=ttk.Frame(root,padding=(8,5));body.grid(row=1,column=0,sticky='nsew');body.rowconfigure(0,weight=1);body.columnconfigure(1,weight=1);left=ttk.Frame(body);left.grid(row=0,column=0,sticky='nsew',padx=(0,7));left.columnconfigure(0,weight=1);left.rowconfigure(2,weight=1)
        par=ttk.LabelFrame(left,text='Drei-Niveau-Lehrmodell',padding=5);par.grid(row=0,column=0,sticky='ew',pady=(0,4));par.columnconfigure(1,weight=1);self.vars={};self.scales={};self.entries={}
        self.field(par,0,'pump',r'Pumpe $P$',0,2,.05);self.field(par,1,'stim',r'Stimulus $S$',0,2,.05);self.field(par,2,'tempo','Tempo',.25,2,.05)
        row=ttk.Frame(par,style='Card.TFrame');row.grid(row=3,column=0,columnspan=3,sticky='ew',pady=3)
        for i in range(3):row.columnconfigure(i,weight=1)
        self.play=ttk.Button(row,text='Start',command=self.toggle,style='Primary.TButton');self.play.grid(row=0,column=0,sticky='ew',padx=1);self.begin=ttk.Button(row,text='Anfang',command=self.rewind);self.begin.grid(row=0,column=1,sticky='ew',padx=1);self.reset_button=ttk.Button(row,text='Startwerte',command=self.reset);self.reset_button.grid(row=0,column=2,sticky='ew',padx=1)
        self.pumpoff=ttk.Button(par,text='Pumpe aus',command=lambda:self.change('pump',0.));self.pumpoff.grid(row=4,column=0,columnspan=3,sticky='ew',pady=2)
        MathLabel(par,text='Alle Raten und Zeiten dimensionslos.\nSchnelle Relaxation 2 → 1; langsamere\nspontane Emission 1 → 0.\nStimulus: Auf- und Abwärtsübergänge.',style='Small.TLabel',color=MUTED).grid(row=5,column=0,columnspan=3,sticky='w')
        ev=ttk.LabelFrame(left,text='Einzelvorgang (schematisch)',padding=5);ev.grid(row=1,column=0,sticky='ew',pady=(0,4));ev.columnconfigure(0,weight=1);self.event=tk.StringVar();self.eventbox=ttk.Combobox(ev,textvariable=self.event,values=EVENTS,state='readonly',width=28);self.eventbox.grid(row=0,column=0,sticky='ew');self.eventbox.bind('<<ComboboxSelected>>',lambda _:self.change('event',EVENTS.index(self.event.get())));self.eventtext=tk.StringVar();MathLabel(ev,textvariable=self.eventtext,style='Small.TLabel',color=MUTED).grid(row=1,column=0,sticky='w')
        info=ttk.LabelFrame(left,text='Besetzungsinversion',padding=5);info.grid(row=2,column=0,sticky='nsew');self.readout=tk.StringVar();MathLabel(info,textvariable=self.readout,style='Card.TLabel',color=NAVY).pack(anchor='w')
        MathLabel(info,text=r'$N_1>N_0$: Besetzungsinversion.'+'\nKein reales Gerät, keine Leistung,\nkeine Laserparameter oder Anwendung.',style='Small.TLabel',color=MUTED).pack(anchor='w',pady=3)
        right=ttk.LabelFrame(body,text='Energieniveaus, Einzelvorgang und Populationen',padding=4);right.grid(row=0,column=1,sticky='nsew');right.columnconfigure(0,weight=1);right.rowconfigure(1,weight=1);self.summary=tk.StringVar();self.note=tk.StringVar();self.status=tk.StringVar()
        MathLabel(right,textvariable=self.summary,style='Card.TLabel',anchor='w').grid(row=0,column=0,sticky='ew',padx=3)
        self.fig=Figure(figsize=(7,5),dpi=100,facecolor=WHITE);gs=self.fig.add_gridspec(2,2,left=.10,right=.95,bottom=.12,top=.93,wspace=.31,hspace=.57,height_ratios=(1.,1.04))
        self.axE=self.fig.add_subplot(gs[0,0]);self.axW=self.fig.add_subplot(gs[0,1]);self.axN=self.fig.add_subplot(gs[1,:]);self.g=FigureCanvasTkAgg(self.fig,master=right);self.g.get_tk_widget().configure(width=400,height=280);self.g.get_tk_widget().grid(row=1,column=0,sticky='nsew')
        MathLabel(right,textvariable=self.note,style='Small.TLabel',anchor='w',color=MUTED).grid(row=2,column=0,sticky='ew',padx=3)
        ttk.Label(root,textvariable=self.status,style='Status.TLabel',padding=(9,3),anchor='w').grid(row=2,column=0,sticky='ew')
        self.sync();self.draw();root.protocol('WM_DELETE_WINDOW',self.close);self.after_id=root.after(150,self.tick)
    def style(self):
        s=self.ttk.Style(self.root);s.theme_use('clam');s.configure('.',font=(UI_FONT,10),background=BG,foreground=INK);s.configure('TFrame',background=BG);s.configure('Card.TFrame',background=WHITE);s.configure('Card.TLabel',background=WHITE,foreground=INK);s.configure('Small.TLabel',background=WHITE,foreground=MUTED);s.configure('Status.TLabel',background='#e6eef4',foreground=MUTED);s.configure('TLabelframe',background=WHITE,bordercolor=BORDER,relief='solid',borderwidth=1);s.configure('TLabelframe.Label',background=WHITE,foreground=NAVY,font=(UI_FONT,12));s.configure('TButton',padding=(4,2),background='#eef4f8',foreground=INK,bordercolor='#afc2d0');s.map('TButton',background=[('active','#dcebf4')]);s.configure('Primary.TButton',background=BLUE,foreground=WHITE);s.map('Primary.TButton',background=[('active','#124a8b')])
    def field(self,par,row,k,label,lo,hi,step):
        MathLabel(par,text=label,style='Card.TLabel').grid(row=row,column=0,sticky='w',padx=3);v=self.tk.StringVar();self.vars[k]=v;sc=self.ttk.Scale(par,from_=lo,to=hi,length=100,command=lambda x,k=k,lo=lo,step=step:self.slider(k,x,lo,step));sc.grid(row=row,column=1,sticky='ew',padx=3);self.scales[k]=sc;ent=self.ttk.Entry(par,width=8,textvariable=v,justify='right');ent.grid(row=row,column=2,padx=2);self.entries[k]=ent;ent.bind('<Return>',lambda _e,k=k:self.commit(k));ent.bind('<FocusOut>',lambda _e,k=k:self.commit(k));ent.bind('<Escape>',lambda _e:self.sync())
    def sync(self):
        self.updating=True
        try:
            self.event.set(EVENTS[self.p.event])
            for k in self.vars:self.vars[k].set(entryfmt(getattr(self.p,k)));self.scales[k].set(getattr(self.p,k))
        finally:self.updating=False
        self.play.configure(text='Pause' if self.running else 'Start')
    def advance(self,now):
        if self.running:
            dt=min(max(0.,now-self.last),.25)*self.p.tempo
            if dt>0:self.pop=evolve(self.p,self.pop,dt);self.t+=dt;self.history.append((self.t,*self.pop))
            if len(self.history)>2000:self.history=self.history[-1500:]
        self.last=now
    def change(self,k,v):
        try:p=replace(self.p,**{k:v})
        except (ValueError,TypeError) as e:self.status.set(str(e));self.sync();return
        if p!=self.p:self.advance(time.monotonic());self.p=p;self.draw()
        self.sync()
    def slider(self,k,x,lo,step):
        if self.updating:return
        self.change(k,round(round((float(x)-lo)/step)*step+lo,10))
    def commit(self,k):
        if self.updating or self.vars[k].get()==entryfmt(getattr(self.p,k)):return
        try:v=parse_entry(self.vars[k].get())
        except (ValueError,OverflowError):self.status.set('Bitte gültige Zahl eingeben.');self.sync();return
        self.change(k,v)
    def toggle(self):
        self.advance(time.monotonic());self.running=not self.running;self.sync();self.draw()
    def rewind(self):
        self.running=False;self.t=0.;self.pop=np.array([1.,0.,0.]);self.history=[(0.,*self.pop)];self.last=time.monotonic();self.sync();self.draw()
    def reset(self):self.p=Params();self.rewind()
    def axes(self,a,x,y):
        a.clear();a.set_xlabel(x,fontsize=9,labelpad=1);a.set_ylabel(y,fontsize=9,labelpad=2);a.tick_params(labelsize=8);a.grid(True,color=GRID,lw=.7);a.set_axisbelow(True);a.xaxis.set_major_locator(MaxNLocator(5));a.yaxis.set_major_locator(MaxNLocator(5));f=FuncFormatter(lambda v,_:mathnum(v,2));a.xaxis.set_major_formatter(f);a.yaxis.set_major_formatter(f)
        for sp in a.spines.values():sp.set_color(BORDER)
    def draw(self):
        p=self.p;n0,n1,n2=self.pop;delta=n1-n0;colors=[BLUE,GREEN,PURPLE];self.current=(self.t,self.pop.copy(),delta)
        a=self.axE;a.clear();a.set_title('Drei Energieniveaus (schematisch)',loc='left',fontsize=10,color=NAVY);a.set_xlim(0,1);a.set_ylim(-.3,2.4);a.axis('off')
        for k,n in enumerate(self.pop):
            a.plot([.12,.8],[k,k],color=colors[k],lw=1.4);a.plot([.15,.15+.58*n],[k+.07,k+.07],color=colors[k],lw=6,solid_capstyle='butt');a.text(.83,k,r'$N_'+str(k)+'$ '+fmt(n*100,1)+' %',fontsize=8,va='center',color=colors[k])
        a.annotate('',xy=(.22,2),xytext=(.22,0),arrowprops=dict(arrowstyle='->',color=RED,lw=1.6,alpha=.9 if p.pump>0 else .2));a.text(.24,1.52,'Pumpe',fontsize=8,color=RED)
        a.annotate('',xy=(.50,1),xytext=(.50,2),arrowprops=dict(arrowstyle='->',color=MUTED,lw=1.2,ls='--'));a.text(.52,1.5,'Relaxation',fontsize=8,color=MUTED)
        a.annotate('',xy=(.66,0),xytext=(.66,1),arrowprops=dict(arrowstyle='->',color=GREEN,lw=1.6));a.text(.68,.42,'Emission',fontsize=8,color=GREEN)
        if p.stim>0:a.annotate('',xy=(.38,1),xytext=(.38,0),arrowprops=dict(arrowstyle='<->',color=PURPLE,lw=1.6));a.text(.40,.42,'Stimulus',fontsize=8,color=PURPLE)
        a=self.axW;a.clear();a.set_title(EVENTS[p.event]+' · Phasenbild',loc='left',fontsize=10,color=NAVY);a.set_xlim(0,3);a.set_ylim(-.4,2.4);a.axis('off');x=np.linspace(0,3,601);u,v=event_waves(p.event,x-self.t*.35)
        a.plot(x,.7+.27*u,color=BLUE,lw=1.5)
        if p.event==0:
            a.text(.03,.93,'Einfallendes Photon',fontsize=8,color=BLUE);a.text(.03,1.7,'Photon aufgenommen',fontsize=9,color=GREEN);a.text(.03,1.4,r'$E_0\rightarrow E_1$',fontsize=10,color=NAVY)
            ev='Ein Photon hebt ein System von\nNiveau 0 auf 1. Keine Emission.'
        elif p.event==1:
            a.plot(x,1.7+.27*v,color=PURPLE,lw=1.5);a.text(.03,.98,'Spontan: Beispiel 1',fontsize=8,color=BLUE);a.text(.03,1.98,'Spontan: Beispiel 2',fontsize=8,color=PURPLE)
            ev='Ein angeregtes System emittiert.\nPhasen unabhängig (Beispiel).'
        else:
            a.plot(x,1.7+.27*v,color=PURPLE,lw=1.5);a.text(.03,.98,'Anregendes Photon',fontsize=8,color=BLUE);a.text(.03,1.98,'Stimuliert emittiertes Photon',fontsize=8,color=PURPLE)
            ev='Emission in denselben Modus.\nGleiche Frequenz und Phase.'
        self.eventtext.set(ev)
        a=self.axN;self.axes(a,r'$\tau$ (Modellzeit)',r'$N_i/N$ / %');a.set_title('Besetzungen und Inversion (normiert)',loc='left',fontsize=10,color=NAVY);hist=np.array(self.history);lo=max(0,self.t-10);hi=max(10,self.t);mask=hist[:,0]>=lo
        for k,c in enumerate(colors):a.plot(hist[mask,0],hist[mask,k+1]*100,color=c,lw=1.6,label=r'$N_'+str(k)+'/N$');a.plot(self.t,self.pop[k]*100,'o',color=c,ms=4)
        a.plot(hist[mask,0],(hist[mask,2]-hist[mask,1])*100,color=RED,lw=1.3,ls='--',label=r'$(N_1-N_0)/N$');a.axhline(0,color=MUTED,lw=.7);a.set_xlim(lo,hi);a.set_ylim(-105,105);a.legend(ncol=2,fontsize=8,loc='lower right',framealpha=.9)
        self.summary.set(r'$\tau$ = '+mathnum(self.t,2)+'  |  '+r'$N_0/N$ = '+mathnum(n0*100,1)+' %  |  '+r'$N_1/N$ = '+mathnum(n1*100,1)+' %  |  '+r'$N_2/N$ = '+mathnum(n2*100,1)+' %')
        self.readout.set(r'$(N_1-N_0)/N$ = '+mathnum(delta*100,1)+' %\n'+('Inversion vorhanden.' if delta>0 else 'Keine Besetzungsinversion.')+'\n'+r'$\sum_i N_i/N$ = '+mathnum(sum(self.pop)*100,2)+' %')
        self.note.set('Raten sind Modellwerte, nicht Laserparameter. Wellenbild qualitativ, keine Feldstärke.\nEinzelvorgang unabhängig von der aktuellen Population anwählbar.')
        self.status.set('Besetzungsinversion: mehr Systeme in Niveau 1 als in Niveau 0.' if delta>0 else 'Keine Inversion. Pumpe, Relaxation und Stimulierung verändern die normierten Besetzungen.')
        self.g.draw_idle()
    def tick(self):
        if self.closed:return
        if self.running:self.advance(time.monotonic());self.draw()
        self.after_id=self.root.after(150,self.tick)
    def close(self):
        self.closed=True
        if self.after_id is not None:self.root.after_cancel(self.after_id)
        self.root.destroy()
class ModelTests(unittest.TestCase):
    def test_conservation(self):
        for P in (0,1.2,2):
            for S in (0,.15,2):
                v=evolve(Params(pump=P,stim=S),[1,0,0],20);self.assertAlmostEqual(float(sum(v)),1,13);self.assertGreaterEqual(float(min(v)),0)
    def test_no_pump(self):np.testing.assert_allclose(evolve(Params(pump=0,stim=0),[1,0,0],10),[1,0,0])
    def test_relaxation(self):
        p=Params(pump=0,stim=0);v=evolve(p,[0,1,0],2);self.assertAlmostEqual(v[1],math.exp(-R10*2),12)
    def test_stim(self):
        p=Params(pump=0,stim=1);A=generator(p);self.assertAlmostEqual(A[1,0],1);self.assertAlmostEqual(A[0,1],1+R10)
    def test_waves(self):
        x=np.linspace(0,3,100);a,b=event_waves(2,x);np.testing.assert_allclose(a,b);a,b=event_waves(1,x);self.assertGreater(np.max(abs(a-b)),.5);a,b=event_waves(0,x);self.assertTrue(np.all(np.isnan(b)))
def main():
    if '--test' in sys.argv:unittest.main(argv=[sys.argv[0]],verbosity=2)
    else:
        import tkinter as tk
        root=tk.Tk();App(root);root.mainloop()
if __name__=='__main__':main()
