#!/usr/bin/env python3
"""11 – Wasserstoffspektrum und Bohrs Atommodell, JG1/JG2.
Start: python wasserstoffspektrum.py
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

H=6.62607015e-34;C=299792458.;E=1.602176634e-19;RINF=10973731.56816;M_RATIO=1836.15267343;RH=RINF/(1+1/M_RATIO);EH=H*C*RH/E;A0=5.29177210544e-11
MODES=('Emission','Absorption (Photon)','Stoßanregung (Elektron)')
PRESETS=('Hα: rotes Licht','Hβ: blaugrünes Licht','Lyman-α: UV-Licht','Passendes Photon','Unpassendes Photon','Stoß: Überschussenergie','Stoß: zu wenig Energie')
PRESET_VALUES=((2,3,0,2.),(2,4,0,2.),(1,2,0,2.),(2,3,1,None),(2,3,1,1.),(2,3,2,3.),(2,3,2,1.))
SERIES=('Alle (n ≤ 10)','Lyman (n = 1)','Balmer (n = 2)','Paschen (n = 3)','Brackett (n = 4)','Pfund (n = 5)','Humphreys (n = 6)')
SCOLS=['#7657b3','#1759a7','#16805d','#bd7527','#b6383d','#536477','#708090','#8494a2','#9daab3']
@dataclass(frozen=True)
class Params:
    lower:int=2
    upper:int=3
    mode:int=0
    series:int=0
    incoming:float=2.
    zoom:bool=False
    def __post_init__(self):
        if not (1<=self.lower<self.upper<=10 and self.lower==round(self.lower) and self.upper==round(self.upper)):raise ValueError('Es gilt 1 ≤ unteres n < oberes n ≤ 10.')
        if self.mode not in range(3) or self.series not in range(7):raise ValueError('Ungültige Auswahl.')
        if not math.isfinite(self.incoming) or not 0<=self.incoming<=16:raise ValueError('Anregungsenergie: 0 bis 16 eV.')
def energy(n):return -EH/np.asarray(n,float)**2
def transition(lo,hi):
    d=float(energy(hi)-energy(lo));return d,d*E/H,H*C/(d*E)*1e9
def lines(series=0):
    return [(lo,hi,*transition(lo,hi)) for lo in range(1,10) if not series or lo==series for hi in range(lo+1,11)]
def outcome(p):
    d,f,w=transition(p.lower,p.upper)
    if p.mode==0:return True,d,0.
    if p.mode==1:
        ok=abs(p.incoming-d)<=1e-10
        return ok,-d if ok else 0.,0. if ok else p.incoming
    ok=p.incoming+1e-12>=d
    return ok,0.,max(0.,p.incoming-d) if ok else p.incoming
def wavecolor(w):
    if not 380<=w<=750:return '#9098a0'
    if w<440:r,b=(440-w)/60,1;g=0
    elif w<490:r,g,b=0,(w-440)/50,1
    elif w<510:r,g,b=0,1,(510-w)/20
    elif w<580:r,g,b=(w-510)/70,1,0
    elif w<645:r,g,b=1,(645-w)/65,0
    else:r,g,b=1,0,0
    return tuple((v*.82)**.8 for v in (r,g,b))
PURPLE='#805ca4'
class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        setup_math_typography(root);self.tk,self.ttk=tk,ttk;self.root=root;self.p=Params();self.updating=False;self.running=False;self.phase=0.;self.last=time.monotonic();self.closed=False
        root.title('11 – Wasserstoffspektrum und Bohrs Atommodell | JG1/JG2');sw,sh=root.winfo_screenwidth(),root.winfo_screenheight();root.geometry(f"{min(1340,sw-32)}x{min(790,sh-46)}+10+10");root.minsize(min(980,sw-20),min(620,sh-20));root.configure(bg=BG);root.columnconfigure(0,weight=1);root.rowconfigure(1,weight=1);self.style()
        h=tk.Frame(root,bg='#f5f7fa',padx=12,pady=8);h.grid(row=0,column=0,sticky='ew');tk.Label(h,text='11 – Wasserstoffspektrum und Bohrs Atommodell',font=(UI_FONT,19,'bold'),bg='#f5f7fa',fg='#203248',anchor='w').pack(fill='x');tk.Label(h,text='Kursstufe JG1/JG2 · Quantisierte Energien und atomare Übergänge',font=(UI_FONT,10),bg='#f5f7fa',fg='#536477',anchor='w').pack(fill='x')
        body=ttk.Frame(root,padding=(8,5));body.grid(row=1,column=0,sticky='nsew');body.rowconfigure(0,weight=1);body.columnconfigure(1,weight=1);left=ttk.Frame(body);left.grid(row=0,column=0,sticky='nsew',padx=(0,7));left.columnconfigure(0,weight=1);left.rowconfigure(2,weight=1)
        par=ttk.LabelFrame(left,text='1 – Beispiel und Vorgang wählen',padding=5);par.grid(row=0,column=0,sticky='ew',pady=(0,4));par.columnconfigure(1,weight=1)
        self.mode=tk.StringVar();ttk.Label(par,text='Vorgang',style='Card.TLabel').grid(row=1,column=0,sticky='w');self.modebox=ttk.Combobox(par,textvariable=self.mode,values=MODES,state='readonly',width=24);self.modebox.grid(row=1,column=1,columnspan=2,sticky='ew');self.modebox.bind('<<ComboboxSelected>>',lambda _:self.change('mode',MODES.index(self.mode.get())))
        self.preset_var=tk.StringVar(value=PRESETS[0]);self.presetbox=ttk.Combobox(par,textvariable=self.preset_var,values=PRESETS,state='readonly',width=24);ttk.Label(par,text='Beispiel',style='Card.TLabel').grid(row=0,column=0,sticky='w');self.presetbox.grid(row=0,column=1,columnspan=2,sticky='ew',pady=(0,3));self.presetbox.bind('<<ComboboxSelected>>',lambda _:self.preset(PRESETS.index(self.preset_var.get())))
        self.vars={};self.scales={};self.entries={}
        self.field(par,2,'lower',r'Unteres Niveau $n_\mathrm{u}$',1,9,1);self.field(par,3,'upper',r'Oberes Niveau $n_\mathrm{o}$',2,10,1)
        self.field(par,4,'incoming',r'$E_\mathrm{zu}$ / eV',0,16,.01);self.match=ttk.Button(par,text='Passende Energie wählen',command=self.match_energy);self.match.grid(row=5,column=0,columnspan=3,sticky='ew',pady=2)
        row=ttk.Frame(par,style='Card.TFrame');row.grid(row=6,column=0,columnspan=3,sticky='ew',pady=3)
        for i in range(3):row.columnconfigure(i,weight=1)
        self.play=ttk.Button(row,text='Start',command=self.toggle,style='Primary.TButton');self.play.grid(row=0,column=0,sticky='ew',padx=1);self.begin=ttk.Button(row,text='Anfang',command=self.rewind);self.begin.grid(row=0,column=1,sticky='ew',padx=1);self.reset_button=ttk.Button(row,text='Startwerte',command=self.reset);self.reset_button.grid(row=0,column=2,sticky='ew',padx=1)
        spec=ttk.LabelFrame(left,text='2 – Spektrum untersuchen',padding=5);spec.grid(row=1,column=0,sticky='ew',pady=(0,4));spec.columnconfigure(1,weight=1)
        self.series=tk.StringVar();ttk.Label(spec,text='Serie',style='Card.TLabel').grid(row=0,column=0,sticky='w');self.seriesbox=ttk.Combobox(spec,textvariable=self.series,values=SERIES,state='readonly',width=22);self.seriesbox.grid(row=0,column=1,sticky='ew');self.seriesbox.bind('<<ComboboxSelected>>',lambda _:self.change('series',SERIES.index(self.series.get())))
        self.zoom=tk.BooleanVar();self.zoomcheck=ttk.Checkbutton(spec,text='Energiebereich ab n = 2 vergrößern',variable=self.zoom,style='Card.TCheckbutton',command=lambda:self.change('zoom',self.zoom.get()));self.zoomcheck.grid(row=1,column=0,columnspan=2,sticky='w')
        MathLabel(spec,text=r'$E_n=-hcR_\mathrm{H}/n^2$'+'\n'+r'$\Delta E=hf=hc/\lambda_0$',style='Small.TLabel',color=MUTED).grid(row=2,column=0,columnspan=2,sticky='w')
        info=ttk.LabelFrame(left,text='3 – Ergebnis und Energiebilanz',padding=5);info.grid(row=2,column=0,sticky='nsew');self.guide=tk.StringVar();ttk.Label(info,textvariable=self.guide,style='Small.TLabel',wraplength=280,justify='left').pack(anchor='w',pady=(0,3));self.balance=tk.StringVar();MathLabel(info,textvariable=self.balance,style='Card.TLabel',color=NAVY).pack(anchor='w')
        
        right=ttk.LabelFrame(body,text='Energieniveaus und Wasserstofflinien',padding=4);right.grid(row=0,column=1,sticky='nsew');right.columnconfigure(0,weight=1);right.rowconfigure(1,weight=1);self.readout=tk.StringVar();self.note=tk.StringVar();self.status=tk.StringVar()
        MathLabel(right,textvariable=self.readout,style='Card.TLabel',anchor='w').grid(row=0,column=0,sticky='ew',padx=3)
        self.fig=Figure(figsize=(7,5),dpi=100,facecolor=WHITE);gs=self.fig.add_gridspec(2,2,left=.10,right=.95,bottom=.12,top=.93,wspace=.31,hspace=.57)
        self.axE=self.fig.add_subplot(gs[0,0]);self.axB=self.fig.add_subplot(gs[0,1]);self.axS=self.fig.add_subplot(gs[1,0]);self.axV=self.fig.add_subplot(gs[1,1]);self.g=FigureCanvasTkAgg(self.fig,master=right);self.g.get_tk_widget().configure(width=400,height=280);self.g.get_tk_widget().grid(row=1,column=0,sticky='nsew');self.g.mpl_connect('button_press_event',self.clicked)
        MathLabel(right,textvariable=self.note,style='Small.TLabel',anchor='w',color=MUTED).grid(row=2,column=0,sticky='ew',padx=3)
        ttk.Label(root,textvariable=self.status,style='Status.TLabel',padding=(9,3),anchor='w').grid(row=2,column=0,sticky='ew')
        self.sync();self.draw();root.protocol('WM_DELETE_WINDOW',self.close);self.after_id=root.after(180,self.tick)
    def style(self):
        s=self.ttk.Style(self.root);s.theme_use('clam');s.configure('.',font=(UI_FONT,10),background=BG,foreground=INK);s.configure('TFrame',background=BG);s.configure('Card.TFrame',background=WHITE);s.configure('Card.TLabel',background=WHITE,foreground=INK);s.configure('Small.TLabel',background=WHITE,foreground=MUTED);s.configure('Status.TLabel',background='#e6eef4',foreground=MUTED);s.configure('TLabelframe',background=WHITE,bordercolor=BORDER,relief='solid',borderwidth=1);s.configure('TLabelframe.Label',background=WHITE,foreground=NAVY,font=(UI_FONT,12));s.configure('TButton',padding=(4,2),background='#eef4f8',foreground=INK,bordercolor='#afc2d0');s.map('TButton',background=[('active','#dcebf4')]);s.configure('Primary.TButton',background=BLUE,foreground=WHITE);s.configure('Card.TCheckbutton',background=WHITE,foreground=INK)
    def field(self,par,row,k,label,lo,hi,step):
        MathLabel(par,text=label,style='Card.TLabel').grid(row=row,column=0,sticky='w',padx=3);v=self.tk.StringVar();self.vars[k]=v;sc=self.ttk.Scale(par,from_=lo,to=hi,length=100,command=lambda x,k=k,lo=lo,step=step:self.slider(k,x,lo,step));sc.grid(row=row,column=1,sticky='ew',padx=3);self.scales[k]=sc;ent=self.ttk.Entry(par,width=8,textvariable=v,justify='right');ent.grid(row=row,column=2,padx=2);self.entries[k]=ent;ent.bind('<Return>',lambda _e,k=k:self.commit(k));ent.bind('<FocusOut>',lambda _e,k=k:self.commit(k));ent.bind('<Escape>',lambda _e:self.sync())
    def sync(self):
        self.updating=True
        try:
            self.mode.set(MODES[self.p.mode]);self.series.set(SERIES[self.p.series]);self.zoom.set(self.p.zoom)
            for k in self.vars:self.vars[k].set(entryfmt(getattr(self.p,k)));self.scales[k].set(getattr(self.p,k))
            for w in (self.entries['incoming'],self.scales['incoming'],self.match):w.state(['disabled'] if self.p.mode==0 else ['!disabled'])
        finally:self.updating=False
        self.play.configure(text='Pause' if self.running else 'Start' if self.phase==0 else 'Erneut' if self.phase>=1 else 'Weiter')
        self.match.configure(text='Resonanzenergie wählen' if self.p.mode==1 else 'Mindestenergie wählen' if self.p.mode==2 else 'Keine Zufuhr nötig')
    def preset(self,i):
        lo,hi,mode,ein=PRESET_VALUES[i];ein=transition(lo,hi)[0] if ein is None else ein
        self.p=Params(lower=lo,upper=hi,mode=mode,incoming=ein,series=lo if lo<=6 else 0,zoom=lo>=2);self.preset_var.set(PRESETS[i]);self.rewind()
    def change(self,k,v):
        try:
            if k in ('lower','upper') and v==round(v):v=int(v)
            if k=='incoming' and self.p.mode==1 and math.isfinite(v) and abs(v-transition(self.p.lower,self.p.upper)[0])<=.00005:v=transition(self.p.lower,self.p.upper)[0]
            p=replace(self.p,**{k:v})
            if k=='series' and v and p.lower!=v:p=replace(p,lower=v,upper=max(v+1,p.upper))
            elif k in ('lower','upper') and p.series and p.series!=p.lower:p=replace(p,series=0)
        except (ValueError,TypeError,OverflowError) as e:self.status.set(str(e));self.sync();return
        if p!=self.p:
            # Series/zoom are views; transitions change initial state.
            self.p=p;self.preset_var.set('Eigene Einstellung')
            if k not in ('series','zoom'):self.running=False;self.phase=0.
            self.draw()
        self.sync()
    def slider(self,k,x,lo,step):
        if self.updating:return
        self.change(k,round(round((float(x)-lo)/step)*step+lo,10))
    def commit(self,k):
        if self.updating or self.entries[k].instate(['disabled']) or self.vars[k].get()==entryfmt(getattr(self.p,k)):return
        try:v=parse_entry(self.vars[k].get())
        except (ValueError,OverflowError):self.status.set('Bitte gültige Zahl eingeben.');self.sync();return
        self.change(k,v)
    def match_energy(self):self.change('incoming',transition(self.p.lower,self.p.upper)[0])
    def toggle(self):
        if self.running:self.running=False
        else:
            if self.phase>=1:self.phase=0.
            self.running=True;self.last=time.monotonic()
        self.sync();self.draw()
    def rewind(self):self.running=False;self.phase=0.;self.sync();self.draw()
    def reset(self):self.p=Params();self.preset_var.set(PRESETS[0]);self.rewind()
    def clicked(self,e):
        if e.button!=1 or e.xdata is None or e.inaxes not in (self.axS,self.axV):return
        candidates=[v for v in lines(self.p.series) if e.inaxes==self.axS or 380<=v[4]<=750]
        if not candidates or e.xdata<=0:return
        lo,hi,*_=min(candidates,key=lambda v:abs(math.log(v[4]/e.xdata)) if e.inaxes==self.axS else abs(v[4]-e.xdata));self.p=replace(self.p,lower=lo,upper=hi);self.preset_var.set('Eigene Einstellung');self.rewind()
    def axes(self,a,x,y):
        a.clear();a.set_xlabel(x,fontsize=9,labelpad=1);a.set_ylabel(y,fontsize=9,labelpad=2);a.tick_params(labelsize=8);a.grid(True,color=GRID,lw=.7);a.set_axisbelow(True);a.xaxis.set_major_locator(MaxNLocator(5));a.yaxis.set_major_locator(MaxNLocator(5));f=FuncFormatter(lambda v,_:mathnum(v,2));a.xaxis.set_major_formatter(f);a.yaxis.set_major_formatter(f)
        for sp in a.spines.values():sp.set_color(BORDER)
    def draw(self):
        p=self.p;d,f,w=transition(p.lower,p.upper);ok,ph,rest=outcome(p);done=self.phase>=.5 and ok;start=p.upper if p.mode==0 else p.lower;end=p.lower if p.mode==0 else p.upper;level=end if done else start;self.current=(d,f,w,ok,ph,rest,level)
        a=self.axE;self.axes(a,'',r'$E$ / eV');a.set_title('Energieniveaus',loc='left',fontsize=10,color=NAVY);a.set_xlim(-.12,1.08);a.set_xticks([]);zoom=p.zoom and p.lower>=2;a.set_ylim(-3.8 if zoom else -14.4,1.0)
        for n in range(1,11):
            en=float(energy(n));a.plot([.12,.78],[en,en],color=PURPLE if n in (p.lower,p.upper) else MUTED,lw=2 if n in (p.lower,p.upper) else .75)
            if n==p.upper:a.text(.09,en,r'$n$='+str(n),fontsize=8,va='center',ha='right',color=PURPLE,clip_on=True)
            elif n in (1,p.lower):a.text(.83,en,r'$n$='+str(n),fontsize=8,va='center',color=PURPLE if n==p.lower else MUTED,clip_on=True)
        a.axhline(0,color=NAVY,ls='--',lw=.8);a.text(.12,0,'Ionisationsgrenze',fontsize=8,va='bottom',color=MUTED)
        a.annotate('',xy=(.5,float(energy(end))),xytext=(.5,float(energy(start))),arrowprops=dict(arrowstyle='->',lw=2,color=GREEN if ok else RED,linestyle='-' if ok else '--'));a.plot(.35,energy(level),'o',color=BLUE,ms=6)
        a=self.axB;a.clear();a.set_title('Bohr-Bild (historisch)',loc='left',fontsize=10,color=NAVY);a.axis('off');a.set_aspect('equal');phi=np.linspace(0,2*PI,361);R=p.upper**2
        for n in sorted(set([1,p.lower,p.upper])):
            r=n*n/R;a.plot(r*np.cos(phi),r*np.sin(phi),color=PURPLE if n in (p.lower,p.upper) else BORDER,lw=1.3,ls='--')
            if n in (p.lower,p.upper):
                ang=math.radians(-38 if n==p.lower else 30);a.text((r+.09)*math.cos(ang),(r+.09)*math.sin(ang),r'$n$='+str(n),fontsize=8,va='center',ha='left')
        a.plot(0,0,'o',color=RED,ms=5);a.plot(0,level*level/R,'o',color=BLUE,ms=6);a.set_xlim(-1.18,1.35);a.set_ylim(-1.12,1.16)
        # Discrete state animation, not an electron orbit or interpolated energy.
        if self.phase>0 and p.mode!=2:
            tw=np.linspace(0,1,100)
            if p.mode==0 and self.phase>=.5:
                s=(self.phase-.5)*2;xx=.1+.75*s+.35*tw;yy=.09*np.sin(2*PI*3*tw)+.35;a.plot(xx,yy,color=wavecolor(w),lw=1.6)
            elif p.mode==1 and (self.phase<.5 or not ok):
                s=min(1.,self.phase*2);xx=-1.25+.8*s+.35*tw;yy=.09*np.sin(2*PI*3*tw)+.35;a.plot(xx,yy,color=wavecolor(w),lw=1.6,alpha=1 if ok else .45)
        for ax,vis in ((self.axS,False),(self.axV,True)):
            self.axes(ax,r'$\lambda_0$ / nm','');ax.set_title('Sichtbarer Bereich' if vis else 'Linienspektrum (logarithmisch)',loc='left',fontsize=10,color=NAVY);ax.set_yticks([]);ax.set_ylim(0,1.18)
            if vis:ax.set_xlim(380,750)
            else:
                ax.set_xscale('log');ax.set_xlim(85,1.4e5);ax.xaxis.set_major_formatter(FuncFormatter(lambda v,_:mathnum(v,1)));ax.axvspan(380,750,color='#e8f0f7',alpha=.6)
            for lo,hi,dd,ff,ww in lines(p.series):
                if vis and not 380<=ww<=750:continue
                col=wavecolor(ww) if 380<=ww<=750 else SCOLS[lo-1]
                ax.vlines(ww,0,.8,color=col,lw=1.2)
            if (not vis or 380<=w<=750):ax.vlines(w,0,1.03,color=wavecolor(w) if 380<=w<=750 else SCOLS[p.lower-1],lw=3);ax.annotate(r'$\lambda$='+mathnum(w,2)+' nm',xy=(w,1),xytext=(0,3),textcoords='offset points',ha='center',fontsize=8,color=NAVY,clip_on=True)
        self.readout.set(r'$\Delta E$ = '+mathnum(d,4)+' eV  |  '+r'$f$ = '+mathnum(f/1e12,2)+' THz  |  '+r'$\lambda_0$ = '+mathnum(w,2)+' nm')
        self.balance.set(r'$E_\mathrm{unten}$ = '+mathnum(float(energy(p.lower)),4)+' eV\n'+r'$E_\mathrm{oben}$ = '+mathnum(float(energy(p.upper)),4)+' eV\n'+r'$\Delta E$ = '+mathnum(d,4)+' eV\n'+(('Photon abgegeben: ' if done else 'Photon beim Übergang: ')+mathnum(d,4)+' eV' if p.mode==0 else (('Photon absorbiert: ' if done else 'Photon passend: ')+mathnum(d,4)+' eV' if ok else 'Photon nicht resonant.') if p.mode==1 else ('Restenergie: '+mathnum(rest,3)+' eV' if ok else 'Energie nicht ausreichend.'))+'\n'+r'$n_\mathrm{aktuell}$ = '+str(level))
        self.guide.set(('Start: oben; nach „Start“ fällt das Atom ins untere Niveau und sendet ein Photon aus.' if p.mode==0 else 'Start: unten. Wähle die Energie des Photons; bei Resonanz wird es absorbiert.' if p.mode==1 else 'Start: unten. Wähle die Stoßenergie; oberhalb der Schwelle bleibt dem Stoßelektron Restenergie.') if self.phase<.5 else ('Beobachte: '+('Photon abgegeben.' if p.mode==0 else 'Photon aufgenommen.' if p.mode==1 and ok else 'Stoß regt Atom an.' if ok else 'Kein Niveauwechsel.')+' Wähle im Spektrum eine andere Linie.'))
        self.note.set('Spektrallinie anklicken: Niveaus ändern sich. Keine Intensitäten.\nUV/IR schematisch; Bohr-Bild: keine reale Elektronenbahn.')
        self.status.set(('Übergang energetisch möglich.' if ok else 'Kein Übergang in das gewählte Niveau.')+(' Ideale Resonanz (Eingaberundung); keine Linienbreite.' if p.mode==1 else ' Nur ausgewählter gebundener Übergang; keine Ionisation.' if p.mode==2 else ' Emissionsphoton trägt die Übergangsenergie.'))
        self.g.draw_idle()
    def tick(self):
        if self.closed:return
        if self.running:
            now=time.monotonic();self.phase=min(1.,self.phase+min(now-self.last,.25)/1.8);self.last=now
            if self.phase>=1:self.running=False;self.sync()
            self.draw()
        self.after_id=self.root.after(180,self.tick)
    def close(self):
        self.closed=True
        if self.after_id is not None:self.root.after_cancel(self.after_id)
        self.root.destroy()
class ModelTests(unittest.TestCase):
    def test_energy(self):self.assertAlmostEqual(float(energy(1)),-13.5983,3);self.assertAlmostEqual(float(energy(2)),float(energy(1))/4,12)
    def test_balmer(self):self.assertAlmostEqual(transition(2,3)[2],656.47,1);self.assertAlmostEqual(transition(2,4)[2],486.27,1)
    def test_lyman(self):self.assertAlmostEqual(transition(1,2)[2],121.568,2)
    def test_series(self):self.assertEqual(len(lines()),45);self.assertEqual(len(lines(2)),8)
    def test_outcome(self):
        q=replace(Params(),mode=1,incoming=transition(2,3)[0]);self.assertTrue(outcome(q)[0]);self.assertFalse(outcome(replace(q,incoming=1))[0]);self.assertTrue(outcome(replace(q,mode=2,incoming=3))[0])
def main():
    if '--test' in sys.argv:unittest.main(argv=[sys.argv[0]],verbosity=2)
    else:
        import tkinter as tk
        root=tk.Tk();App(root);root.mainloop()
if __name__=='__main__':main()
