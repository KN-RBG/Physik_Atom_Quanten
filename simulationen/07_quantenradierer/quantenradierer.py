#!/usr/bin/env python3
"""QM07 – Welcher-Weg-Information und Quantenradierer.
Ideales Zwei-Wege-Modell mit Polarisationsmarkierung gleicher Wegamplituden.
"""
import math,time
import numpy as np
import matplotlib
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter,MaxNLocator
from matplotlib.patches import Rectangle,Circle
matplotlib.rcParams.update({"font.family":"DejaVu Sans","mathtext.fontset":"dejavusans","font.size":10,
                            "axes.titlesize":11,"axes.labelsize":10,"figure.dpi":100})
NAVY="#16384d";INK="#253946";BLUE="#246da3";RED="#c83d42";GREEN="#21815e";GOLD="#bb751b";GRAY="#6e8492"
LIGHT="#f1f6fa";BG="#e8eff4";GRID="#d9e3eb"
DEFAULT={"a1":0.,"a2":90.,"theta":45.,"phase":0.,"speed":1.}
SPEC=(("a1","Markierung 1","α₁","°",0,180,1),("a2","Markierung 2","α₂","°",0,180,1),
      ("theta","Analysewinkel","θ","°",0,180,1),("phase","Relative Phase","φ","°",-180,180,5),("speed","Tempo","","×",.25,4,.25))
MODES=("Alle Treffer","Kanal + (durchgelassen)","Kanal − (orthogonal)")
XMIN=-3.;XMAX=3.;NBINS=600;MAX_EVENTS=50000
X=XMIN+(np.arange(NBINS)+.5)*(XMAX-XMIN)/NBINS
def fmt(v,n=3):
    if not math.isfinite(float(v)):return "–"
    if abs(v)<5e-14:v=0.
    raw=f"{v:.{n}f}";return (raw.rstrip("0").rstrip(".") if n else raw).replace(".",",") or "0"
def mt(v,n=3):return fmt(v,n).replace(",",r"{,}")
def weights(a1,a2,theta):
    a,b,t=np.radians([a1,a2,theta]);return math.cos(a-t),math.cos(b-t),math.sin(a-t),math.sin(b-t)
def densities(x,a1,a2,theta,phase):
    """Joint densities per dimensionless x unit; analyzer channels sum to unconditioned.
    Uniform equal-amplitude envelope over exactly six fringe periods."""
    a,b,c,d=weights(a1,a2,theta);co=np.cos(2*np.pi*np.asarray(x)+math.radians(phase))
    plus=np.maximum(0,(a*a+b*b+2*a*b*co)/12)
    minus=np.maximum(0,(c*c+d*d+2*c*d*co)/12)
    return plus+minus,plus,minus
def channel_prob(a1,a2,theta):
    a,b,c,d=weights(a1,a2,theta);return (a*a+b*b)/2,(c*c+d*d)/2
def visibility(a1,a2,theta):
    a,b,c,d=weights(a1,a2,theta)
    def vis(u,v):return 2*abs(u*v)/(u*u+v*v) if u*u+v*v>1e-14 else 0.
    return abs(math.cos(math.radians(a2-a1))),vis(a,b),vis(c,d),abs(math.sin(math.radians(a2-a1)))
def sample_events(rng,n,a1,a2,theta,phase):
    allp,plus,minus=densities(X,a1,a2,theta,phase);p=np.concatenate((plus,minus));p/=p.sum()
    k=rng.choice(2*NBINS,n,p=p);channel=k//NBINS;xx=X[k%NBINS];yy=rng.uniform(0,1,n)
    return xx,yy,channel
