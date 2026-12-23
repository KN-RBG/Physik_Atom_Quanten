#!/usr/bin/env python3
"""QM19 – BB84-Quantenkryptografie. Ausschließlich didaktische Simulation.
Kein echtes Kryptosystem, kein realer Schlüsselaustausch, kein Netzwerk.
"""
import math,time
import numpy as np
import matplotlib
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter,MaxNLocator
from matplotlib.patches import Circle,Rectangle
matplotlib.rcParams.update({"font.family":"DejaVu Sans","mathtext.fontset":"dejavusans","font.size":10,
                            "axes.titlesize":11,"axes.labelsize":10,"figure.dpi":100})
NAVY="#16384d";INK="#253946";BLUE="#246da3";RED="#c83d42";GREEN="#21815e";GOLD="#bb751b";GRAY="#6e8492"
LIGHT="#f1f6fa";BG="#e8eff4";GRID="#d9e3eb"
DEFAULT={"eve":0.,"sample":10.,"speed":1.}
SPEC=(("eve","Eve fängt ab","","%",0,100,5),("sample","Stichprobe","","%",1,50,1),("speed","Tempo","","×",.25,4,.25))
MAX_EVENTS=50000
def fmt(v,n=3):
    if not math.isfinite(float(v)):return "–"
    if abs(v)<5e-14:v=0.
    raw=f"{v:.{n}f}";return (raw.rstrip("0").rstrip(".") if n else raw).replace(".",",") or "0"
def angle(basis,bit):return 45*basis+90*bit
def probabilities(prep_basis,prep_bit,measurement_basis):
    # probability of bit 0/1 in two orthogonal polarizations via Malus.
    q=math.radians(angle(prep_basis,prep_bit)-angle(measurement_basis,0));p=math.cos(q)**2
    return p,1-p
def measure(rng,pb,bit,mb):
    """Vectorized exact projective measurement. Same basis deterministic."""
    pb=np.asarray(pb);bit=np.asarray(bit);mb=np.asarray(mb)
    return np.where(pb==mb,bit,rng.integers(0,2,size=np.broadcast(pb,bit,mb).shape))
def choice(rng,n,v):
    return rng.integers(0,2,n) if v is None else np.full(n,v,int)
def simulate(rng,n,eve_fraction=0.,abit=None,abase=None,bbase=None):
    """Columns A bit, A basis, B basis, intercepted, E basis, E bit, B bit."""
    ab=choice(rng,n,abit);aa=choice(rng,n,abase);ba=choice(rng,n,bbase)
    intercepted=rng.random(n)<eve_fraction;ea=choice(rng,n,None);eb=measure(rng,aa,ab,ea)
    bb=measure(rng,np.where(intercepted,ea,aa),np.where(intercepted,eb,ab),ba)
    return np.column_stack((ab,aa,ba,intercepted.astype(int),np.where(intercepted,ea,-1),np.where(intercepted,eb,-1),bb)).astype(int)
def statistics(events):
    if not len(events):return dict(total=0,sift=0,errors=0,qber=math.nan)
    m=events[:,1]==events[:,2];e=(events[:,0]!=events[:,6])&m
    return dict(total=len(events),sift=int(m.sum()),errors=int(e.sum()),qber=float(e.sum()/m.sum()) if m.sum() else math.nan)
def disclosed(rng,events,fraction):
    ids=np.flatnonzero(events[:,1]==events[:,2])
    if not len(ids):return np.array([],int)
    return rng.choice(ids,min(len(ids),max(1,round(len(ids)*fraction))),replace=False)
def sample_qber(events,ids):
    return float(np.mean(events[ids,0]!=events[ids,6])) if len(ids) else math.nan
def expected_sift(abase,bbase):
    return .5 if abase is None or bbase is None else float(abase==bbase)
