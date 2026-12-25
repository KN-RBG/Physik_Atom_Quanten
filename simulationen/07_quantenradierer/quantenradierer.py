#!/usr/bin/env python3
"""QM07 – Welcher-Weg-Information und Quantenradierer.
Ideales Zwei-Wege-Modell mit Polarisationsmarkierung gleicher Wegamplituden.
"""
import math,time
import numpy as np
import matplotlib
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter,MaxNLocator
from matplotlib.patches import Rectangle,Circle,Polygon
matplotlib.rcParams.update({"font.family":"DejaVu Sans","mathtext.fontset":"dejavusans","font.size":10,
                            "axes.titlesize":11,"axes.labelsize":10,"figure.dpi":100})
NAVY="#16384d";INK="#253946";BLUE="#246da3";RED="#c83d42";GREEN="#21815e";GOLD="#bb751b";GRAY="#6e8492"
LIGHT="#f1f6fa";BG="#e8eff4";GRID="#d9e3eb"
DEFAULT={"a1":0.,"a2":90.,"theta":45.,"phase":0.,"speed":1.}
SPEC=(("a1","Markierung 1","α₁","°",0,180,1),("a2","Markierung 2","α₂","°",0,180,1),
      ("theta","Analysewinkel","θ","°",0,180,1),("phase","Relative Phase","φ","°",-180,180,5),("speed","Tempo","","×",.25,4,.25))
MODES=("Alle Treffer (vor P₃)","P₃-Durchlass (Kanal +)","Orthogonaler Kanal −")
XMIN=-3.;XMAX=3.;NBINS=600;MAX_EVENTS=50000
X=XMIN+(np.arange(NBINS)+.5)*(XMAX-XMIN)/NBINS
RING_GRID=np.linspace(-1,1,321)
RING_RADIUS2=RING_GRID[:,None]**2+RING_GRID[None,:]**2
def ring_to_phase(r2):
    """Dimensionless ring phase coordinate x linear in area, not radius."""
    return XMIN+(XMAX-XMIN)*np.asarray(r2)
