#!/usr/bin/env python3
"""QM13 – unendlich hoher Potentialtopf.
Eigenständig Python 3, Tkinter, NumPy, Matplotlib. Normierte Zustände eines Elektrons.
"""
import math,time
import numpy as np
import matplotlib
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter,MaxNLocator,LogLocator
matplotlib.rcParams.update({"font.family":"DejaVu Sans","mathtext.fontset":"dejavusans","font.size":10,
                            "axes.titlesize":11,"axes.labelsize":10,"figure.dpi":100})
H=6.62607015e-34;ME=9.1093837139e-31;E_CHARGE=1.602176634e-19
NAVY="#16384d";INK="#253946";BLUE="#246da3";RED="#c83d42";GREEN="#21815e";GOLD="#bb751b";GRAY="#6e8492"
LIGHT="#f1f6fa";BG="#e8eff4";GRID="#d9e3eb"
DEFAULT={"L":.5,"n1":1.,"n2":2.,"p":50.,"phase":0.,"lo":25.,"hi":75.,"pos":0.,"speed":1.}
SPEC=(("L","Topfbreite","L","nm",.1,5,.05),("n1","Zustand","n₁","",1,8,1),("n2","Zweiter Zustand","n₂","",1,8,1),("p","Gewicht 2","","%",0,100,1),("phase","Relative Phase","φ","°",-180,180,5),("lo","Intervall von","","% L",0,100,1),("hi","Intervall bis","","% L",0,100,1),("pos","Zeitfortschritt","","%",0,200,1),("speed","Tempo","","×",.25,2,.25))
MODES=("Eigenzustand","Superposition")
def fmt(v,n=3):
    if not math.isfinite(float(v)):return "–"
    if abs(v)<5e-14:v=0.
    raw=f"{v:.{n}f}"
    return (raw.rstrip("0").rstrip(".") if n else raw).replace(".",",") or "0"
def mt(v,n=3):return fmt(v,n).replace(",",r"{,}")
def sci(v,n=3):
    if not math.isfinite(v):return r"\mathrm{undefiniert}"
    if v==0:return "0"
    e=math.floor(math.log10(abs(v)))
    return mt(v,n) if -2<=e<=3 else mt(v/10**e,n)+r"\cdot10^{"+str(e)+"}"

def energy(n,L):return H*H*np.asarray(n,float)**2/(8*ME*(L*1e-9)**2)/E_CHARGE
def eigen(x,L,n):
    x=np.asarray(x,float);return np.where((x>0)&(x<L),math.sqrt(2/L)*np.sin(n*np.pi*x/L),0.)
def period(L,n1,n2=None):
    e=energy(n1,L) if n2 is None else abs(energy(n2,L)-energy(n1,L))
    return H/(E_CHARGE*e)
def wave(x,L,n1,n2,p,phase,cycles,sp):
    t=cycles*period(L,n1,n2 if sp else None);a=eigen(x,L,n1)*np.exp(-2j*np.pi*energy(n1,L)*E_CHARGE*t/H)
    if not sp:return a
    b=eigen(x,L,n2)*np.exp(1j*math.radians(phase)-2j*np.pi*energy(n2,L)*E_CHARGE*t/H)
    return math.sqrt(1-p)*a+math.sqrt(p)*b
def overlap_integral(n,m,u,v):
    if n==m:return (v-u)-(math.sin(2*n*np.pi*v)-math.sin(2*n*np.pi*u))/(2*n*np.pi)
    def term(k):return (math.sin(k*np.pi*v)-math.sin(k*np.pi*u))/(k*np.pi)
    return term(n-m)-term(n+m)
def interval_probability(L,n1,n2,p,phase,cycles,sp,u,v):
    if not sp:return overlap_integral(n1,n1,u,v)
    rel=math.radians(phase)-2*np.pi*np.sign(n2*n2-n1*n1)*cycles
    return float(np.clip((1-p)*overlap_integral(n1,n1,u,v)+p*overlap_integral(n2,n2,u,v)+2*math.sqrt(p*(1-p))*math.cos(rel)*overlap_integral(n1,n2,u,v),0,1))