class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.tk,self.ttk,self.root=tk,ttk,root
        root.title("19 – BB84-Quantenkryptografie");root.geometry("1280x800");root.minsize(910,650)
        root.configure(bg=BG);root.option_add("*Font","{DejaVu Sans} 10")
        st=ttk.Style(root);st.theme_use("clam")
        for cl in ("TFrame","TLabel","TCheckbutton","TRadiobutton"):st.configure(cl,background=LIGHT,foreground=INK)
        st.configure("Horizontal.TScale",background=BLUE,troughcolor="#d6e5ee",sliderlength=19)
        st.configure("TButton",padding=(5,3));st.configure("Primary.TButton",background=BLUE,foreground="white")
        head=tk.Frame(root,bg=NAVY,padx=12,pady=5);head.pack(fill="x")
        tk.Label(head,text="Physik-Simulationen",bg=NAVY,fg="#d2e3ef",font=("DejaVu Sans",9)).pack(anchor="w")
        tk.Label(head,text="19 – BB84-Quantenkryptografie",bg=NAVY,fg="white",font=("DejaVu Sans",15,"bold")).pack(anchor="w")
        tk.Label(head,text="Kursstufe JG1/JG2 · Quantenphysik · Didaktisches Modell: Basisvergleich und Fehlerquote",bg=NAVY,fg="#d2e3ef",font=("DejaVu Sans",9)).pack(anchor="w")
        body=ttk.Frame(root,padding=6);body.pack(fill="both",expand=True);body.grid_rowconfigure(0,weight=1);body.grid_columnconfigure(1,weight=1)
        self.left=ttk.Frame(body,padding=4,width=260);self.left.grid(row=0,column=0,sticky="nsew");self.left.pack_propagate(False)
        self.fig=Figure(figsize=(8,6),facecolor="white",layout="constrained")
        gs=self.fig.add_gridspec(2,2,height_ratios=[1,1.22],width_ratios=[1.2,1]);self.sketch=self.fig.add_subplot(gs[0,0]);self.stat=self.fig.add_subplot(gs[0,1]);self.table=self.fig.add_subplot(gs[1,:])
        self.canvas=FigureCanvasTkAgg(self.fig,master=body);self.canvas.get_tk_widget().grid(row=0,column=1,sticky="nsew",padx=(6,0))
        self.canvas.get_tk_widget().bind("<Configure>",lambda e:root.after_idle(self.resize),add="+")
        self.p=dict(DEFAULT);self.pending=None;self.syncing=False;self.running=False;self.rng=np.random.default_rng();self.events=np.empty((0,7),int);self.sample_ids=np.array([],int)
        self.ab=tk.StringVar(value="Zufall");self.aa=tk.StringVar(value="Zufall");self.ba=tk.StringVar(value="Zufall");self.msg=tk.StringVar(value="")
        for label,var,options,key in [("Alice: Bit",self.ab,("Zufall","0","1"),"abit"),("Alice: Basis",self.aa,("Zufall","Z (+)","X (×)"),"abase"),("Bob: Basis",self.ba,("Zufall","Z (+)","X (×)"),"bbase")]:
            ttk.Label(self.left,text=label,font=("DejaVu Sans",9)).pack(anchor="w");cb=ttk.Combobox(self.left,textvariable=var,values=options,state="readonly");cb.pack(fill="x");cb.bind("<<ComboboxSelected>>",lambda e:self.clear());setattr(self,key+"_box",cb)
        self.values={};self.fields={};self.sliders={};self.entries={}
        for spec in SPEC:self.add_row(*spec)
        row=ttk.Frame(self.left);row.pack(fill="x",pady=(5,1))
        self.one_btn=ttk.Button(row,text="1 Photon",width=8,command=lambda:self.add(1));self.one_btn.pack(side="left",expand=True,fill="x",padx=1)
        self.series_btn=ttk.Button(row,text="+100",width=8,command=lambda:self.add(100));self.series_btn.pack(side="left",expand=True,fill="x",padx=1)
        self.large_btn=ttk.Button(row,text="+1000",width=8,command=lambda:self.add(1000));self.large_btn.pack(side="left",expand=True,fill="x",padx=1)
        row=ttk.Frame(self.left);row.pack(fill="x",pady=1)
        self.play=ttk.Button(row,text="Start",command=self.toggle,width=8,style="Primary.TButton");self.play.pack(side="left",expand=True,fill="x",padx=1)
        self.clear_btn=ttk.Button(row,text="Daten löschen",command=self.clear,width=13);self.clear_btn.pack(side="left",expand=True,fill="x",padx=1)
        self.sample_btn=ttk.Button(self.left,text="Stichprobe offenlegen",command=self.reveal);self.sample_btn.pack(fill="x",pady=2)
        self.reset_btn=ttk.Button(self.left,text="Startwerte",command=self.reset);self.reset_btn.pack(fill="x",pady=1)
        ttk.Label(self.left,textvariable=self.msg,foreground=RED,wraplength=246,font=("DejaVu Sans",9)).pack(anchor="w")
        self.read=tk.StringVar();ttk.Label(self.left,textvariable=self.read,wraplength=246,justify="left",foreground=INK,font=("DejaVu Sans",9)).pack(anchor="w",pady=(4,0))
        self.draw();root.after(90,self.timer);root.protocol("WM_DELETE_WINDOW",root.destroy)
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
    def selections(self):
        return (None if self.ab.get()=="Zufall" else int(self.ab.get()),None if self.aa.get()=="Zufall" else int(self.aa.get().startswith("X")),None if self.ba.get()=="Zufall" else int(self.ba.get().startswith("X")))
    def change(self,k,v):
        self.msg.set("");old=self.p[k];self.p[k]=v;self.sync(k,v)
        if abs(old-v)<1e-12:return
        if k=="eve":self.clear()
        elif k=="sample":self.sample_ids=np.array([],int)
        self.request_draw()
    def pause(self):
        self.running=False;self.play.config(text="Start")
    def clear(self):
        self.pause();self.events=np.empty((0,7),int);self.sample_ids=np.array([],int);self.msg.set("");self.request_draw()
    def reset(self):
        self.p=dict(DEFAULT)
        for k,v in self.p.items():self.sync(k,v)
        self.ab.set("Zufall");self.aa.set("Zufall");self.ba.set("Zufall");self.clear()
    def add(self,n):
        n=min(n,MAX_EVENTS-len(self.events))
        if n>0:
            self.events=np.concatenate((self.events,simulate(self.rng,n,self.p["eve"]/100,*self.selections())))
            self.sample_ids=np.array([],int)
        if len(self.events)>=MAX_EVENTS:self.pause();self.msg.set("50 000 Photonen erreicht – bitte löschen.")
        self.request_draw()
    def reveal(self):
        self.pause();self.sample_ids=disclosed(self.rng,self.events,self.p["sample"]/100);self.request_draw()
    def toggle(self):
        if self.running:self.pause()
        else:self.running=True;self.play.config(text="Pause")
    def request_draw(self):
        if self.pending is None:self.pending=self.root.after_idle(self.draw)
    def timer(self):
        if self.running:
            self.add(max(1,round(10*self.p["speed"])))
            if self.pending is not None:self.root.after_cancel(self.pending);self.pending=None
            self.draw(immediate=True)
        self.root.after(90,self.timer)
    def common(self,ax,xlabel=None,ylabel=None):
        ax.clear();ax.set_facecolor("white");ax.tick_params(colors=INK,labelsize=9)
        for s in ax.spines.values():s.set_color(GRID)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v,p:fmt(v,2)));ax.yaxis.set_major_formatter(FuncFormatter(lambda v,p:fmt(v,2)))
        ax.xaxis.set_major_locator(MaxNLocator(7));ax.yaxis.set_major_locator(MaxNLocator(5))
        if xlabel:ax.set_xlabel(xlabel,color=INK)
        if ylabel:ax.set_ylabel(ylabel,color=INK)
        ax.grid(color=GRID,alpha=.7)
    def draw(self,immediate=False):
        self.pending=None;s=statistics(self.events);last=self.events[-1] if len(self.events) else None
        ax=self.sketch;self.common(ax);ax.set_axis_off();ax.set(xlim=(0,8),ylim=(0,5));ax.set_aspect("equal",adjustable="box")
        def pol(x,y,theta,col):
            ax.add_patch(Circle((x,y),.6,fc="white",ec=col,lw=2));t=math.radians(theta);dx=.46*math.cos(t);dy=.46*math.sin(t)
            ax.plot([x-dx,x+dx],[y-dy,y+dy],c=col,lw=3)
        def basis(b):return "Z (+)" if b==0 else "X (×)"
        ax.text(1.05,4.35,"Alice",color=BLUE,ha="center",weight="bold");ax.text(4,4.35,"Eve",color=RED,ha="center",weight="bold");ax.text(6.95,4.35,"Bob",color=GREEN,ha="center",weight="bold")
        if last is None:
            ax.text(4,2.5,"Noch kein Photon gesendet",ha="center",color=GRAY)
        else:
            ab,aa,ba,inter,ea,eb,bb=map(int,last);pol(1.05,2.9,angle(aa,ab),BLUE)
            ax.text(1.05,1.85,f"{basis(aa)} · Bit {ab}",ha="center",fontsize=9,color=BLUE)
            ax.annotate("",xy=(3.25,2.9),xytext=(1.75,2.9),arrowprops=dict(arrowstyle="->",color=INK))
            if inter:
                pol(4,2.9,angle(ea,eb),RED);ax.text(4,1.85,f"{basis(ea)} · Bit {eb}",ha="center",fontsize=9,color=RED)
                ax.text(4,1.35,"misst, sendet neu",ha="center",fontsize=8,color=RED)
            else:ax.text(4,2.9,"kein Abfangen",ha="center",fontsize=9,color=GRAY)
            ax.annotate("",xy=(6.25,2.9),xytext=(4.75,2.9),arrowprops=dict(arrowstyle="->",color=INK));pol(6.95,2.9,angle(ba,bb),GREEN)
            ax.text(6.95,1.85,f"{basis(ba)} · Bit {bb}",ha="center",fontsize=9,color=GREEN)
            verdict="Basis verschieden: verwerfen" if aa!=ba else "Basis gleich: Bit behalten" if ab==bb else "Basis gleich: Bitfehler"
            ax.text(4,.55,verdict,ha="center",color=RED if aa==ba and ab!=bb else GREEN if aa==ba else GRAY,fontsize=10)
        ax.set_title("Letzter Durchgang · Polarisation und Messung",fontsize=10,color=INK)
        ax=self.stat;self.common(ax,ylabel="Anteil / %")
        ax.set_ylim(0,105);ax.set_xlim(-.6,2.6);ax.set_xticks([0,1,2]);ax.set_xticklabels(["Basen\ngleich","QBER\n(Modell)","QBER\n(Stichprobe)"],fontsize=8)
        vals=[100*s["sift"]/s["total"] if s["total"] else math.nan,100*s["qber"],100*sample_qber(self.events,self.sample_ids)]
        _,aa,ba=self.selections();expected=[100*expected_sift(aa,ba),self.p["eve"]/4]
        for j,v in enumerate(vals):
            if math.isfinite(v):ax.bar(j,v,width=.60,color=[BLUE,RED,GOLD][j]);ax.text(j,min(101,v+4),fmt(v,1)+" %",ha="center",fontsize=9)
            else:ax.text(j,3,"–",ha="center",color=GRAY)
        for j,v in enumerate(expected):ax.plot([j-.3,j+.3],[v,v],c=INK,ls="--",lw=1.5)
        ax.set_title("Statistik · gestrichelt: Erwartungswert",fontsize=10,color=INK)
        ax=self.table;self.common(ax);ax.set_axis_off();ax.set_title("Basisabgleich (letzte 12 Photonen; Modellbeobachter)",fontsize=10,color=INK)
        recent=self.events[-12:];ids=list(range(len(self.events)-len(recent),len(self.events)));revealed=set(map(int,self.sample_ids))
        def cellbasis(v):return "Z" if v==0 else "X"
        values=[];colors=[]
        for i,row in zip(ids,recent):
            ab,aa,ba,inter,ea,eb,bb=map(int,row);same=aa==ba;err=same and ab!=bb
            values.append([str(i+1),f"{ab} / {cellbasis(aa)}",f"{angle(aa,ab)}°",f"{eb} / {cellbasis(ea)}" if inter else "–",f"{bb} / {cellbasis(ba)}","ja" if same else "nein","Fehler" if err else "ja" if same else "–","offen" if i in revealed else "–"])
            colors.append(["#f2f6f9"]*5+["#dff0e7" if same else "#f0f0f0","#f8dedf" if err else "#dff0e7" if same else "#f0f0f0","#fcf0d7" if i in revealed else "#f2f6f9"])
        while len(values)<12:values.append(["–"]*8 if not values else [""]*8);colors.append(["white"]*8)
        tab=ax.table(cellText=values,cellColours=colors,colLabels=["Nr.","Alice Bit/Basis","Polarisation","Eve Bit/Basis","Bob Bit/Basis","Abgleich","Bit korrekt?","Stichprobe"],colColours=["#dce9f1"]*8,bbox=(0,.03,1,.92),cellLoc="center",colWidths=[.065,.16,.13,.16,.16,.105,.12,.10])
        tab.auto_set_font_size(False);tab.set_fontsize(8)
        for c in tab.get_celld().values():c.set_edgecolor(GRID)
        self.read.set(f"{s['total']} gesendet · {s['sift']} gleiche Basis\nQBER Modell: {fmt(s['qber']*100,1)} %\nStichprobe: {len(self.sample_ids)} offen · {fmt(sample_qber(self.events,self.sample_ids)*100,1)} % Fehler\nBehalten (nicht offengelegt): {s['sift']-len(self.sample_ids)} Bit")
        if immediate:self.canvas.draw()
        else:self.canvas.draw_idle()
if __name__=="__main__":
    import tkinter as tk
    root=tk.Tk();app=App(root);root.mainloop()
