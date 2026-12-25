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
TITLE='16 – Elektronenkonfiguration und Übergangsregeln'
ELEMENTS='H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr'.split()
ORDER=[(1,0),(2,0),(2,1),(3,0),(3,1),(4,0),(3,2),(4,1)]
LETTERS='spdf'
def configuration(Z):
 if not 1<=Z<=36:raise ValueError('Z')
 left=Z;out={}
 for n,l in ORDER:
  x=min(left,2*(2*l+1));out[n,l]=x;left-=x
 if Z in (24,29):out[4,0]-=1;out[3,2]+=1
 return out

def orbital_occupancy(l,k):
 g=2*l+1
 if not 0<=k<=2*g:raise ValueError('capacity')
 return [(int(i<k),int(i<k-g)) for i in range(g)]
def valid(n,l,m):return 1<=n and 0<=l<n and -l<=m<=l
def transition(i,f):
 if not valid(*i) or not valid(*f):return None,False,'Ungültige Quantenzahlen'
 E=13.605693122994*(1/i[0]**2-1/f[0]**2)
 if abs(E)<1e-14:return E,False,'Entartet: keine Photonenergie'
 allowed=abs(f[1]-i[1])==1 and abs(f[2]-i[2])<=1
 return E,allowed,'E1-Regel erfüllt' if allowed else 'E1-Regel nicht erfüllt'
