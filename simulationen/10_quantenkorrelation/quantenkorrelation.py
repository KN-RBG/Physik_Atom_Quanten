import math,time,sys
import numpy as np
import matplotlib
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter
from matplotlib.patches import FancyArrowPatch,Rectangle,Circle
matplotlib.rcParams.update({'font.family':'DejaVu Sans','mathtext.fontset':'dejavusans','font.size':10,'axes.titlesize':11,'axes.labelsize':10})
BG='#f5f7fa'; INK='#203248'; BLUE='#246da3'; RED='#c83d42'; GREEN='#21815e'; GOLD='#c58b30'
def fmt(v,n=3):return f'{float(v):.{n}f}'.rstrip('0').rstrip('.').replace('.',',') or '0'
def tick(v,p):return fmt(v)
class App:
 def __init__(self,root):
  import tkinter as tk
  from tkinter import ttk
  from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
  self.root=root;self.tk=tk;self.ttk=ttk;root.title(TITLE);root.geometry('1280x760');root.minsize(1000,650);root.configure(bg=BG);root.option_add('*Font','{DejaVu Sans} 10')
  st=ttk.Style(root);st.theme_use('clam');st.configure('TFrame',background=BG);st.configure('TLabel',background=BG,foreground=INK);st.configure('TButton',padding=(4,3));st.configure('Primary.TButton',background=BLUE,foreground='white')
  head=tk.Frame(root,bg=BG,padx=12,pady=5);head.pack(fill='x');tk.Label(head,text=TITLE,bg=BG,fg=INK,font=('DejaVu Sans',19,'bold')).pack(anchor='w');tk.Label(head,text='Kursstufe JG1/JG2 · Atom- und Quantenphysik',bg=BG,fg='#536477').pack(anchor='w')
  body=ttk.Frame(root,padding=6);body.pack(fill='both',expand=True);body.grid_rowconfigure(0,weight=1);body.grid_columnconfigure(1,weight=1)
  self.left=ttk.Frame(body,width=270,padding=5);self.left.grid(row=0,column=0,sticky='nsew');self.left.pack_propagate(False)
  self.fig=Figure(figsize=(8,6),facecolor='white',layout='constrained');self.ax=[self.fig.add_subplot(2,2,i+1) for i in range(4)];self.canvas=FigureCanvasTkAgg(self.fig,master=body);self.canvas.get_tk_widget().grid(row=0,column=1,sticky='nsew');self.canvas.get_tk_widget().bind('<Configure>',lambda e:self.root.after_idle(self.resize),add='+')
  self.p={};self.fields={};self.sliders={};self.entries={};self.values={};self.limits={};self.sync=False;self.running=False;self.progress=1.;self.last=time.monotonic();self.pending=None
  self.controls=ttk.Frame(self.left);self.controls.pack(fill='x');self.build();self.draw();self.timer_id=root.after(70,self.timer);root.protocol('WM_DELETE_WINDOW',self.close)
 def resize(self):
  wid=self.canvas.get_tk_widget();w,h=wid.winfo_width(),wid.winfo_height()
  if w>30 and h>30 and (abs(self.fig.bbox.width-w)>1 or abs(self.fig.bbox.height-h)>1):self.fig.set_size_inches(w/self.fig.dpi,h/self.fig.dpi,forward=False);self.canvas.draw_idle()
 def label(self,parent,txt):
  from PIL import Image,ImageTk
  from matplotlib.mathtext import math_to_image
  from matplotlib.font_manager import FontProperties
  from io import BytesIO
  b=BytesIO();math_to_image('$'+txt+'$',b,prop=FontProperties(size=10),dpi=max(90,float(parent.winfo_fpixels('1i'))),format='png',color=INK);b.seek(0)
  img=ImageTk.PhotoImage(Image.open(b).convert('RGBA'),master=parent);w=self.tk.Label(parent,image=img,bg=BG,bd=0);w.image=img;w.pack(side='left')
 def row(self,k,desc,symbol,unit,lo,hi,step,d):
  tk,ttk=self.tk,self.ttk;self.p[k]=d;self.limits[k]=(lo,hi,step,d);fr=ttk.Frame(self.controls);fr.pack(fill='x',pady=2);lab=ttk.Frame(fr);lab.pack(fill='x');ttk.Label(lab,text=desc+' ').pack(side='left');self.label(lab,symbol);ttk.Label(lab,text=(' / '+unit) if unit else '').pack(side='left');b=ttk.Frame(fr);b.pack(fill='x');v=tk.DoubleVar(value=d);sv=tk.StringVar(value=fmt(d));self.values[k]=v;self.fields[k]=sv;sl=ttk.Scale(b,from_=lo,to=hi,variable=v,command=lambda x:self.change(k,float(x)));sl.pack(side='left',fill='x',expand=True);self.sliders[k]=sl;e=ttk.Entry(b,textvariable=sv,width=9,justify='right');e.pack(side='right');self.entries[k]=e;e.bind('<Return>',lambda ev:self.input(k));e.bind('<FocusOut>',lambda ev:self.input(k))
 def input(self,k):
  try:v=float(self.fields[k].get().replace(',','.'));assert math.isfinite(v)
  except (ValueError,AssertionError):v=self.p[k]
  self.change(k,v)
 def change(self,k,v):
  if self.sync:return
  lo,hi,step,d=self.limits[k];v=min(hi,max(lo,lo+round((v-lo)/step)*step));self.sync=True;self.p[k]=v;self.values[k].set(v);self.fields[k].set(fmt(v));self.sync=False;self.edited(k);self.request()
 def edited(self,k):pass
 def request(self):
  if self.pending is None:self.pending=self.root.after_idle(self.refresh)
 def refresh(self):self.pending=None;self.draw()
 def buttons(self):
  self.row('speed','Tempo','v_{\\mathrm{Anim}}','×',.25,2,.25,1.)
  bar=self.ttk.Frame(self.controls);bar.pack(fill='x',pady=4);self.play=self.ttk.Button(bar,text='Start',command=self.toggle,style='Primary.TButton',width=5);self.play.pack(side='left',expand=True,fill='x');self.begin=self.ttk.Button(bar,text='Anfang',command=self.rewind,width=6);self.begin.pack(side='left',expand=True,fill='x');self.reset_button=self.ttk.Button(bar,text='Startwerte',command=self.reset,width=9);self.reset_button.pack(side='left',expand=True,fill='x')
 def toggle(self):
  if self.progress>=1:self.progress=0
  self.running=not self.running;self.last=time.monotonic();self.play.configure(text='Pause' if self.running else 'Start');self.request()
 def rewind(self):self.running=False;self.progress=0;self.play.configure(text='Start');self.request()
 def reset(self):
  self.running=False;self.progress=1;self.play.configure(text='Start');self.sync=True
  for k,(_,_,_,d) in self.limits.items():self.p[k]=d;self.values[k].set(d);self.fields[k].set(fmt(d))
  self.sync=False;self.on_reset();self.request()
 def on_reset(self):pass
 def timer(self):
  now=time.monotonic()
  if self.running:
   self.progress=min(1,self.progress+min(.25,now-self.last)*self.p['speed']/3)
   if self.progress>=1:self.running=False;self.play.configure(text='Start')
   self.request()
  self.last=now;self.timer_id=self.root.after(70,self.timer)
 def close(self):
  self.root.after_cancel(self.timer_id)
  if self.pending:self.root.after_cancel(self.pending)
  self.root.destroy()
 def clear(self):
  for a in self.ax:a.clear();a.set_facecolor('white');a.xaxis.set_major_formatter(FuncFormatter(tick));a.yaxis.set_major_formatter(FuncFormatter(tick))
 def hint(self,txt):self.ttk.Label(self.controls,text=txt,wraplength=255,justify='left').pack(fill='x',pady=5)