class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.tk,self.ttk,self.root=tk,ttk,root
        root.title("13 – Unendlich hoher Potentialtopf");root.geometry("1280x800");root.minsize(910,650)
        root.configure(bg=BG);root.option_add("*Font","{DejaVu Sans} 10")
        st=ttk.Style(root);st.theme_use("clam")
        for cl in ("TFrame","TLabel","TCheckbutton","TRadiobutton"):st.configure(cl,background=LIGHT,foreground=INK)
        st.configure("Horizontal.TScale",background=BLUE,troughcolor="#d6e5ee",sliderlength=19)
        st.configure("TButton",padding=(5,3));st.configure("Primary.TButton",background=BLUE,foreground="white")
        head=tk.Frame(root,bg=NAVY,padx=12,pady=5);head.pack(fill="x")
        tk.Label(head,text="Physik-Simulationen",bg=NAVY,fg="#d2e3ef",font=("DejaVu Sans",9)).pack(anchor="w")
        tk.Label(head,text="13 – Unendlich hoher Potentialtopf",bg=NAVY,fg="white",font=("DejaVu Sans",15,"bold")).pack(anchor="w")
        tk.Label(head,text="Kursstufe JG1/JG2 · Quantenphysik · Normierte Zustände eines Elektrons",bg=NAVY,fg="#d2e3ef",font=("DejaVu Sans",9)).pack(anchor="w")
        body=ttk.Frame(root,padding=6);body.pack(fill="both",expand=True);body.grid_rowconfigure(0,weight=1);body.grid_columnconfigure(1,weight=1)
        self.left=ttk.Frame(body,padding=4,width=260);self.left.grid(row=0,column=0,sticky="nsew");self.left.pack_propagate(False)
        self.fig=Figure(figsize=(8,6),facecolor="white",layout="constrained")

        gs=self.fig.add_gridspec(2,2,width_ratios=[1.45,1]);self.wax=self.fig.add_subplot(gs[0,0]);self.dax=self.fig.add_subplot(gs[1,0]);self.eax=self.fig.add_subplot(gs[:,1])
        self.canvas=FigureCanvasTkAgg(self.fig,master=body);self.canvas.get_tk_widget().grid(row=0,column=1,sticky="nsew",padx=(6,0))
        self.canvas.get_tk_widget().bind("<Configure>",lambda e:root.after_idle(self.resize),add="+")
        self.p=dict(DEFAULT);self.pending=None;self.syncing=False;self.running=False;self.cycles=0.;self.level_clock=0.;self.last=time.monotonic()
        self.mode=tk.StringVar(value=MODES[0]);self.show_im=tk.BooleanVar(value=False);self.time_mode=tk.BooleanVar(value=False);self.msg=tk.StringVar(value="");self.values={};self.fields={};self.sliders={};self.entries={};self.row_frames={}
        self.mode_box=ttk.Combobox(self.left,textvariable=self.mode,values=MODES,state="readonly");self.mode_box.pack(fill="x");self.mode_box.bind("<<ComboboxSelected>>",lambda e:self.option())
        self.im_check=ttk.Checkbutton(self.left,text="Imaginärteil anzeigen",variable=self.show_im,command=self.request_draw);self.im_check.pack(anchor="w")
        self.time_check=ttk.Checkbutton(self.left,text="Eigenzustand: Zeitverlauf",variable=self.time_mode,command=self.option);self.time_check.pack(anchor="w")
        for spec in SPEC:self.add_row(*spec)
        row=ttk.Frame(self.left);row.pack(fill="x",pady=(4,0));self.play=ttk.Button(row,text="Start",command=self.toggle,width=6,style="Primary.TButton");self.play.pack(side="left",expand=True,fill="x",padx=1)
        self.rewind_btn=ttk.Button(row,text="Anfang",command=self.rewind,width=6);self.rewind_btn.pack(side="left",expand=True,fill="x",padx=1)
        self.reset_btn=ttk.Button(row,text="Startwerte",command=self.reset,width=10);self.reset_btn.pack(side="left",expand=True,fill="x",padx=1)
        self.msg_label=ttk.Label(self.left,textvariable=self.msg,foreground=RED,wraplength=246,font=("DejaVu Sans",9))
        self.read=tk.StringVar();self.read_label=ttk.Label(self.left,textvariable=self.read,wraplength=246,justify="left",foreground=INK,font=("DejaVu Sans",9))
        self.read_label.pack(anchor="w",pady=(2,0));self.msg.trace_add("write",self.message_changed)
        self.option();self.draw();root.after(90,self.timer);root.protocol("WM_DELETE_WINDOW",root.destroy)
    def message_changed(self,*args):
        if self.msg.get():self.msg_label.pack(anchor="w",before=self.read_label)
        else:self.msg_label.pack_forget()
    def resize(self):
        w=self.canvas.get_tk_widget();ww,hh=w.winfo_width(),w.winfo_height()
        if ww>30 and hh>30 and (abs(self.fig.bbox.width-ww)>1 or abs(self.fig.bbox.height-hh)>1):
            self.fig.set_size_inches(ww/self.fig.dpi,hh/self.fig.dpi,forward=False);self.canvas.draw_idle()
    def add_row(self,key,description,symbol,unit,lo,hi,step):
        ttk,tk=self.ttk,self.tk
        f=ttk.Frame(self.left);self.row_frames[key]=f;f.pack(fill="x",pady=(0,0));row=ttk.Frame(f);row.pack(fill="x")
        ttk.Label(row,text=description).pack(side="left")
        if symbol:tk.Label(row,text="  "+symbol,font=("DejaVu Sans",10,"italic"),bg=LIGHT,fg=INK).pack(side="left")
        if unit:ttk.Label(row,text=" / "+unit).pack(side="left")
        r=ttk.Frame(f);r.pack(fill="x");v=self.p[key]
        dv=tk.DoubleVar(value=v);sv=tk.StringVar(value=fmt(v));self.values[key]=dv;self.fields[key]=sv
        slider=ttk.Scale(r,from_=lo,to=hi,variable=dv,command=lambda raw:self.slide(key,float(raw),lo,hi,step));slider.pack(side="left",fill="x",expand=True,padx=(0,5));self.sliders[key]=slider
        e=ttk.Entry(r,width=7,justify="right",textvariable=sv);e.pack(side="left");self.entries[key]=e;e.bind("<Return>",lambda ev:self.entry(key,lo,hi));e.bind("<FocusOut>",lambda ev:self.entry(key,lo,hi))
    def slide(self,k,v,lo,hi,s):
        if not self.syncing:self.change(k,min(hi,max(lo,lo+round((v-lo)/s)*s)))
    def entry(self,k,lo,hi):
        try:
            v=float(self.fields[k].get().replace(",","."))
            if not math.isfinite(v):raise ValueError()
        except ValueError:
            self.fields[k].set(fmt(self.values[k].get()));self.msg.set("Ungültige Eingabe.");return
        self.change(k,min(hi,max(lo,v)))
    def sync(self,k,v):
        self.syncing=True;self.values[k].set(v);self.fields[k].set(fmt(v));self.syncing=False

    def change(self,k,v):
        self.msg.set("")
        if k in ("n1","n2"):
            v=float(round(v));other="n2" if k=="n1" else "n1"
            if v==self.p[other]:
                alt=v+1 if v<8 else v-1;self.p[other]=alt;self.sync(other,alt)
        if k=="lo":v=min(v,self.p["hi"])
        if k=="hi":v=max(v,self.p["lo"])
        self.p[k]=v;self.sync(k,v)
        if k=="pos":self.pause();self.cycles=v/100.
        elif k in ("L","n1","n2","p","phase"):self.zero_time()
        self.request_draw()
    def scan(self):
        return self.mode.get()==MODES[0] and not self.time_mode.get()
    def option(self):
        sp=self.mode.get()==MODES[1]
        self.time_check.configure(state="disabled" if sp else "normal")
        if sp:self.time_check.pack_forget()
        else:self.time_check.pack(anchor="w",before=self.row_frames["L"])
        for w in (self.sliders["pos"],self.entries["pos"]):w.configure(state="disabled" if self.scan() else "normal")
        for k in ("n2","p","phase"):
            state="normal" if sp else "disabled";self.sliders[k].configure(state=state);self.entries[k].configure(state=state)
        self.zero_time()
    def pause(self):
        self.running=False;self.play.config(text="Start")
    def select_level(self,n):
        n=float(n);self.p["n1"]=n;self.sync("n1",n)
        if self.p["n2"]==n:
            alt=n+1 if n<8 else n-1;self.p["n2"]=alt;self.sync("n2",alt)
    def zero_time(self):
        self.pause();self.cycles=0.;self.level_clock=0.;self.p["pos"]=0.;self.sync("pos",0.);self.request_draw()
    def rewind(self):
        if self.scan():self.select_level(1)
        self.zero_time()
    def toggle(self):
        if not self.running:
            if self.scan() and self.p["n1"]>=8:self.rewind()
            elif not self.scan() and self.cycles>=2:self.rewind()
        self.running=not self.running;self.last=time.monotonic();self.play.config(text="Pause" if self.running else "Start");self.request_draw()
    def reset(self):
        self.p=dict(DEFAULT)
        for k,v in self.p.items():self.sync(k,v)
        self.mode.set(MODES[0]);self.show_im.set(False);self.time_mode.set(False);self.msg.set("");self.option()
    def request_draw(self):
        if self.pending is None:self.pending=self.root.after_idle(self.draw)
    def timer(self):
        now=time.monotonic()
        if self.running:
            if self.scan():
                # At tempo 1, each discrete eigenstate remains visible for about 1.4 s.
                self.level_clock+=(now-self.last)*self.p["speed"]/1.4
                if self.level_clock>=1:
                    self.level_clock=0.
                    if self.p["n1"]>=8:self.pause()
                    else:self.select_level(int(self.p["n1"])+1)
                    self.request_draw()
            else:
                self.cycles=min(2.,self.cycles+(now-self.last)*self.p["speed"]/4)
                self.p["pos"]=100*self.cycles;self.sync("pos",self.p["pos"])
                if self.cycles>=2:self.pause()
                if self.pending is not None:self.root.after_cancel(self.pending);self.pending=None
                self.draw(immediate=True)
        self.last=now;self.root.after(90,self.timer)
    def common(self,ax,xlabel=None,ylabel=None):
        ax.clear();ax.set_facecolor("white");ax.tick_params(colors=INK,labelsize=9)
        for s in ax.spines.values():s.set_color(GRID)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v,p:fmt(v,2)));ax.yaxis.set_major_formatter(FuncFormatter(lambda v,p:fmt(v,2)))
        ax.xaxis.set_major_locator(MaxNLocator(7));ax.yaxis.set_major_locator(MaxNLocator(5))
        if xlabel:ax.set_xlabel(xlabel,color=INK)
        if ylabel:ax.set_ylabel(ylabel,color=INK)
        ax.grid(color=GRID,alpha=.7)
    def draw(self,immediate=False):
        self.pending=None
        L,n1,n2,p,phase,lo,hi=(self.p[k] for k in ("L","n1","n2","p","phase","lo","hi"));n1,n2=int(n1),int(n2);sp=self.mode.get()==MODES[1];p=p/100
        x=np.linspace(0,L,1000);z=wave(x,L,n1,n2,p,phase,self.cycles,sp);density=np.abs(z)**2
        scale=math.sqrt(2/L)*(math.sqrt(1-p)+math.sqrt(p)) if sp else math.sqrt(2/L)
        ax=self.wax;self.common(ax,r"$x\,/\,\mathrm{nm}$",r"$\psi\,/\,\mathrm{nm^{-1/2}}$")
        ax.axhline(0,color=GRID);ax.axvline(0,color=INK,lw=2);ax.axvline(L,color=INK,lw=2)
        ax.plot(x,z.real,c=BLUE,lw=2,label="Realteil")
        if self.show_im.get():ax.plot(x,z.imag,c=RED,ls="--",lw=1.7,label="Imaginärteil")
        ax.set(xlim=(-.035*L,1.035*L),ylim=(-scale*1.12,scale*1.12));ax.set_title("Normierte Wellenfunktion (keine Bahn)",fontsize=10,color=INK);ax.legend(loc="upper right",fontsize=8)
        ax=self.dax;self.common(ax,r"$x\,/\,\mathrm{nm}$",r"$|\psi|^2\,/\,\mathrm{nm^{-1}}$")
        ax.axvline(0,color=INK,lw=2);ax.axvline(L,color=INK,lw=2)
        ax.plot(x,density,c=GREEN,lw=2);mask=(x>=lo*L/100)&(x<=hi*L/100);ax.fill_between(x,0,density,where=mask,color=GOLD,alpha=.4)
        ax.axvline(lo*L/100,c=GOLD,ls=":");ax.axvline(hi*L/100,c=GOLD,ls=":")
        prob=interval_probability(L,n1,n2,p,phase,self.cycles,sp,lo/100,hi/100)
        ax.set(xlim=(-.035*L,1.035*L),ylim=(0,scale**2*1.12));ax.set_title(f"Ortsdichte · Intervall: {fmt(prob*100,2)} % · Norm 1",fontsize=10,color=INK)
        ax=self.eax;self.common(ax,ylabel=r"$E\,/\,\mathrm{eV}$");ax.set_xticks([]);levels=np.arange(1,9);en=energy(levels,L);top=float(en[-1])*1.15
        ax.set(xlim=(0,1),ylim=(0,top));ax.set_title("Diskrete Energieeigenwerte",fontsize=10,color=INK)
        ax.axvline(.08,color=INK,lw=2);ax.axvline(.92,color=INK,lw=2);ax.plot([.08,.92],[0,0],c=INK,lw=2)
        for n,e in zip(levels,en):
            selected=n==n1 or sp and n==n2;col=BLUE if n==n1 else RED if sp and n==n2 else GRAY
            ax.plot([.13,.68],[e,e],c=col,lw=2.5 if selected else 1);ax.text(.72,e,rf"$n={n}$",color=col,va="center",fontsize=9)
        ax.text(.5,top*.985,"Unendlich hohe Wände",ha="center",va="top",color=INK,fontsize=9)
        t=self.cycles*period(L,n1,n2 if sp else None);E1=float(energy(n1,L));E2=float(energy(n2,L));expected=(1-p)*E1+p*E2 if sp else E1
        e=0 if t==0 else math.floor(math.log10(t));ts="0" if t==0 else fmt(t/10**e)+" · 10"+str(e).translate(str.maketrans("0123456789-","⁰¹²³⁴⁵⁶⁷⁸⁹⁻"))
        self.read.set((f"Eigenwertreihe: {n1} von 8" if self.scan() else f"t = {ts} s")+f"\nE(n={n1}) = {fmt(E1,3)} eV" +(f"\nE(n={n2}) = {fmt(E2,3)} eV\nE-Messung: {fmt((1-p)*100,1)} % / {fmt(p*100,1)} %" if sp else " (100 %)")+f"\n⟨E⟩ = {fmt(expected,3)} eV")
        if immediate:self.canvas.draw()
        else:self.canvas.draw_idle()
if __name__=="__main__":
    import tkinter as tk
    root=tk.Tk();app=App(root);root.mainloop()
