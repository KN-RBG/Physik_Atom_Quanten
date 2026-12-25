import math,time,sys
import numpy as np
import matplotlib
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter
from matplotlib.patches import FancyArrowPatch,Rectangle,Circle,Arc
from matplotlib.lines import Line2D
matplotlib.rcParams.update({'font.family':'DejaVu Sans','mathtext.fontset':'dejavusans','font.size':10,'axes.titlesize':11,'axes.labelsize':10})
BG='#f5f7fa'; INK='#203248'; BLUE='#246da3'; RED='#c83d42'; GREEN='#21815e'; GOLD='#c58b30'
def fmt(v,n=3):return f'{float(v):.{n}f}'.rstrip('0').rstrip('.').replace('.',',') or '0'
def tick(v,p):return fmt(v)
def mathnum(v,n=5):
 if v!=0 and abs(v)<10**(-n):
  exp=math.floor(math.log10(abs(v)))
  return fmt(v/10**exp,3).replace(',','{,}')+r'\cdot10^{'+str(exp)+'}'
 return fmt(v,n).replace(',','{,}')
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
  lo,hi,step,d=self.limits[k];v=min(hi,max(lo,lo+round((v-lo)/step)*step));old=self.p[k];self.sync=True;self.p[k]=v;self.values[k].set(v);self.fields[k].set(fmt(v));self.sync=False
  if v!=old:self.edited(k)
  self.request()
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
TITLE='04 – Compton-Effekt'
HC=1239841.9843320026 # eV pm
M=510998.95069 # eV
LC=HC/M

def scatter(w,b):
 b=np.deg2rad(b); wp=w+2*LC*np.sin(b/2)**2;e=HC/w; ep=HC/wp
 px=e-ep*np.cos(b);py=-ep*np.sin(b);p=np.hypot(px,py);T=p*p/(np.hypot(M,p)+M)
 return wp,e,ep,T,px,py