TITLE='10 – Korrelation, Verschränkung und Bell'
MODES=('1 · Unabhängige Münzen','2 · Gleiche Münzen (vorab)','3 · Verschränkte Photonen','4 · Bell: lokales Beispiel','5 · Bell: Quantenmodell')
GUIDES=(
'1. Start: Zwei unabhängige Münzen. + und − sind die zwei möglichen Ergebnisse. Alle vier Paare sind gleich häufig. E ≈ 0: kein Zusammenhang. Wähle danach Schritt 2.',
'2. Beide erhalten vorab dieselbe zufällige Münzseite. Nur ++ und −−: perfekte Korrelation E = 1. Jede Station allein sieht 50 % +. Ist das schon Verschränkung? Nein! Vergleiche Schritt 3.',
'3. Photonenpaar im Zustand Φ+. Stelle A = 0° und B = 0°, 45°, 90° ein. Gleiche, unkorrelierte und entgegengesetzte Ergebnisse. Lokal bleiben je 50 %. Bell-Test: Schritt 4 und 5 vergleichen.',
'4. Jede Station wählt ihre Einstellung unabhängig. Lokales Beispiel: beide Antworten vorab gleich festgelegt. Vier E-Werte, |S| = 2. Die lokale Grenze 2 gilt für alle lokalen Vorabstrategien im Mittel.',
'5. Dieselben vier Winkelkombinationen; beide Stationen wählen sie unabhängig. Verschränkung ergibt |S| = 2√2 ≈ 2,828 > 2. Stichproben schwanken; lokal weiter 50 %, kein Signal.'
)
ANGLES=np.array([0,45,22.5,67.5])
SIGN=np.array([1,-1,1,1]) # E00-E01+E10+E11 with angles above