class Simulation(App):
 def build(self):
  tk,ttk=self.tk,self.ttk
  self.mode=tk.StringVar(value='elements')
  ttk.Label(self.controls,text='Modell wählen',font=('DejaVu Sans',11,'bold')).pack(anchor='w')
  self.mode_buttons={}
  for key,caption in [('elements','Elemente (Z = 1–36)'),('hydrogen','H-Atom: Übergänge (Z = 1)')]:
   button=ttk.Radiobutton(self.controls,text=caption,variable=self.mode,value=key,command=self.mode_changed)
   button.pack(anchor='w',pady=2);self.mode_buttons[key]=button
  ttk.Separator(self.controls).pack(fill='x',pady=6)
  shared=self.controls
  self.mode_area=ttk.Frame(shared);self.mode_area.pack(fill='x')
  self.mode_frames={key:ttk.Frame(self.mode_area) for key in ('elements','hydrogen')}
  self.controls=self.mode_frames['elements']
  self.element_heading=ttk.Label(self.controls,text='Grundzustand des Atoms',font=('DejaVu Sans',10,'bold'));self.element_heading.pack(anchor='w',pady=(3,2))
  self.row('Z','Ordnungszahl','Z','',1,36,1,6)
  self.element_name=tk.StringVar();ttk.Label(self.controls,textvariable=self.element_name,font=('DejaVu Sans',10,'bold')).pack(anchor='w',pady=2)
  self.hint('Wähle die Ordnungszahl. Start blendet die Elektronenbesetzung bis zum Zielzustand ein. Die Aufbaufolge ist keine maßstäbliche Energieachse.')
  self.controls=self.mode_frames['hydrogen']
  ttk.Label(self.controls,text='Wasserstoff: Anfangszustand',font=('DejaVu Sans',11,'bold')).pack(anchor='w',pady=(2,0))
  for k,desc,sym,lo,hi,val in [('ni','Hauptquantenzahl',r'n_\mathrm{i}',1,5,3),('li','Bahndrehimpuls',r'l_\mathrm{i}',0,4,1),('mi','Magnetquantenzahl',r'm_{l,\mathrm{i}}',-4,4,0)]:self.row(k,desc,sym,'',lo,hi,1,val)
  ttk.Label(self.controls,text='Wasserstoff: Endzustand',font=('DejaVu Sans',11,'bold')).pack(anchor='w',pady=(4,0))
  for k,desc,sym,lo,hi,val in [('nf','Hauptquantenzahl',r'n_\mathrm{f}',1,5,2),('lf','Bahndrehimpuls',r'l_\mathrm{f}',0,4,0),('mf','Magnetquantenzahl',r'm_{l,\mathrm{f}}',-4,4,0)]:self.row(k,desc,sym,'',lo,hi,1,val)
  self.controls=shared;self.buttons()
  self.edited('Z');self.mode_changed()
 def mode_changed(self):
  # Changing the model never transfers the selected element into the H-atom formula.
  # Keep both model parameter sets, but stop the previous visualization.
  self.running=False;self.progress=1.;self.play.configure(text='Start')
  for frame in self.mode_frames.values():frame.pack_forget()
  self.mode_frames[self.mode.get()].pack(fill='x')
  self.fig.clear()
  self.ax=[self.fig.add_subplot(1,2,j+1) for j in range(2)]
  self.request()
 def edited(self,k):
  # Clamp dependent quantum numbers on every edit, including direct entry.
  self.sync=True
  for suf in ('i','f'):
   n=int(self.p['n'+suf]);l=min(n-1,int(self.p['l'+suf]));m=max(-l,min(l,int(self.p['m'+suf])))
   for key,val,lo,hi in [('l'+suf,l,0,n-1),('m'+suf,m,-l,l)]:
    _,_,step,d=self.limits[key];self.limits[key]=(lo,hi,step,d);self.sliders[key].configure(from_=lo,to=hi);self.p[key]=val;self.values[key].set(val);self.fields[key].set(fmt(val))
  self.sync=False
  Z=int(self.p['Z']);self.element_name.set(f'Element: {ELEMENTS[Z-1]} · {Z} Elektronen')
 def on_reset(self):self.edited('Z')
 def draw(self):
  self.clear();a,b=self.ax
  if self.mode.get()=='elements':self.draw_elements(a,b)
  else:self.draw_hydrogen(a,b)
  self.canvas.draw()
 def draw_elements(self,a,b):
  Z=int(self.p['Z']);cfg=configuration(Z)
  a.set_title('Orbitalbesetzung: '+ELEMENTS[Z-1]+r' ($Z='+str(Z)+'$)');a.axis('off');a.set_xlim(0,7);a.set_ylim(-.95,8.5)
  left=math.floor(Z*self.progress+1e-9)
  for j,((n,l),k) in enumerate(cfg.items()):
   yy=.6+j;g=2*l+1;a.text(.05,yy,f'{n}{LETTERS[l]}',va='center');occ=orbital_occupancy(l,min(k,left));left=max(0,left-k)
   for idx,(u,v) in enumerate(occ):
    xx=1.1+idx*.9;a.add_patch(Rectangle((xx,yy-.35),.76,.7,edgecolor='#a0b0ba',facecolor='#f5f7fa'))
    if u:a.annotate('',(xx+.25,yy+.27),(xx+.25,yy-.26),arrowprops={'arrowstyle':'-|>','color':BLUE,'lw':1.4})
    if v:a.annotate('',(xx+.52,yy-.27),(xx+.52,yy+.26),arrowprops={'arrowstyle':'-|>','color':RED,'lw':1.4})
   a.text(6.35,yy,str(k),ha='center',va='center')
  a.annotate('',(5.7,8.),(5.7,.1),arrowprops={'arrowstyle':'->','color':'#536477','lw':1.});a.text(5.6,4.2,'Aufbaufolge',rotation=90,ha='right',va='center',color='#536477',fontsize=8);a.text(6.35,8.15,'Ziel',ha='center',fontsize=8);a.text(.05,-.72,'Max. 2 Elektronen je Orbital (Spin ↑↓).',fontsize=8)
  shell=[sum(k for (n,l),k in cfg.items() if n==j) for j in range(1,5)];b.bar([1,2,3,4],shell,color=BLUE);b.set_xticks([1,2,3,4]);b.set_xlabel(r'$n$');b.set_ylabel('Elektronenzahl');b.set_title('Schalenbesetzung (Ziel)');b.set_ylim(0,23)
  forms=[f'{n}\\mathrm{{{LETTERS[l]}}}^{{{k}}}' for (n,l),k in cfg.items() if k]
  # Long configurations wrap without shrinking the whole diagram.
  text='\n'.join('$'+r'\;'.join(forms[j:j+4])+'$' for j in range(0,len(forms),4))
  b.text(.5,.95,text,transform=b.transAxes,ha='center',va='top',fontsize=10)
 def draw_hydrogen(self,c,d):
  i=tuple(int(self.p[k]) for k in ('ni','li','mi'));f=tuple(int(self.p[k]) for k in ('nf','lf','mf'));E,ok,msg=transition(i,f)
  c.set_title(r'Energieniveaus – Wasserstoff ($Z=1$)');c.set_xlim(0,1);c.set_xticks([]);c.set_ylabel(r'$E$ / eV');c.set_ylim(-14.6,2.7)
  for n in range(1,6):
   en=-13.605693122994/n**2;c.hlines(en,.12,.88,color='#9aabb7');c.annotate(r'$n='+str(n)+'$',(.12,en),(.015,{1:-13.6,2:-3.4,3:-1.7,4:.65,5:2.05}[n]),va='center',fontsize=8,arrowprops=dict(arrowstyle='-',color='#9aabb7',lw=.6))
  c.axhline(0,color=INK,ls='--');c.text(.97,.1,'Ionisation',ha='right',va='bottom',fontsize=8)
  ei=-13.605693122994/i[0]**2;ef=-13.605693122994/f[0]**2;c.scatter([.35,.65],[ei,ef],color=[BLUE,RED],zorder=4);c.text(.27,ei,'i',ha='right',va='center');c.text(.72,ef,'f',ha='left',va='center')
  if E and ok and self.progress>0:
   end=(.35+.3*self.progress,ei+(ef-ei)*self.progress)
   c.annotate('',end,(.35,ei),arrowprops={'arrowstyle':'-|>','color':GREEN,'lw':2})
  d.axis('off');d.set_title('E1-Übergangsregel');lines=[r'$(n_i,l_i,m_{l,i})=('+','.join(map(str,i))+')$',r'$(n_f,l_f,m_{l,f})=('+','.join(map(str,f))+')$',r'$\Delta l='+str(f[1]-i[1])+r'\quad\Delta m_l='+str(f[2]-i[2])+'$',r'$\Delta l=\pm1\quad\Delta m_l=0,\pm1$',msg,('Absorption' if E>0 and ok else 'Emission' if E<0 and ok else 'Energiedifferenz')+': '+fmt(abs(E),5)+' eV' if E is not None else '–','Spin unverändert.','E1-Regeln sind keine Übergangsraten.','Nur H-Atom; Ionisation separat.','Pfeil: Schema, keine Elektronenbahn.']
  for j,line in enumerate(lines):d.text(.03,.91-j*.095,line,transform=d.transAxes,color=GREEN if j==4 and ok else RED if j==4 else INK,fontsize=10)
if __name__=='__main__':
 import tkinter as tk
 root=tk.Tk();Simulation(root);root.mainloop()
