#!/usr/bin/env python3
"""18 – Qubit, Schrödingers Katze (symbolisch) und Quantengatter.
Ideale ein-/zwei-Qubit-Zustände; Dichtematrix und Born-Regel.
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
X=np.array([[0,1],[1,0]],complex);Y=np.array([[0,-1j],[1j,0]],complex);Z=np.diag([1.,-1.]).astype(complex);I=np.eye(2,dtype=complex);H=np.array([[1,1],[1,-1]],complex)/math.sqrt(2);S=np.diag([1,1j]).astype(complex);CNOT=np.array([[1,0,0,0],[0,1,0,0],[0,0,0,1],[0,0,1,0]],complex)
GATES={"X":X,"Z":Z,"H":H,"S":S}
def fmt(v,n=3):
    v=float(v)
    if abs(v)<.5*10**(-n):v=0.
    return (f"{v:.{n}f}".rstrip("0").rstrip(".") if n else f"{v:.0f}").replace(".",",").replace("-","−")
def cfmt(z):
    a,b=z.real,z.imag
    if abs(b)<.0005:return fmt(a)
    if abs(a)<.0005:return fmt(b)+" i"
    return fmt(a)+(" + " if b>=0 else " − ")+fmt(abs(b))+" i"
def state_vector(theta,phi,gamma):
    a,b,g=np.deg2rad([theta,phi,gamma]);return np.exp(1j*g)*np.array([np.cos(a/2),np.exp(1j*b)*np.sin(a/2)],complex)
def prepare(theta,phi,gamma,mix=False,two=False):
    v=state_vector(theta,phi,gamma)
    if two:v=np.kron(v,[1.,0.])
    rho=np.outer(v,v.conj())
    return (np.diag(np.diag(rho)),None) if mix else (rho,v)
def gate_matrix(name,target=0,two=False):
    if name=="CNOT":
        if not two:raise ValueError("CNOT benötigt zwei Qubits")
        return CNOT
    U=GATES[name]
    return (np.kron(U,I) if target==0 else np.kron(I,U)) if two else U
def evolve(rho,v,U):
    return U@rho@U.conj().T,None if v is None else U@v
def basis_transform(dim,basis):
    if basis=="Z":return np.eye(dim, dtype=complex)
    return H if dim==2 else np.kron(H,H)
def probabilities(rho,basis):
    U=basis_transform(len(rho),basis);p=np.clip(np.real(np.diag(U@rho@U.conj().T)),0,1);return p/p.sum()
def reduced(rho):
    return rho if len(rho)==2 else np.trace(rho.reshape(2,2,2,2),axis1=1,axis2=3)
def bloch(rho):
    r=reduced(rho);return np.real([np.trace(r@X),np.trace(r@Y),np.trace(r@Z)])
def project_measurement(rho,basis,k):
    U=basis_transform(len(rho),basis);v=U.conj().T[:,k].copy();return np.outer(v,v.conj()),v
def bell():
    rho,v=prepare(0,0,0,two=True)
    for U in [gate_matrix("H",0,True),CNOT]:rho,v=evolve(rho,v,U)
    return rho,v
def correlated():return np.diag([.5,0,0,.5]).astype(complex),None
LESSONS=(
    ("1 · Superposition und Messbasis", "one",90,0,False,"Z"),
    ("2 · Gemisch statt Superposition","one",90,0,True,"Z"),
    ("3 · Hadamard zweimal (H → H)","one",0,0,False,"Z"),
    ("4 · Relative Phase mit Z-Gatter","one",90,0,False,"X"),
    ("5 · Verschränktes Paar","bell",0,0,False,"Z"),
    ("6 · Klassisch korreliertes Paar","corr",0,0,True,"Z"),
    ("7 · Katze als Symbol","cat",90,0,False,"Z"),
    ("Freie Erkundung","free",90,0,False,"Z"),
)
SPECS=[("theta",r"$\theta$ / °",0,180,1,90),("phi",r"$\varphi$ / °",0,360,1,0),("gamma",r"$\gamma$ / °",0,360,1,0),("rate","Messungen / s",1,100,1,20)]
class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.root=root;self.tk=tk;self.ttk=ttk;setup_math_typography(root);root.title("18 – Qubit und Quantengatter");root.geometry("1326x722");root.minsize(1000,690);root.configure(bg=BG)
        sty=ttk.Style(root);sty.theme_use("clam");sty.configure(".",font=(UI_FONT,10),foreground=INK)
        for k in ("TFrame","TLabel","TLabelframe","TRadiobutton","TCheckbutton"):sty.configure(k,background=BG)
        sty.configure("TLabelframe.Label",font=(UI_FONT,12,"bold"),foreground=NAVY,background=BG);sty.configure("Sub.TLabel",font=(UI_FONT,10),foreground=MUTED)
        ttk.Label(root,text="18 – Qubit und Quantengatter",font=(UI_FONT,19,"bold"),foreground=NAVY).pack(anchor="w",padx=12,pady=(5,0))
        self.sub=tk.StringVar();ttk.Label(root,textvariable=self.sub,style="Sub.TLabel").pack(anchor="w",padx=12,pady=(0,5))
        self.status=tk.StringVar();self.status_label=ttk.Label(root,textvariable=self.status,foreground=NAVY,justify="left",wraplength=950);self.status_label.pack(fill="x",padx=12,pady=(0,5))
        root.bind("<Configure>",lambda e:self.status_label.configure(wraplength=max(640,e.width-20)) if e.widget is root else None,add="+")
        body=ttk.Frame(root);body.pack(fill="both",expand=True,padx=7,pady=2);left=ttk.Frame(body,width=340);left.pack(side="left",fill="y",padx=(0,7));left.pack_propagate(False)
        learn=ttk.Frame(left);learn.pack(fill="x",pady=(0,2));self.lesson=tk.StringVar(value=LESSONS[0][0]);self.lesson_box=ttk.Combobox(learn,textvariable=self.lesson,values=[x[0] for x in LESSONS],state="readonly");self.lesson_box.pack(fill="x");self.lesson_box.bind("<<ComboboxSelected>>",lambda e:self.choose_lesson())
        m=ttk.LabelFrame(left,text="System",padding=3);m.pack(fill="x");self.mode=tk.StringVar(value="one");self.rad={}
        for k,t in [("one","1 Qubit"),("cat","Katze (Symbol)"),("two","2 Qubits")]:
            w=ttk.Radiobutton(m,text=t,variable=self.mode,value=k,command=self.change_mode);w.pack(side="left",expand=True);self.rad[k]=w
        par=ttk.LabelFrame(left,text="Präparation (Qubit 1)",padding=3);par.pack(fill="x");par.columnconfigure(1,weight=1)
        self.p={z[0]:z[-1] for z in SPECS};self.vars={};self.scales={};self.entries={};self.spec={z[0]:z for z in SPECS};self.busy=True
        for i,z in enumerate(SPECS[:3]):self.row(par,i,z)
        self.mix=tk.BooleanVar(value=False);self.mixcheck=ttk.Checkbutton(par,text="Klassisches Gemisch statt Superposition",variable=self.mix,command=self.reprepare);self.mixcheck.grid(row=3,column=0,columnspan=3,sticky="w")
        MathLabel(par,text=r"$\theta$: Gewicht · $\varphi$: rel. Phase · $\gamma$: global",size=9).grid(row=4,column=0,columnspan=3,sticky="w")
        gates=ttk.LabelFrame(left,text="Quantengatter – Schritt für Schritt",padding=3);gates.pack(fill="x")
        target=ttk.Frame(gates);target.pack(fill="x");self.target=tk.IntVar(value=0);self.targets={}
        for i,t in [(0,"Qubit 1"),(1,"Qubit 2")]:
            w=ttk.Radiobutton(target,text=t,variable=self.target,value=i);w.pack(side="left",expand=True);self.targets[i]=w
        gbar=ttk.Frame(gates);gbar.pack(fill="x");self.gbuttons={}
        for i,k in enumerate(["X","Z","H","S","CNOT"]):
            w=ttk.Button(gbar,text=k,width=1,command=lambda k=k:self.apply(k));w.grid(row=0,column=i,sticky="ew",padx=1);gbar.columnconfigure(i,weight=1,uniform="g");self.gbuttons[k]=w
        pbar=ttk.Frame(gates);pbar.pack(fill="x");self.presets={}
        for i,(tag,t,cmd) in enumerate([("initial","Präparieren",self.reprepare),("bell","Bell-Zustand",self.set_bell),("mix","Klass. Paar",self.set_corr)]):
            w=ttk.Button(pbar,text=t,width=1,command=cmd);w.grid(row=0,column=i,sticky="ew",padx=1,pady=2);pbar.columnconfigure(i,weight=1,uniform="p");self.presets[tag]=w
        meas=ttk.LabelFrame(left,text="Messung: identische Kopien",padding=3);meas.pack(fill="x")
        row=ttk.Frame(meas);row.pack(fill="x");self.basis=tk.StringVar(value="Z");self.br={}
        for k,t in [("Z","Z-Basis"),("X","X-Basis")]:
            w=ttk.Radiobutton(row,text=t,variable=self.basis,value=k,command=self.clear_counts);w.pack(side="left",expand=True);self.br[k]=w
        bbar=ttk.Frame(meas);bbar.pack(fill="x");self.buttons={}
        for i,(tag,t,cmd) in enumerate([("play","Start",self.play),("one","1 Messung",lambda:self.sample(1)),("many","100 Mess.",lambda:self.sample(100)),("clear","Zähler null",self.clear_counts),("project","Kollaps",self.project_once),("reset","Startwerte",self.reset)]):
            w=ttk.Button(bbar,text=t,width=1,command=cmd);w.grid(row=i//3,column=i%3,sticky="ew",padx=1,pady=1);bbar.columnconfigure(i%3,weight=1,uniform="b");self.buttons[tag]=w
        rate=ttk.Frame(meas);rate.pack(fill="x");rate.columnconfigure(1,weight=1);self.row(rate,0,SPECS[-1])
        self.read=tk.StringVar();MathLabel(meas,textvariable=self.read,size=9).pack(anchor="w")
        self.fig=Figure(figsize=(8,6),dpi=100,facecolor="white");self.fig.subplots_adjust(left=.12,right=.97,top=.93,bottom=.115,wspace=.31,hspace=.46)
        gs=self.fig.add_gridspec(2,2);self.ax0=self.fig.add_subplot(gs[0,0]);self.ax1=self.fig.add_subplot(gs[0,1]);self.ax2=self.fig.add_subplot(gs[1,0]);self.ax3=self.fig.add_subplot(gs[1,1]);self.canvas=FigureCanvasTkAgg(self.fig,master=body);self.canvas.get_tk_widget().pack(fill="both",expand=True)
        self.rng=np.random.default_rng();self.running=False;self.job=None;self.acc=0.;self.busy=False;self.steps=[];self.last_result=None;self.sync();self.change_mode();root.protocol("WM_DELETE_WINDOW",self.close)
    def choose_lesson(self):
        _,mode,theta,phi,mix,basis=next(x for x in LESSONS if x[0]==self.lesson.get())
        if mode=="free":self.guide();return
        self.stop();self.p.update(theta=theta,phi=phi,gamma=0);self.mix.set(mix);self.basis.set(basis);self.mode.set("two" if mode in ("bell","corr") else mode);self.sync();self.change_mode()
        if mode=="bell":self.set_bell()
        if mode=="corr":self.set_corr()
        self.guide()
    def guide(self,prefix=""):
        l=self.lesson.get();idx=next((i for i,x in enumerate(LESSONS) if x[0]==l),0)
        tips=[
            "Klicke 100 Mess. in Z (0/1 zufällig), dann X (+/−): |+⟩ ergibt dort sicher +. Vergleiche Lernschritt 2.",
            "Z- und X-Basis vergleichen: ein 50:50-Gemisch bleibt in beiden zufällig, obwohl es in Z wie |+⟩ aussieht.",
            "Start in |0⟩. Klicke H: in Z 50:50, in X sicher +. Klicke erneut H: zurück zu |0⟩.",
            "Klicke Z: |+⟩ wird |−⟩, X-Messung liefert nun sicher −. Die globale Phase γ ändert keine Häufigkeiten.",
            "Bell-Paar: in Z nur 00/11 und in X nur ++/−−. Vergleiche mit Lernschritt 6; Qubit 1 allein ist zufällig.",
            "Klassisch korreliert: in Z nur 00/11, in X alle vier Ergebnisse. Keine Verschränkung.",
            "A und B symbolisieren zwei Alternativen. Gemisch und Superposition lassen sich in der X-Basis unterscheiden.",
            ("Bell-Zustand und klassisches Paar vergleichen: Z/X-Vorhersagen oben rechts, Qubit 1 allein links." if self.two else "Gemisch und Superposition in der X-Basis vergleichen." if self.mode.get()=="cat" else "Wähle die Präparation, wende Gatter an und vergleiche die Vorhersage mit 100 Messungen.")
        ]
        self.status.set((prefix+"  " if prefix else "")+("Lernidee "+str(idx+1)+": " if idx<7 else "Freie Erkundung: ")+tips[idx])
    @property
    def two(self):return self.mode.get()=="two"
    def row(self,parent,i,z):
        k,l,lo,hi,step,d=z;MathLabel(parent,text=l).grid(row=i,column=0,sticky="w")
        v=self.tk.StringVar();self.vars[k]=v;sc=self.ttk.Scale(parent,from_=lo,to=hi,length=100,command=lambda raw,k=k:self.slider(k,raw));sc.grid(row=i,column=1,sticky="ew",padx=3);self.scales[k]=sc
        e=self.ttk.Entry(parent,width=8,justify="right",textvariable=v);e.grid(row=i,column=2);self.entries[k]=e;e.bind("<Return>",lambda ev,k=k:self.commit(k));e.bind("<FocusOut>",lambda ev,k=k:self.commit(k))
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
        if math.isclose(v,self.p[k],rel_tol=0,abs_tol=1e-10):self.sync();return
        self.p[k]=v;self.sync()
        if k!="rate":self.reprepare()
    def change_mode(self):
        expected=next((x[1] for x in LESSONS if x[0]==self.lesson.get()),"free")
        if expected in ("bell","corr"):expected="two"
        if expected!=self.mode.get() and expected!="free":self.lesson.set(LESSONS[-1][0])
        self.target.set(0)
        for w in [self.targets[1],self.gbuttons["CNOT"],self.presets["bell"],self.presets["mix"]]:w.state(["!disabled"] if self.two else ["disabled"])
        self.sub.set("Kursstufe JG1/JG2 · Schrödingers Katze nur symbolisch: zwei Basiszustände A und B, keine reale Versuchsdarstellung" if self.mode.get()=="cat" else "Kursstufe JG1/JG2 · Ein Qubit: Messung in Z ergibt 0/1, in X +/−. Wähle oben ein Lernbeispiel.")
        self.reprepare()
    def reprepare(self):
        self.stop();self.rho,self.v=prepare(self.p["theta"],self.p["phi"],self.p["gamma"],self.mix.get(),self.two);self.steps=["Präparation"];self.reset_counts();self.render();self.guide()
    def set_bell(self):
        if not self.two:return
        self.stop();self.lesson.set(LESSONS[4][0]);self.rho,self.v=bell();self.steps=["|00⟩","H (Q1)","CNOT"];self.reset_counts();self.render();self.guide("Bell-Zustand geladen.")
    def set_corr(self):
        if not self.two:return
        self.stop();self.lesson.set(LESSONS[5][0]);self.rho,self.v=correlated();self.steps=["Gemisch: 00/11"];self.reset_counts();self.render();self.guide("Klassisch korreliertes Paar geladen.")
    def apply(self,k):
        if k=="CNOT" and not self.two:return
        self.stop();U=gate_matrix(k,self.target.get(),self.two);self.rho,self.v=evolve(self.rho,self.v,U);self.steps.append(k+(" (Q1)" if self.target.get()==0 else " (Q2)") if self.two and k!="CNOT" else k);self.reset_counts();self.render()
        action={"X":"X: vertauscht 0 und 1.","Z":"Z: ändert das Vorzeichen von |1⟩.","H":"H: wechselt zwischen Z- und X-Basiszuständen.","S":"S: dreht die relative Phase um 90°.","CNOT":"CNOT: Qubit 2 wird bei Qubit 1 = 1 umgekehrt."}
        self.guide(action[k])
    def reset_counts(self):self.counts=np.zeros(len(self.rho),int);self.last_result=None;self.acc=0.
    def clear_counts(self):self.stop();self.reset_counts();self.render();self.guide("Messbasis: "+("Z (0/1)." if self.basis.get()=="Z" else "X (+/−)."))
    def sample(self,n):
        probs=probabilities(self.rho,self.basis.get());z=self.rng.choice(len(probs),size=n,p=probs);self.counts+=np.bincount(z,minlength=len(probs));self.last_result=int(z[-1]);self.render_hist()
    def project_once(self):
        self.stop();prob=probabilities(self.rho,self.basis.get());k=int(self.rng.choice(len(prob),p=prob));label=self.labels(self.basis.get())[k];self.rho,self.v=project_measurement(self.rho,self.basis.get(),k);self.steps.append("Proj. "+label);self.reset_counts();self.guide("Kollaps: Zustand jetzt auf "+label+" projiziert. Präparieren stellt Ausgangszustand wieder her.");self.render()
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
        now=time.monotonic();self.acc+=(now-self.last)*self.p["rate"];self.last=now;n=int(self.acc);self.acc-=n
        if n:self.sample(n)
        self.root.update_idletasks();self.job=self.root.after(70,self.tick)
    def reset(self):
        self.stop();self.p={z[0]:z[-1] for z in SPECS};self.mode.set("one");self.lesson.set(LESSONS[0][0]);self.basis.set("Z");self.mix.set(False);self.sync();self.change_mode()
    def close(self):self.stop();self.root.destroy()
    def labels(self,basis):
        if self.two:return ["00","01","10","11"] if basis=="Z" else ["++","+−","−+","−−"]
        return (["A","B"] if self.mode.get()=="cat" else ["0","1"]) if basis=="Z" else ["+","−"]
    def axes(self,a,title,xlab,ylab):
        a.clear();a.set_title(title,fontsize=11,color=NAVY,pad=7);a.set_xlabel(xlab,fontsize=10);a.set_ylabel(ylab,fontsize=10);a.tick_params(labelsize=9)
        a.yaxis.set_major_locator(MaxNLocator(5));a.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,2)));a.grid(axis="y",color=GRID,linewidth=.7);a.set_axisbelow(True)
    def render(self):
        rho=self.rho;vec=bloch(rho);a=self.ax0;a.clear();a.set_title("Blochkugel – "+("Qubit 1 allein" if self.two else "Zustand"),fontsize=10,color=NAVY,pad=5);a.set_aspect("equal");a.set_xlim(-1.28,1.28);a.set_ylim(-1.39,1.24);a.axis("off")
        # Orthographic projection after fixed viewing rotation, sphere remains circular.
        az=math.radians(35);el=math.radians(20)
        R=np.array([[-math.sin(az),math.cos(az),0],[-math.sin(el)*math.cos(az),-math.sin(el)*math.sin(az),math.cos(el)]])
        def proj(v):return R@v
        tt=np.linspace(0,2*np.pi,181);a.plot(np.cos(tt),np.sin(tt),c=MUTED,lw=1)
        for i in [0,1,2]:
            circle=np.zeros((3,len(tt)));jj=[j for j in range(3) if j!=i];circle[jj[0]]=np.cos(tt);circle[jj[1]]=np.sin(tt);a.plot(*proj(circle),c=GRID,lw=.8,ls="--")
            end=proj(np.eye(3)[i]);a.annotate("",xy=end,xytext=-end,arrowprops={"arrowstyle":"->","color":MUTED,"lw":.8});a.text(*(end*1.14),["+","y","0"][i],fontsize=10,fontstyle="italic",ha="center")
        end=proj(vec);a.annotate("",xy=end,xytext=(0,0),arrowprops={"arrowstyle":"-|>","color":BLUE,"lw":2.5});a.scatter(*end,c=BLUE,s=28,zorder=4)
        a.text(*(proj([0,0,-1])*1.19),"1",fontsize=10,color=MUTED,ha="center")
        a.text(*(proj([-1,0,0])*1.14),"−",fontsize=10,color=MUTED,ha="center")
        a.text(0,-1.29,r"$|\vec r|$ = "+fmt(np.linalg.norm(vec),3)+(" (rein)" if np.linalg.norm(vec)>1-1e-8 else " (gemischt)"),ha="center",fontsize=9)
        a=self.ax1;self.axes(a,"Vorhersage: beide Messbasen","Basiszustand","Wahrscheinlichkeit / %")
        z=100*probabilities(rho,"Z");x=100*probabilities(rho,"X");j=np.arange(len(z));a.bar(j-.18,z,width=.35,color=BLUE,label="Z-Basis");a.bar(j+.18,x,width=.35,color=ORANGE,label="X-Basis")
        a.set_xticks(j,[f"{l} / {m}" for l,m in zip(self.labels("Z"),self.labels("X"))]);a.set_ylim(0,113);a.legend(loc="upper right",fontsize=8)
        a=self.ax2;a.clear();a.set_title("Zustand und Schritte",fontsize=10,color=NAVY,pad=5);a.axis("off")
        if self.v is not None:
            if len(self.v)==2:
                lines=[r"$|\psi\rangle = \alpha|0\rangle+\beta|1\rangle$",r"$\alpha$ = "+cfmt(self.v[0]),r"$\beta$ = "+cfmt(self.v[1]),r"$|\alpha|^2+|\beta|^2$ = "+fmt(np.vdot(self.v,self.v).real)]
                if self.mode.get()=="cat":lines[0]=r"$|\psi\rangle = \alpha|A\rangle+\beta|B\rangle$"
            else:lines=[r"$|\psi\rangle$ in der Z-Basis"]+[f"{s}: {cfmt(v)}" for s,v in zip(self.labels("Z"),self.v)]
        else:lines=["Gemisch: keine gemeinsamen Amplituden",r"$\mathrm{Tr}(\rho)$ = "+fmt(np.trace(rho).real),r"$\mathrm{Tr}(\rho^2)$ = "+fmt(np.trace(rho@rho).real)]
        for i,t in enumerate(lines):a.text(.02,.94-i*.115,t,transform=a.transAxes,fontsize=10,color=INK,va="top")
        a.text(.02,.29,"Schritte (letzte 5):",transform=a.transAxes,fontsize=9,color=MUTED)
        recent=self.steps[-5:];a.text(.02,.18," → ".join(recent[:3]),transform=a.transAxes,fontsize=9,color=NAVY)
        if len(recent)>3:a.text(.02,.07," → ".join(recent[3:]),transform=a.transAxes,fontsize=9,color=NAVY)
        self.render_hist()
    def render_hist(self):
        a=self.ax3;self.axes(a,"Messstatistik: identische Kopien","Ergebnis ("+self.basis.get()+"-Basis)","Relative Häufigkeit / %")
        p=100*probabilities(self.rho,self.basis.get());N=int(self.counts.sum());h=100*self.counts/N if N else np.zeros(len(p));j=np.arange(len(p));a.bar(j-.18,p,width=.35,color="#b8c6d1",label="Theorie");bars=a.bar(j+.18,h,width=.35,color=GREEN,label="Messungen")
        if self.last_result is not None:bars[self.last_result].set_color(RED)
        a.set_xticks(j,self.labels(self.basis.get()));a.set_ylim(0,113);a.legend(loc="upper right",fontsize=8)
        for i,c in enumerate(self.counts):a.text(i+.18,h[i]+2,str(c),ha="center",fontsize=8)
        self.read.set("Messungen: "+str(N)+(" · zuletzt: "+self.labels(self.basis.get())[self.last_result] if self.last_result is not None else "")+"\nReinheit $\\mathrm{Tr}(\\rho^2)$ = "+fmt(np.trace(self.rho@self.rho).real,3))
        self.canvas.draw_idle()
if __name__=="__main__":
    import tkinter as tk
    root=tk.Tk();App(root);root.mainloop()
