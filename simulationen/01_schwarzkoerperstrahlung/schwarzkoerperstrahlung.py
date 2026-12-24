#!/usr/bin/env python3
"""QM01 – Hohlraumstrahlung und Plancksches Strahlungsgesetz.
Eigenständig Python 3, Tkinter, NumPy, Matplotlib. Spektrale Strahldichte.
"""
import math
import numpy as np
import matplotlib
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter,MaxNLocator,LogLocator
matplotlib.rcParams.update({"font.family":"DejaVu Sans","mathtext.fontset":"dejavusans","font.size":10,
                            "axes.titlesize":11,"axes.labelsize":10,"figure.dpi":100})
H=6.62607015e-34;C=299792458.;K=1.380649e-23
SIGMA=2*np.pi**5*K**4/(15*H**3*C**2);X_L=4.965114231744276;X_N=2.821439372122079
WIEN=H*C/(K*X_L);NU_FACTOR=K*X_N/H
NAVY="#16384d";INK="#253946";BLUE="#246da3";RED="#c83d42";GREEN="#21815e";GOLD="#bb751b";GRAY="#6e8492"
LIGHT="#f1f6fa";BG="#e8eff4";GRID="#d9e3eb"
DEFAULT={"T":3000.,"T2":5800.}
SPEC=(("T","Temperatur (blau)","T₁","K",300,10000,50),("T2","Temperatur (rot)","T₂","K",300,10000,50))
MODES=("Wellenlänge","Frequenz")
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
def inv_expm1(x):
    x=np.asarray(x,float);return np.exp(-x)/(-np.expm1(-x))
def planck_l(lam,T):
    lam=np.asarray(lam,float);return 2*H*C*C/lam**5*inv_expm1(H*C/(lam*K*T))
def planck_n(nu,T):
    nu=np.asarray(nu,float);return 2*H*nu**3/C**2*inv_expm1(H*nu/(K*T))
def rayleigh_l(lam,T):return 2*C*K*T/np.asarray(lam,float)**4
def rayleigh_n(nu,T):return 2*K*T*np.asarray(nu,float)**2/C**2
def wien_l(lam,T):
    lam=np.asarray(lam,float);return 2*H*C*C/lam**5*np.exp(-H*C/(lam*K*T))
def wien_n(nu,T):
    nu=np.asarray(nu,float);return 2*H*nu**3/C**2*np.exp(-H*nu/(K*T))
def spectral(q,T,mode=0,law="Planck"):
    """B per µm (q in µm) or per THz (q in THz), correct Jacobian."""
    if mode==0:return {"Planck":planck_l,"Rayleigh-Jeans":rayleigh_l,"Wien":wien_l}[law](np.asarray(q)*1e-6,T)*1e-6
    return {"Planck":planck_n,"Rayleigh-Jeans":rayleigh_n,"Wien":wien_n}[law](np.asarray(q)*1e12,T)*1e12
def peak(T,mode=0):return WIEN/T*1e6 if mode==0 else NU_FACTOR*T/1e12
def exitance(T):return SIGMA*np.asarray(T)**4
def visible_fraction(T):
    # Dimensionless exact Planck integral; visible 380–780 nm, energy fraction.
    a=H*C/(780e-9*K*T);b=H*C/(380e-9*K*T);x=np.linspace(a,b,1601)
    f=x**3*inv_expm1(x);integral=(b-a)/1600/3*(f[0]+f[-1]+4*np.sum(f[1:-1:2])+2*np.sum(f[2:-1:2]));return float(integral/(np.pi**4/15))