class Simulation(App):
 def build(self):
  self.row('w','Wellenlänge',r'\lambda','pm',1,1000,1,25);self.row('b','Streuwinkel',r'\beta','°',0,180,1,90);self.buttons()
  for color,desc,symbol in [(BLUE,'Einfallendes Photon',r'\vec p'),(GREEN,'Gestreutes Photon',r'\vec p^{\,\prime}'),(RED,'Elektron nach Stoß',r'\vec p_\mathrm{e}')]:
   row=self.ttk.Frame(self.controls);row.pack(fill='x',pady=1);self.tk.Label(row,text='━',fg=color,bg=BG,font=('DejaVu Sans',17,'bold')).pack(side='left');self.label(row,symbol);self.ttk.Label(row,text='  '+desc).pack(side='left')
  self.vector_read=self.tk.StringVar();self.ttk.Label(self.controls,textvariable=self.vector_read,justify='left',wraplength=252).pack(fill='x',pady=6)
  self.hint('Freies, anfangs ruhendes Elektron. Pfeillängen entsprechen den Impulsbeträgen relativ zum einfallenden Photon. Keine Teilchenbahnen. Start: Winkelscan von 0° bis zum gewählten Winkel. Winkeländerung: neue Einstellung direkt anzeigen.')
 def edited(self,k):
  # A manually chosen angle becomes the displayed physical state immediately.
  # Rewind/Start still intentionally show the intermediate states of the scan.
  if k=='b':
   self.running=False;self.progress=1.;self.play.configure(text='Start')
 def draw(self):
  self.clear();w,b=self.p['w'],self.p['b']*self.progress;wp,e,ep,T,px,py=scatter(w,b);r=math.radians(b);p=np.hypot(px,py);a,c,d,f=self.ax
  # No endpoint labels: these become illegible where vectors meet
  # or are parallel. Fixed colour key in sidebar is independent of angle.
  q=(ep/e*np.cos(r),ep/e*np.sin(r));v=(px/e,py/e)
  def arrow(ax,p0,p1,color,*,lw=2.6,ls='-',z=3):
   length=float(np.linalg.norm(np.subtract(p1,p0)))
   if length>1e-8:
    # Arrowhead scales DOWN on short vectors; ends remain exact.
    heads=min(15,max(1.0,12*length))
    ax.add_patch(FancyArrowPatch(p0,p1,arrowstyle='-|>',mutation_scale=heads,color=color,lw=lw,linestyle=ls,shrinkA=0,shrinkB=0,zorder=z))
  def view(ax,xs,ys,grid=False):
   ax.set_aspect('equal',adjustable='box')
   ax.set_xlim(min(xs)-.18,max(xs)+.18)
   ax.set_ylim(min(min(ys)-.18,-.42),max(max(ys)+.18,.42))
   if not grid:ax.axis('off')
  target=self.p['b']
  current_deg=fmt(b,1).replace(',','{,}');target_deg=fmt(target,1).replace(',','{,}')
  angle_label=r'$\beta='+current_deg+r'^\circ$'
  if self.progress<1:angle_label+=r' (Scan; Ziel: $'+target_deg+r'^\circ$)'
  a.set_title('Streuung · Impulse vor und nach dem Stoß\n'+angle_label,fontsize=10,color=INK)
  view(a,[-1,0,q[0],v[0]],[0,q[1],v[1]])
  a.axhline(0,color='#c4ccd2',ls=':',lw=1,zorder=1)
  arrow(a,(-1,0),(0,0),BLUE,lw=5,z=2);arrow(a,(0,0),q,GREEN);arrow(a,(0,0),v,RED)
  a.scatter([0],[0],s=14,c=INK,zorder=1)
  if b>0:
   rad=min(.30,max(.08,ep/e*.65));a.add_patch(Arc((0,0),2*rad,2*rad,theta1=0,theta2=b,color=GOLD,lw=1.6,zorder=2))
   # Keep a fixed numerical angle in the title: no label crosses a vector.
  c.set_title(r'$\vec p=\vec p^{\,\prime}+\vec p_\mathrm{e}$ · Impulsbilanz')
  view(c,[0,1,q[0]],[0,q[1]],True)
  c.axhline(0,color='#c4ccd2',lw=.8);c.axvline(0,color='#c4ccd2',lw=.8)
  c.set_xlabel(r'$p_x/p$');c.set_ylabel(r'$p_y/p$')
  # Blue first and thicker: coincident vectors stay recognizable at 0°
  # and 180° as a blue outline under the other colours.
  arrow(c,(0,0),(1,0),BLUE,lw=5,z=2);arrow(c,(0,0),q,GREEN,lw=4 if b>=179 else 2.6);arrow(c,q,(1,0),RED)
  c.scatter([0],[0],s=18,c=INK,zorder=5)
  self.vector_read.set('Relative Pfeillängen:\nEinfallend: 1\nGestreut: '+fmt(ep/e,5)+'\nElektron: '+fmt(float(p/e),6)+(' (kein Rückstoß)' if p==0 else ''))
  ang=np.linspace(0,b,181);W,E,EP,TT,_,_=scatter(w,ang);d.plot(ang,W-w,color=BLUE,label=r'$\Delta\lambda$');d.scatter([b],[wp-w],color=BLUE,clip_on=False);d.set_xlim(0,180);d.set_ylim(0,2*LC*1.08);d.set_xlabel(r'$\beta$ / °');d.set_ylabel(r'$\Delta\lambda$ / pm');d.grid(alpha=.3);d.set_title(r'$\Delta\lambda=\lambda_\mathrm{C}(1-\cos\beta)$')
  f.bar(['vorher','nachher'],[e/1000,ep/1000],color=GREEN,label='Photon');f.bar(['vorher','nachher'],[0,T/1000],bottom=[e/1000,ep/1000],color=RED,label='Elektron (kinetisch)');f.set_xticks([0,1],['vorher','nachher']);f.set_ylim(0,1.18*e/1000);f.set_ylabel(r'$E$ / keV');f.legend(loc='upper right',fontsize=8);f.set_title('Energiebilanz ohne Ruheenergie');f.text(.5,.03,r"$\lambda^\prime="+fmt(wp).replace(',','{,}')+r"\,\mathrm{pm}$"+'\n'+r'$E_\mathrm{kin}='+mathnum(T/1000)+r'\,\mathrm{keV}$',transform=f.transAxes,ha='center',va='bottom',bbox=dict(facecolor='white',alpha=.9,edgecolor='none'))
  self.canvas.draw()
if __name__=='__main__':
 import tkinter as tk
 root=tk.Tk();Simulation(root);root.mainloop()