def ring_coordinates(x,y):
    radius=np.sqrt(np.clip((np.asarray(x)-XMIN)/(XMAX-XMIN),0,1))
    phi=2*np.pi*np.asarray(y)
    return radius*np.cos(phi),radius*np.sin(phi)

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
        self.left=ttk.Frame(body,padding=4,width=294);self.left.grid(row=0,column=0,sticky="nsew");self.left.pack_propagate(False)
        self.fig=Figure(figsize=(8,6),facecolor="white",layout="constrained")
        gs=self.fig.add_gridspec(2,2,height_ratios=[1,1]);self.sketch=self.fig.add_subplot(gs[0,0]);self.profiles=self.fig.add_subplot(gs[0,1]);self.screen=self.fig.add_subplot(gs[1,0]);self.hist=self.fig.add_subplot(gs[1,1])
        self.canvas=FigureCanvasTkAgg(self.fig,master=body);self.canvas.get_tk_widget().grid(row=0,column=1,sticky="nsew",padx=(6,0))
        self.canvas.get_tk_widget().bind("<Configure>",lambda e:root.after_idle(self.resize),add="+")
        self.p=dict(DEFAULT);self.pending=None;self.syncing=False;self.running=False;self.rng=np.random.default_rng();self.events=np.empty((0,3))
        self.mode=tk.StringVar(value=MODES[0]);self.analyzer=tk.BooleanVar(value=True);self.msg=tk.StringVar(value="")
        self.values={};self.fields={};self.sliders={};self.entries={}
        ttk.Label(self.left,text="Michelson-Interferometer",font=("DejaVu Sans",10,"bold")).pack(anchor="w")
        for spec in SPEC:self.add_row(*spec)
        self.analyzer_btn=ttk.Checkbutton(self.left,text="P₃-Analyse (Quantenradierer)",variable=self.analyzer,command=self.option);self.analyzer_btn.pack(anchor="w",pady=(4,0))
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
        ttk.Label(self.left,textvariable=self.msg,foreground=RED,wraplength=280,font=("DejaVu Sans",9)).pack(anchor="w")
        self.read=tk.StringVar();ttk.Label(self.left,textvariable=self.read,wraplength=280,justify="left",foreground=INK,font=("DejaVu Sans",9)).pack(anchor="w",pady=(4,0))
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
        if self.analyzer.get() and not getattr(self,"_previous_analyzer",True):self.mode.set(MODES[1])
        self._previous_analyzer=self.analyzer.get()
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
        self.mode.set(MODES[0]);self.analyzer.set(True);self.msg.set("");self.option();self.mode.set(MODES[0])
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
        # Michelson topology as in the script: source polarised at 45°, beam
        # splitter, two orthogonal reflected alternatives, P1/P2, P3, screen.
        # Offsets only disambiguate outward and return segments.
        ax=self.sketch;self.common(ax);ax.set_axis_off();ax.set(xlim=(0,8.2),ylim=(0,6));ax.set_aspect("equal",adjustable="box")
        def path(points,c):
            for (x1,y1),(x2,y2) in zip(points,points[1:]):
                ax.annotate("",xy=(x2,y2),xytext=(x1,y1),arrowprops=dict(arrowstyle="-|>",color=c,lw=1.5,shrinkA=0,shrinkB=0),zorder=1)
        def marker(name,x,y,angle,c,label,dx=0,dy=.70,ha="center"):
            # Each disc is a local cross-section viewed along the beam, not a
            # projection onto the interferometer plane. A dotted horizontal
            # reference gives the common zero direction; the solid bar is the
            # transmission axis (or the ideal marking direction).
            radius=.32
            disc=Circle((x,y),radius,fc="white",ec=c,lw=1.5,zorder=3);disc.set_gid(name+"-disc");ax.add_patch(disc)
            ax.plot([x-.26,x+.26],[y,y],c="#a7b5bf",lw=.8,ls=":",zorder=4,gid=name+"-reference")
            q=math.radians(angle);xx=.255*math.cos(q);yy=.255*math.sin(q)
            ax.plot([x-xx,x+xx],[y-yy,y+yy],c=c,lw=2.7,solid_capstyle="round",zorder=5,gid=name+"-axis")
            ax.text(x+dx,y+dy,label,ha=ha,va="center",fontsize=8,color=c,gid=name+"-label")
        bx,by=3.45,3.55
        ax.add_patch(Rectangle((.24,by-.22),.65,.44,fc="#e4eef5",ec=INK,lw=1));ax.text(.58,by+.47,"Laser",ha="center",fontsize=8)
        path([(.89,by),(bx-.3,by)],INK)
        marker("P0",1.75,by,45,GRAY,r"$P_0=45^\circ$")
        # beam splitter diagonal, return paths sketched alongside forward paths
        ax.add_patch(Polygon([(bx-.30,by-.30),(bx-.21,by-.39),(bx+.39,by+.21),(bx+.30,by+.30)],closed=True,fc="#a9d8e6",ec=INK,lw=1,zorder=4))
        ax.text(bx-.24,by-.42,"Strahlteiler",ha="right",va="top",fontsize=8)
        path([(bx-.08,by+.08),(bx-.08,5.25)],BLUE);path([(bx+.13,5.25),(bx+.13,by+.13)],BLUE)
        path([(bx+.08,by+.14),(7.35,by+.14)],RED);path([(7.35,by-.10),(bx+.08,by-.10)],RED)
        ax.add_patch(Rectangle((bx-.55,5.25),1.10,.13,fc="#a9d8e6",ec=INK,zorder=4));ax.text(bx,5.63,"Spiegel 1",ha="center",fontsize=8)
        ax.add_patch(Rectangle((7.35,by-.55),.13,1.10,fc="#a9d8e6",ec=INK,zorder=4));ax.text(7.10,by+.88,"Spiegel 2",ha="center",fontsize=8)
        marker("P1",bx+.03,4.52,a1,BLUE,rf"$P_1: {mt(a1)}^\circ$",dx=.46,dy=.13,ha="left")
        marker("P2",5.58,by+.02,a2,RED,rf"$P_2: {mt(a2)}^\circ$",dx=-.23)
        ax.text(bx-.45,4.6,"Weg 1",ha="right",color=BLUE,fontsize=8)
        ax.text(5.3,by-.66,"Weg 2",ha="center",color=RED,fontsize=8)
        path([(bx,by-.30),(bx,1.20)],INK)
        if self.analyzer.get():
            if mode==0:
                # All hits represent the unconditional distribution. Show the
                # selected real analyzer orientation beside the optical path,
                # even though we are looking at the screen before selection.
                marker("P3",4.65,2.10,theta,GREEN,rf"$P_3: {mt(theta)}^\circ$"+"\naußerhalb",dx=.46,dy=0,ha="left")
            elif mode==1:
                marker("P3",bx,2.10,theta,GREEN,rf"$P_3: {mt(theta)}^\circ$ (Kanal +)",dx=.46,dy=0,ha="left")
            else:
                orth=(theta+90)%180
                marker("P3",bx,2.10,orth,GREEN,rf"$P_3: {mt(orth)}^\circ$ (Kanal −)"+"\n"+rf"$\theta={mt(theta)}^\circ$, orthogonal",dx=.46,dy=0,ha="left")
        else:
            ax.text(bx+.47,2.10,r"$P_3$ deaktiviert (entfernt)",fontsize=8,color=GRAY,gid="P3-disabled")
        ax.add_patch(Rectangle((bx-.64,.96),1.28,.15,fc="#dae3eb",ec=INK));ax.text(bx,.70,"Schirm",ha="center",fontsize=8)
        ax.text(.15,.28,"P₁/P₂: ideale Markierung ohne Absorption",fontsize=8,color=GRAY)
        ax.text(.15,.03,"Pfeile: mögliche Wege, keine Photonenbahnen",fontsize=7.5,color=GRAY)
        ax.set_title("Michelson-Interferometer\nFilterachse im Querschnitt · 0° waagrecht",fontsize=9.5,color=INK)
        # joint distributions; normalized to same ensemble, never independently peak-normalized.
        xx=np.linspace(XMIN,XMAX,601);tot,plus,minus=densities(xx,a1,a2,theta,phase)
        ax=self.profiles;self.common(ax,r"$u$ / Ringperioden",r"Dichte (pro Periode)")
        ax.plot(xx,tot,c=INK,lw=2,label="Alle Treffer")
        if self.analyzer.get():
            ax.plot(xx,plus,c=BLUE,lw=1.6,label="Kanal + (gemeinsam)");ax.plot(xx,minus,c=RED,lw=1.6,ls="--",label="Kanal − (gemeinsam)")
        ax.set(xlim=(XMIN,XMAX),ylim=(0,.37));ax.set_title("Verteilungen vor Selektion",fontsize=10,color=INK);ax.legend(loc="upper right",fontsize=8)
        ax=self.screen;self.common(ax);ax.set_axis_off();ax.set_aspect("equal",adjustable="box")
        ev=self.events if mode==0 else self.events[self.events[:,2]==mode-1]
        # Uniform sampling in u corresponds to uniform screen area,
        # since u=-3+6 (r/R)^2. The same events appear in the radial histogram.
        rt,rp,rm=densities(ring_to_phase(RING_RADIUS2),a1,a2,theta,phase)
        ring_density=(rt,rp,rm)[mode]
        intensity=np.where(RING_RADIUS2<=1,ring_density, np.nan)
        ax.imshow(intensity,extent=(-1,1,-1,1),origin="lower",cmap="Oranges",vmin=0,vmax=1/3,interpolation="nearest")
        ax.add_patch(Circle((0,0),1,fill=False,ec=GRAY,lw=.8))
        sub=ev[-3500:]
        if len(sub):
            sx,sy=ring_coordinates(sub[:,0],sub[:,1]);ax.scatter(sx,sy,s=4,c=INK,alpha=.72,linewidths=0)
        ax.set(xlim=(-1.05,1.05),ylim=(-1.18,1.05))
        label=("vor P₃","P₃-Durchlass","Kanal −")[mode]
        ax.set_title(f"Schirm: {label} · {len(ev)}/{len(self.events)} Treffer",fontsize=9,color=INK)
        ax.text(0,-1.03,"Farbe: theoretische Intensität · Punkte: Treffer",ha="center",va="top",fontsize=7.5,color=GRAY)
        ax=self.hist;self.common(ax,r"$u$ / Ringperioden","Bedingte Wahrscheinlichkeitsdichte")
        selected=tot if mode==0 else plus/Pp if mode==1 and Pp>1e-14 else minus/Pm if mode==2 and Pm>1e-14 else np.zeros_like(xx)
        if len(ev):ax.hist(ev[:,0],bins=np.linspace(XMIN,XMAX,61),density=True,color=GREEN,alpha=.35,label="Trefferstatistik")
        ax.plot(xx,selected,c=GREEN,lw=2,label="Sollverteilung")
        ax.set(xlim=(XMIN,XMAX),ylim=(0,max(.38,ax.get_ylim()[1])));ax.set_title("Radiale Trefferverteilung · normiert",fontsize=10,color=INK);ax.legend(loc="upper right",fontsize=8)
        if mode and ((Pp if mode==1 else Pm)<1e-14):ax.text(.5,.5,"Kanal ohne Treffer",ha="center",transform=ax.transAxes,color=RED)
        self.read.set(f"Sichtbarkeit ohne Auswahl: {fmt(v*100,1)} %\nWegunterscheidbarkeit: {fmt(D*100,1)} %"+(f"\nKanal +: {fmt(Pp*100,1)} %, V = {fmt(vp*100,1)} %\nKanal −: {fmt(Pm*100,1)} %, V = {fmt(vm*100,1)} %" if self.analyzer.get() else "")+"\nP₃-Durchlass: gefiltertes Licht.\nDie Summe bleibt unverändert.")
        if immediate:self.canvas.draw()
        else:self.canvas.draw_idle()
if __name__=="__main__":
    import tkinter as tk
    root=tk.Tk();app=App(root);root.mainloop()