class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.tk,self.ttk,self.root=tk,ttk,root
        root.title("07 – Welcher-Weg-Information und Quantenradierer");root.geometry("1280x800");root.minsize(910,650)
        root.configure(bg=BG);root.option_add("*Font","{DejaVu Sans} 10")
        st=ttk.Style(root);st.theme_use("clam")
        for cl in ("TFrame","TLabel","TCheckbutton","TRadiobutton"):st.configure(cl,background=LIGHT,foreground=INK)
        st.configure("Horizontal.TScale",background=BLUE,troughcolor="#d6e5ee",sliderlength=19)
        st.configure("TButton",padding=(5,3));st.configure("Primary.TButton",background=BLUE,foreground="white")
        head=tk.Frame(root,bg=NAVY,padx=12,pady=5);head.pack(fill="x")
        tk.Label(head,text="Physik-Simulationen",bg=NAVY,fg="#d2e3ef",font=("DejaVu Sans",9)).pack(anchor="w")
        tk.Label(head,text="07 – Welcher-Weg-Information und Quantenradierer",bg=NAVY,fg="white",font=("DejaVu Sans",15,"bold")).pack(anchor="w")
        tk.Label(head,text="Kursstufe JG1/JG2 · Quantenphysik · Polarisationsmarkierung und Selektion",bg=NAVY,fg="#d2e3ef",font=("DejaVu Sans",9)).pack(anchor="w")
        body=ttk.Frame(root,padding=6);body.pack(fill="both",expand=True);body.grid_rowconfigure(0,weight=1);body.grid_columnconfigure(1,weight=1)
        self.left=ttk.Frame(body,padding=4,width=260);self.left.grid(row=0,column=0,sticky="nsew");self.left.pack_propagate(False)
        self.fig=Figure(figsize=(8,6),facecolor="white",layout="constrained")
        gs=self.fig.add_gridspec(2,2,height_ratios=[1,1]);self.sketch=self.fig.add_subplot(gs[0,0]);self.profiles=self.fig.add_subplot(gs[0,1]);self.screen=self.fig.add_subplot(gs[1,0]);self.hist=self.fig.add_subplot(gs[1,1])
        self.canvas=FigureCanvasTkAgg(self.fig,master=body);self.canvas.get_tk_widget().grid(row=0,column=1,sticky="nsew",padx=(6,0))
        self.canvas.get_tk_widget().bind("<Configure>",lambda e:root.after_idle(self.resize),add="+")
        self.p=dict(DEFAULT);self.pending=None;self.syncing=False;self.running=False;self.rng=np.random.default_rng();self.events=np.empty((0,3))
        self.mode=tk.StringVar(value=MODES[0]);self.analyzer=tk.BooleanVar(value=True);self.msg=tk.StringVar(value="")
        self.values={};self.fields={};self.sliders={};self.entries={}
        ttk.Label(self.left,text="Polarisationsmarkierung",font=("DejaVu Sans",10,"bold")).pack(anchor="w")
        for spec in SPEC:self.add_row(*spec)
        self.analyzer_btn=ttk.Checkbutton(self.left,text="Polarisationsanalyse (Radierer)",variable=self.analyzer,command=self.option);self.analyzer_btn.pack(anchor="w",pady=(4,0))
        self.mode_box=ttk.Combobox(self.left,textvariable=self.mode,values=MODES,state="readonly");self.mode_box.pack(fill="x");self.mode_box.bind("<<ComboboxSelected>>",lambda e:self.request_draw())
        self.presets={}
        for pair in [(("Parallel",(0,0,45)),("Orthogonal",(0,90,45))),(("Teils markiert",(0,45,45)),("Analyse 135°",(0,90,135)))]:
            row=ttk.Frame(self.left);row.pack(fill="x",pady=1)
            for label,v in pair:
                b=ttk.Button(row,text=label,command=lambda p=v:self.preset(p),width=12);b.pack(side="left",expand=True,fill="x",padx=1);self.presets[label]=b
        row=ttk.Frame(self.left);row.pack(fill="x",pady=(5,1))
        self.one_btn=ttk.Button(row,text="+1 Photon",width=10,command=lambda:self.add(1));self.one_btn.pack(side="left",expand=True,fill="x",padx=1)
        self.hundred_btn=ttk.Button(row,text="+100",width=7,command=lambda:self.add(100));self.hundred_btn.pack(side="left",expand=True,fill="x",padx=1)
        row=ttk.Frame(self.left);row.pack(fill="x",pady=1)
        self.play=ttk.Button(row,text="Start",command=self.toggle,width=8,style="Primary.TButton");self.play.pack(side="left",expand=True,fill="x",padx=1)
        self.clear_btn=ttk.Button(row,text="Treffer löschen",command=self.clear,width=13);self.clear_btn.pack(side="left",expand=True,fill="x",padx=1)
        self.reset_btn=ttk.Button(self.left,text="Startwerte",command=self.reset);self.reset_btn.pack(fill="x",pady=(3,0))
        ttk.Label(self.left,textvariable=self.msg,foreground=RED,wraplength=246,font=("DejaVu Sans",9)).pack(anchor="w")
        self.read=tk.StringVar();ttk.Label(self.left,textvariable=self.read,wraplength=246,justify="left",foreground=INK,font=("DejaVu Sans",9)).pack(anchor="w",pady=(4,0))
        self.option();self.draw();root.after(90,self.timer);root.protocol("WM_DELETE_WINDOW",root.destroy)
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
        self.msg.set("");self.p[k]=v;self.sync(k,v)
        if k!="speed":self.clear()
        self.request_draw()
    def option(self):
        state="normal" if self.analyzer.get() else "disabled";self.sliders["theta"].configure(state=state);self.entries["theta"].configure(state=state)
        self.mode_box.configure(state="readonly" if self.analyzer.get() else "disabled")
        if not self.analyzer.get():self.mode.set(MODES[0])
        # Analyzer changes alter selection labels only, not unconditional distribution;
        # new cohort avoids mixing settings.
        self.clear()
    def preset(self,p):
        for k,v in zip(("a1","a2","theta"),p):self.p[k]=v;self.sync(k,v)
        self.analyzer.set(True);self.option()
    def pause(self):
        self.running=False;self.play.config(text="Start")
    def clear(self):
        self.pause();self.events=np.empty((0,3));self.request_draw()
    def reset(self):
        self.p=dict(DEFAULT)
        for k,v in self.p.items():self.sync(k,v)
        self.mode.set(MODES[0]);self.analyzer.set(True);self.msg.set("");self.option()
    def add(self,n):
        n=min(n,MAX_EVENTS-len(self.events))
        if n>0:
            x,y,c=sample_events(self.rng,n,self.p["a1"],self.p["a2"],self.p["theta"],self.p["phase"])
            self.events=np.concatenate((self.events,np.column_stack((x,y,c))))
        if len(self.events)>=MAX_EVENTS:self.pause();self.msg.set("50 000 Treffer erreicht – bitte löschen.")
        self.request_draw()
    def toggle(self):
        if self.running:self.pause()
        else:self.running=True;self.play.configure(text="Pause")
    def timer(self):
        if self.running:
            self.add(max(1,round(10*self.p["speed"])))
            if self.pending is not None:self.root.after_cancel(self.pending);self.pending=None
            self.draw(immediate=True)
        self.root.after(90,self.timer)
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
    def draw(self,immediate=False):
        self.pending=None;a1,a2,theta,phase=(self.p[k] for k in ("a1","a2","theta","phase"))
        Pp,Pm=channel_prob(a1,a2,theta);v,vp,vm,D=visibility(a1,a2,theta);mode=MODES.index(self.mode.get())
        # Schematic two coherent alternatives and marker Jones vectors, not trajectories.
        ax=self.sketch;self.common(ax);ax.set_axis_off();ax.set(xlim=(0,8),ylim=(0,5));ax.set_aspect("equal",adjustable="box")
        def seg(x,y,c,ls="-"):ax.plot(x,y,c=c,lw=2,ls=ls)
        ax.add_patch(Circle((.7,2.5),.18,fc=GOLD,ec=INK));ax.text(.7,1.95,"Quelle",ha="center",fontsize=9)
        seg([.9,1.6],[2.5,2.5],INK);ax.add_patch(Rectangle((1.45,2.35),.3,.3,fc="#e4eef5",ec=INK,angle=0))
        seg([1.6,2.1,4.8,5.5],[2.5,4,4,2.5],BLUE);seg([1.6,2.1,4.8,5.5],[2.5,1,1,2.5],RED)
        def marker(x,y,angle,c,label):
            ax.add_patch(Circle((x,y),.35,fc="white",ec=c,lw=1.5,zorder=3));q=math.radians(angle);dx=.27*math.cos(q);dy=.27*math.sin(q)
            ax.plot([x-dx,x+dx],[y-dy,y+dy],c=c,lw=2,zorder=4);ax.text(x,y+.51,label,ha="center",fontsize=9,color=c)
        marker(3.4,4,a1,BLUE,rf"$\alpha_1={mt(a1)}^\circ$");marker(3.4,1,a2,RED,rf"$\alpha_2={mt(a2)}^\circ$")
        ax.text(1.7,4.42,"Weg 1",fontsize=8,color=BLUE);ax.text(1.7,.45,"Weg 2",fontsize=8,color=RED)
        seg([5.5,7.3],[2.5,2.5],INK);ax.add_patch(Rectangle((7.3,1.3),.15,2.4,fc="#dae3eb",ec=INK));ax.text(7.4,3.98,"Schirm",ha="center",fontsize=9)
        if self.analyzer.get():marker(6.35,2.5,theta,GREEN,rf"$\theta={mt(theta)}^\circ$")
        ax.set_title("Zwei Alternativen · idealisierte Markierung",fontsize=10,color=INK)
        # joint distributions; normalized to same ensemble, never independently peak-normalized.
        xx=np.linspace(XMIN,XMAX,601);tot,plus,minus=densities(xx,a1,a2,theta,phase)
        ax=self.profiles;self.common(ax,r"$x$ / Streifenperioden",r"Dichte (pro Periode)")
        ax.plot(xx,tot,c=INK,lw=2,label="Alle Treffer")
        if self.analyzer.get():
            ax.plot(xx,plus,c=BLUE,lw=1.6,label="Kanal + (gemeinsam)");ax.plot(xx,minus,c=RED,lw=1.6,ls="--",label="Kanal − (gemeinsam)")
        ax.set(xlim=(XMIN,XMAX),ylim=(0,.37));ax.set_title("Verteilungen vor Selektion",fontsize=10,color=INK);ax.legend(loc="upper right",fontsize=8)
        ax=self.screen;self.common(ax,r"$x$ / Streifenperioden")
        ev=self.events if mode==0 else self.events[self.events[:,2]==mode-1]
        # latest 3500 points only; counts and histogram retain whole cohort
        sub=ev[-3500:];colors=np.where(sub[:,2]==0,BLUE,RED) if self.analyzer.get() and mode!=0 else INK
        if len(sub):ax.scatter(sub[:,0],sub[:,1],s=7,c=colors,alpha=.55,linewidths=0)
        ax.set_yticks([]);ax.set(xlim=(XMIN,XMAX),ylim=(0,1));ax.set_title(f"Schirmtreffer: {len(ev)} von {len(self.events)}",fontsize=10,color=INK)
        ax=self.hist;self.common(ax,r"$x$ / Streifenperioden","Bedingte Wahrscheinlichkeitsdichte")
        selected=tot if mode==0 else plus/Pp if mode==1 and Pp>1e-14 else minus/Pm if mode==2 and Pm>1e-14 else np.zeros_like(xx)
        if len(ev):ax.hist(ev[:,0],bins=np.linspace(XMIN,XMAX,61),density=True,color=GREEN,alpha=.35,label="Trefferstatistik")
        ax.plot(xx,selected,c=GREEN,lw=2,label="Sollverteilung")
        ax.set(xlim=(XMIN,XMAX),ylim=(0,max(.38,ax.get_ylim()[1])));ax.set_title("Ausgewählte Treffer · normiert",fontsize=10,color=INK);ax.legend(loc="upper right",fontsize=8)
        if mode and ((Pp if mode==1 else Pm)<1e-14):ax.text(.5,.5,"Kanal ohne Treffer",ha="center",transform=ax.transAxes,color=RED)
        self.read.set(f"Sichtbarkeit ohne Auswahl: {fmt(v*100,1)} %\nWegunterscheidbarkeit: {fmt(D*100,1)} %"+(f"\nKanal +: {fmt(Pp*100,1)} %, V = {fmt(vp*100,1)} %\nKanal −: {fmt(Pm*100,1)} %, V = {fmt(vm*100,1)} %" if self.analyzer.get() else "")+"\nSumme bleibt ohne Auswahl unverändert.")
        if immediate:self.canvas.draw()
        else:self.canvas.draw_idle()
if __name__=="__main__":
    import tkinter as tk
    root=tk.Tk();app=App(root);root.mainloop()