def probabilities(a,b):
 c=math.cos(math.radians(2*(a-b)));return np.array([1+c,1-c,1-c,1+c])/4

def simulate(rng,n,mode,a=0,b=0):
 if mode==0:return rng.integers(0,4,n),np.zeros(n,int)
 if mode==1:return rng.integers(0,2,n)*3,np.zeros(n,int)
 if mode==2:return rng.choice(4,n,p=probabilities(a,b)),np.zeros(n,int)
 # Equal probability independent settings; local responses all use shared random sign, not remote setting.
 group=rng.integers(0,4,n);u=rng.integers(0,2,n)
 if mode==3:return u*3,group
 l=ANGLES[group//2];r=ANGLES[2+group%2];same=rng.random(n)<(1+np.cos(np.deg2rad(2*(l-r))))/2
 return 2*u+np.where(same,u,1-u),group

def correlation(counts):
 s=np.sum(counts,axis=-1);return np.divide(counts[...,0]+counts[...,3]-counts[...,1]-counts[...,2],s,out=np.full(s.shape,np.nan),where=s>0)
class Simulation(App):
 def build(self):
  self.mode=0;self.mode_var=self.tk.StringVar(value=MODES[0]);self.mode_box=self.ttk.Combobox(self.controls,textvariable=self.mode_var,values=MODES,state='readonly');self.mode_box.pack(fill='x');self.mode_box.bind('<<ComboboxSelected>>',self.mode_changed)
  self.row('a','Analysator A',r'\alpha','°',0,180,.5,0);self.row('b','Analysator B',r'\beta','°',0,180,.5,22.5)
  preset=self.ttk.Frame(self.controls);preset.pack(fill='x');self.angle_buttons=[]
  for t,x in [('gleich',0),('45°',45),('90°',90)]:
   w=self.ttk.Button(preset,text=t,width=1,command=lambda x=x:self.set_angles(x));w.pack(side='left',expand=True,fill='x');self.angle_buttons.append(w)
  self.row('n','Messpaare','N','',20,5000,20,1000);self.buttons();self.new=self.ttk.Button(self.controls,text='Neue Zufallsstichprobe',command=self.new_sample);self.new.pack(fill='x')
  self.guide=self.tk.StringVar();self.ttk.Label(self.controls,textvariable=self.guide,wraplength=255,justify='left').pack(fill='x',pady=4)
  nav=self.ttk.Frame(self.controls);nav.pack(fill='x');self.prev=self.ttk.Button(nav,text='‹ Schritt',command=lambda:self.set_mode(self.mode-1));self.prev.pack(side='left',fill='x',expand=True);self.next=self.ttk.Button(nav,text='Schritt ›',command=lambda:self.set_mode(self.mode+1));self.next.pack(side='right',fill='x',expand=True)
  self.rng=np.random.default_rng();self.sample();self.mode_ui()
 def set_mode(self,mode):
  self.mode_var.set(MODES[min(4,max(0,mode))]);self.mode_changed()
 def set_angles(self,x):
  self.change('a',0);self.change('b',x)
 def sample(self):self.out,self.groups=simulate(self.rng,int(self.p['n']),self.mode,self.p['a'],self.p['b'])
 def new_sample(self):self.progress=1;self.sample();self.request()
 def mode_ui(self):
  for k in ('a','b'):
   st='normal' if self.mode==2 else 'disabled';self.entries[k].configure(state=st);self.sliders[k].configure(state=st)
  for w in self.angle_buttons:w.configure(state='normal' if self.mode==2 else 'disabled')
  self.prev.configure(state='normal' if self.mode>0 else 'disabled');self.next.configure(state='normal' if self.mode<4 else 'disabled');self.guide.set(GUIDES[self.mode])
 def mode_changed(self,e=None):self.mode=MODES.index(self.mode_var.get());self.mode_ui();self.new_sample()
 def edited(self,k):
  if k!='speed' and hasattr(self,'rng'):self.new_sample()
 def on_reset(self):self.mode=0;self.mode_var.set(MODES[0]);self.mode_ui();self.sample()
 def draw(self):
  self.clear();a,b,c,d=self.ax;N=int(len(self.out)*self.progress);o=self.out[:N];g=self.groups[:N];counts=np.bincount(o,minlength=4);p=counts/max(1,N)
  a.axis('off');a.set_xlim(0,1);a.set_ylim(0,1);a.set_aspect('equal',adjustable='box');a.set_title('Zwei getrennte Messstationen A und B')
  a.add_patch(Circle((.5,.7),.056,color=GOLD));a.text(.5,.82,'Paarquelle' if self.mode>=2 else 'Münzpaar',ha='center');a.annotate('',(.19,.7),(.43,.7),arrowprops={'arrowstyle':'->','color':BLUE});a.annotate('',(.81,.7),(.57,.7),arrowprops={'arrowstyle':'->','color':BLUE});a.text(.19,.52,'A',ha='center');a.text(.81,.52,'B',ha='center')
  if self.mode>=2:
   x,y=(self.p['a'],self.p['b']) if self.mode==2 else (ANGLES[g[-1]//2],ANGLES[2+g[-1]%2]) if N else (0,22.5)
   for pos,val in zip((.19,.81),(x,y)):
    rr=math.radians(val);a.plot([pos-.11*math.cos(rr),pos+.11*math.cos(rr)],[.7-.11*math.sin(rr),.7+.11*math.sin(rr)],lw=5,color=INK);a.text(pos,.42,fmt(val)+'°',ha='center')
  a.text(.5,.18,'Letztes Paar: '+(('+' if o[-1]//2==0 else '−')+' / '+('+' if o[-1]%2==0 else '−') if N else '–'),ha='center',fontsize=12);a.text(.5,.06,f'Gemessen: {N} von {len(self.out)}',ha='center')
  expect=np.array([.25]*4) if self.mode==0 else np.array([.5,0,0,.5]) if self.mode in (1,3) else probabilities(self.p['a'],self.p['b']) if self.mode==2 else np.mean([probabilities(x,y) for x in ANGLES[:2] for y in ANGLES[2:]],axis=0)
  xx=np.arange(4);b.bar(xx-.17,p,.34,color=BLUE,label='Stichprobe');b.bar(xx+.17,expect,.34,color=GOLD,label='Sollwert');b.set_xticks(xx,['++','+−','−+','−−']);b.set_ylim(0,.62);b.set_ylabel('Relative Häufigkeit');b.legend(fontsize=8);b.set_title('Gemeinsame Ergebnisse')
  marginal=[p[0]+p[1],p[0]+p[2]];c.bar([0,1],marginal,color=[BLUE,GREEN]);c.axhline(.5,color=GOLD,ls='--',label='Sollwert 0,5');c.set_xticks([0,1],['A: +','B: +']);c.set_ylim(0,1);c.set_title('Stationen einzeln: Anteil +');c.set_ylabel('Relative Häufigkeit');c.legend(fontsize=8)
  if self.mode>=3:
   cnt=np.zeros((4,4),int);np.add.at(cnt,(g,o),1);ee=correlation(cnt);theory=np.ones(4) if self.mode==3 else np.cos(np.deg2rad(2*(ANGLES[np.arange(4)//2]-ANGLES[2+np.arange(4)%2])));S=np.sum(ee*SIGN);d.bar(xx-.17,np.nan_to_num(ee),.34,color=BLUE,label='Stichprobe');d.bar(xx+.17,theory,.34,color=GOLD,label='Soll');d.set_xticks(xx,['00\n0°/22,5°','01\n0°/67,5°','10\n45°/22,5°','11\n45°/67,5°'],fontsize=8);d.legend(fontsize=8,loc='lower right');d.set_ylim(-1.1,1.1);d.set_ylabel(r'$E_{ij}$');d.set_title(r'$S=E_{00}-E_{01}+E_{10}+E_{11}$'+'\n'+r'$|S|$ = '+(fmt(abs(S)) if np.isfinite(S) else '–')+'; Soll '+fmt(abs(np.dot(theory,SIGN)))+'; Grenze 2',fontsize=10)
  else:
   d.set_title('Korrelation der Ergebnisse');v=correlation(counts)
   if self.mode==2:
    z=np.linspace(0,180,361);d.plot(z,np.cos(np.deg2rad(2*z)),color=GOLD,label='Verschränkt: Soll');d.plot(z,np.ones_like(z),color='#788b9e',ls='--',label='Münzen aus Schritt 2');d.scatter([abs(self.p['a']-self.p['b'])],[v],color=BLUE,label='Stichprobe');d.set_xlabel(r'$|\alpha-\beta|$ / °');d.set_ylabel(r'$E$')
   else:
    d.bar([-.18],[v if np.isfinite(v) else 0],.34,color=BLUE,label='Stichprobe');d.bar([.18],[0 if self.mode==0 else 1],.34,color=GOLD,label='Soll');d.text(-.18,min(.86,max(-.86,v+.06)) if np.isfinite(v) else .06,fmt(v) if np.isfinite(v) else '–',ha='center',fontsize=9);d.text(.18,.06 if self.mode==0 else .85,fmt(0 if self.mode==0 else 1),ha='center',fontsize=9);d.set_xlim(-.65,.65);d.set_xticks([0],['Münzpaare']);d.set_ylabel(r'$E=P_{\mathrm{gleich}}-P_{\mathrm{ungleich}}$')
   d.set_ylim(-1.1,1.1);d.legend(fontsize=8,loc='upper center' if self.mode==2 else 'lower right');d.grid(axis='y',alpha=.3)
  self.canvas.draw()
if __name__=='__main__':
 import tkinter as tk
 root=tk.Tk();Simulation(root);root.mainloop()