class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.tk,self.ttk,self.root=tk,ttk,root
        root.title("01 – Hohlraumstrahlung und Planck");root.geometry("1280x800");root.minsize(910,650)
        root.configure(bg=BG);root.option_add("*Font","{DejaVu Sans} 10")
        st=ttk.Style(root);st.theme_use("clam")
        for cl in ("TFrame","TLabel","TCheckbutton","TRadiobutton"):st.configure(cl,background=LIGHT,foreground=INK)
        st.configure("Horizontal.TScale",background=BLUE,troughcolor="#d6e5ee",sliderlength=19)
        st.configure("TButton",padding=(5,3));st.configure("Primary.TButton",background=BLUE,foreground="white")
        head=tk.Frame(root,bg=NAVY,padx=12,pady=5);head.pack(fill="x")
        tk.Label(head,text="Physik-Simulationen",bg=NAVY,fg="#d2e3ef",font=("DejaVu Sans",9)).pack(anchor="w")
        tk.Label(head,text="01 – Hohlraumstrahlung und Planck",bg=NAVY,fg="white",font=("DejaVu Sans",15,"bold")).pack(anchor="w")
        tk.Label(head,text="Kursstufe JG1/JG2 · Quantenphysik · Spektrale Strahldichte",bg=NAVY,fg="#d2e3ef",font=("DejaVu Sans",9)).pack(anchor="w")
        body=ttk.Frame(root,padding=6);body.pack(fill="both",expand=True);body.grid_rowconfigure(0,weight=1);body.grid_columnconfigure(1,weight=1)
        self.left=ttk.Frame(body,padding=4,width=260);self.left.grid(row=0,column=0,sticky="nsew");self.left.pack_propagate(False)
        self.fig=Figure(figsize=(8,6),facecolor="white",layout="constrained")
        gs=self.fig.add_gridspec(2,2,height_ratios=[1.55,1]);self.specax=self.fig.add_subplot(gs[0,:]);self.wax=self.fig.add_subplot(gs[1,0]);self.sax=self.fig.add_subplot(gs[1,1])
        self.canvas=FigureCanvasTkAgg(self.fig,master=body);self.canvas.get_tk_widget().grid(row=0,column=1,sticky="nsew",padx=(6,0))
        self.canvas.get_tk_widget().bind("<Configure>",lambda e:root.after_idle(self.resize),add="+")
        self.p=dict(DEFAULT);self.pending=None;self.syncing=False
        self.mode=tk.StringVar(value=MODES[0]);self.compare=tk.BooleanVar(value=True);self.rj=tk.BooleanVar(value=True);self.wien=tk.BooleanVar(value=False);self.log=tk.BooleanVar(value=True);self.target=tk.StringVar(value="T₁ (blau)")
        self.msg=tk.StringVar(value="");self.values={};self.fields={};self.sliders={};self.entries={}
        ttk.Label(self.left,text="Spektraldarstellung",font=("DejaVu Sans",10,"bold")).pack(anchor="w")
        self.mode_box=ttk.Combobox(self.left,textvariable=self.mode,values=MODES,state="readonly");self.mode_box.pack(fill="x");self.mode_box.bind("<<ComboboxSelected>>",lambda e:self.request_draw())
        for spec in SPEC:self.add_row(*spec)
        self.compare_btn=ttk.Checkbutton(self.left,text="Zweite Temperatur einblenden",variable=self.compare,command=self.option);self.compare_btn.pack(anchor="w",pady=(4,0))
        self.rj_btn=ttk.Checkbutton(self.left,text="Rayleigh-Jeans (für T₁)",variable=self.rj,command=self.request_draw);self.rj_btn.pack(anchor="w")
        self.wien_btn=ttk.Checkbutton(self.left,text="Wiensche Näherung (für T₁)",variable=self.wien,command=self.request_draw);self.wien_btn.pack(anchor="w")
        self.log_btn=ttk.Checkbutton(self.left,text="Logarithmische Achsen",variable=self.log,command=self.request_draw);self.log_btn.pack(anchor="w")
        ttk.Label(self.left,text="Temperatur-Beispiele",font=("DejaVu Sans",10,"bold")).pack(anchor="w",pady=(6,1))
        self.presets={}
        self.target_box=ttk.Combobox(self.left,textvariable=self.target,values=("T₁ (blau)","T₂ (rot)"),state="readonly");self.target_box.pack(fill="x")
        self.target_box.bind("<<ComboboxSelected>>",lambda e:self.request_draw())
        for pair in [(("Raum",300),("Glühend",1200)),(("Glühlampe",2700),("Sonne",5772))]:
            row=ttk.Frame(self.left);row.pack(fill="x",pady=1)
            for label,v in pair:
                b=ttk.Button(row,text=label,command=lambda T=v:self.change(self.target_key(),T),width=12);b.pack(side="left",expand=True,fill="x",padx=1);self.presets[label]=b
        self.reset_btn=ttk.Button(self.left,text="Startwerte",command=self.reset,style="Primary.TButton");self.reset_btn.pack(fill="x",pady=(6,0))
        ttk.Label(self.left,textvariable=self.msg,foreground=RED,wraplength=246,font=("DejaVu Sans",9)).pack(anchor="w")
        self.read=tk.StringVar();ttk.Label(self.left,textvariable=self.read,wraplength=246,justify="left",foreground=INK,font=("DejaVu Sans",9)).pack(anchor="w",pady=(8,2))
        self.fig.canvas.mpl_connect("button_press_event",self.pick_temperature)
        self.option();self.draw()
    def resize(self):
        w=self.canvas.get_tk_widget();ww,hh=w.winfo_width(),w.winfo_height()
        if ww>30 and hh>30 and (abs(self.fig.bbox.width-ww)>1 or abs(self.fig.bbox.height-hh)>1):
            self.fig.set_size_inches(ww/self.fig.dpi,hh/self.fig.dpi,forward=False);self.canvas.draw_idle()
    def add_row(self,key,description,symbol,unit,lo,hi,step):
        ttk,tk=self.ttk,self.tk
        f=ttk.Frame(self.left);f.pack(fill="x",pady=(2,0));row=ttk.Frame(f);row.pack(fill="x")
        ttk.Label(row,text=description).pack(side="left");tk.Label(row,text="  "+symbol,font=("DejaVu Sans",10,"italic"),bg=LIGHT,fg=INK).pack(side="left");ttk.Label(row,text=" / "+unit).pack(side="left")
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
        self.msg.set("");self.p[k]=v;self.sync(k,v);self.request_draw()
    def target_key(self):
        return "T2" if self.compare.get() and self.target.get()=="T₂ (rot)" else "T"
    def pick_temperature(self,event):
        if event.inaxes in (self.wax,self.sax) and event.xdata is not None and event.button==1:
            self.change(self.target_key(),min(10000,max(300,round(event.xdata/50)*50)))
    def option(self):
        s="normal" if self.compare.get() else "disabled";self.sliders["T2"].configure(state=s);self.entries["T2"].configure(state=s)
        if not self.compare.get():self.target.set("T₁ (blau)")
        self.target_box.configure(state="readonly" if self.compare.get() else "disabled");self.request_draw()
    def reset(self):
        self.p=dict(DEFAULT)
        for k,v in self.p.items():self.sync(k,v)
        self.mode.set(MODES[0]);self.compare.set(True);self.rj.set(True);self.wien.set(False);self.log.set(True);self.target.set("T₁ (blau)");self.msg.set("");self.option()
    def request_draw(self):
        if self.pending is None:self.pending=self.root.after_idle(self.draw)
    def common(self,ax,xlabel=None,ylabel=None):
        ax.clear();ax.set_facecolor("white");ax.tick_params(colors=INK,labelsize=9)
        for s in ax.spines.values():s.set_color(GRID)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v,p:fmt(v,2)));ax.yaxis.set_major_formatter(FuncFormatter(lambda v,p:fmt(v,2)))
        ax.xaxis.set_major_locator(MaxNLocator(7));ax.yaxis.set_major_locator(MaxNLocator(5))
        if xlabel:ax.set_xlabel(xlabel,color=INK)
        if ylabel:ax.set_ylabel(ylabel,color=INK)
        ax.grid(color=GRID,alpha=.7)
    def draw(self):
        self.pending=None
        T,T2=self.p["T"],self.p["T2"];mode=MODES.index(self.mode.get());compare=self.compare.get();log=self.log.get()
        temps=[T,T2] if compare else [T];peaks=[peak(t,mode) for t in temps]
        # Include visible interval even at room temperature. Log option exposes wide spectral tails.
        vis=(.38,.78) if mode==0 else (C/(780e-9)/1e12,C/(380e-9)/1e12)
        lo=min(min(peaks)/8,vis[0]*.8);hi=max(max(peaks)*3,vis[1]*1.3)
        if log:lo/=2;hi*=2
        q=np.geomspace(lo,hi,1800) if log else np.linspace(lo,hi,1800)
        ymax=max(float(spectral(p,t,mode)) for p,t in zip(peaks,temps));exp=math.floor(math.log10(ymax));scale=10.**exp
        unit=r"\mathrm{W\,m^{-2}\,sr^{-1}\,\mu m^{-1}}" if mode==0 else r"\mathrm{W\,m^{-2}\,sr^{-1}\,THz^{-1}}"
        symbol="B_\\lambda" if mode==0 else "B_\\nu"
        ax=self.specax;self.common(ax,r"$\lambda\,/\,\mathrm{\mu m}$" if mode==0 else r"$\nu\,/\,\mathrm{THz}$",
            rf"${symbol}\,/\,(10^{{{exp}}}\,{unit})$")
        if log:
            ax.set_xscale("log");ax.set_yscale("log");ax.xaxis.set_major_formatter(FuncFormatter(lambda v,p:"$"+sci(v,2)+"$"));ax.yaxis.set_major_formatter(FuncFormatter(lambda v,p:"$"+sci(v,2)+"$"))
        if not log:ax.yaxis.set_major_formatter(FuncFormatter(lambda v,p:"$"+sci(v,2)+"$"))
        ax.axvspan(*vis,facecolor="#dbeec8",alpha=.6,label="Sichtbar (380–780 nm)")
        for t,p,c in zip(temps,peaks,[BLUE,RED]):
            ax.plot(q,spectral(q,t,mode)/scale,c=c,lw=2,label=f"Planck · {fmt(t,0)} K");ax.scatter([p],[spectral(p,t,mode)/scale],c=c,s=32,zorder=4)
        if self.rj.get():ax.plot(q,spectral(q,T,mode,"Rayleigh-Jeans")/scale,c=GOLD,ls="--",lw=1.7,label="Rayleigh-Jeans · T₁")
        if self.wien.get():ax.plot(q,spectral(q,T,mode,"Wien")/scale,c=GREEN,ls=":",lw=1.7,label="Wien-Näherung · T₁")
        # Include the maximum of every displayed curve, in both modes. Log axes keep
        # Planck visible while showing the enormous classical UV divergence.
        upper=max(float(np.max(line.get_ydata())) for line in ax.lines)
        # Keep even the coolest comparison peak on the logarithmic axes.
        low=min(float(spectral(p,t,mode))/scale for p,t in zip(peaks,temps))*1e-3
        ax.set_xlim(lo,hi);ax.set_ylim(low if log else 0,upper*(1.55 if log else 1.15))
        ax.set_title("Spektrale Strahldichte · "+("Frequenzdichte" if mode else "Wellenlängendichte")+("\nRayleigh-Jeans divergiert im UV, Planck fällt dort gegen null" if self.rj.get() else ""),color=INK,fontsize=10)
        ax.legend(loc="upper left" if mode else "upper right",fontsize=8,ncol=2 if self.canvas.get_tk_widget().winfo_width()>750 else 1)
        tx=np.linspace(300,10000,450)
        ax=self.wax;self.common(ax,r"$T\,/\,\mathrm{K}$",r"$\lambda_\mathrm{max}\,/\,\mathrm{\mu m}$" if mode==0 else r"$\nu_\mathrm{max}\,/\,\mathrm{THz}$")
        ax.plot(tx,peak(tx,mode),c=GREEN,lw=2);ax.scatter(temps,peaks,c=[BLUE,RED][:len(temps)],zorder=4,clip_on=False)
        ax.set_title("Maximum · Temperaturwahl",fontsize=10,color=INK)
        ax.set_xlim(300,10000);ax.set_ylim(0,peak(300,mode)*1.1 if mode==0 else peak(10000,mode)*1.1)
        ax=self.sax;self.common(ax,r"$T\,/\,\mathrm{K}$",r"$M\,/\,(10^6\,\mathrm{W\,m^{-2}})$")
        ax.plot(tx,exitance(tx)/1e6,c=GREEN,lw=2);ax.scatter(temps,exitance(np.array(temps))/1e6,c=[BLUE,RED][:len(temps)],zorder=4,clip_on=False);ax.set_title(r"Stefan-Boltzmann: $M=\sigma T^4$",color=INK)
        ax.set(xlim=(300,10000),ylim=(0,exitance(10000)/1e6*1.1))
        def scitext(v):
            if v<=0:return "0"
            e=math.floor(math.log10(v));return fmt(v,3) if -2<=e<4 else fmt(v/10**e,2)+" · 10"+str(e).translate(str.maketrans("0123456789-","⁰¹²³⁴⁵⁶⁷⁸⁹⁻"))
        self.read.set(("λ-Maximum: "+fmt(peak(T,0))+" µm\nν-Maximum: "+fmt(peak(T,1))+" THz\n"
            "Gesamte Ausstrahlung: "+scitext(float(exitance(T)))+" W/m²\nSichtbarer Anteil: "+scitext(visible_fraction(T)*100)+" %"
            +("\nM₂/M₁ = "+scitext((T2/T)**4)+";  λ₂/λ₁ = "+fmt(T/T2,3) if compare else "")
            +"\nTemperaturwahl per Klick unten oder Beispiel oben.\nT verdoppeln → M × 16, λ-Maximum halbiert."))
        self.canvas.draw_idle()
if __name__=="__main__":
    import tkinter as tk
    root=tk.Tk();app=App(root);root.mainloop()
