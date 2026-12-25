from pathlib import Path
from dataclasses import asdict
import hashlib,sys,os,math
import numpy as np
from scipy.special import eval_genlaguerre,sph_harm_y
from playwright.sync_api import sync_playwright
here=Path(__file__).parent;src=here.parent.parent/'15'/'wasserstofforbitale.py'
assert hashlib.sha256(src.read_bytes()).hexdigest()=="21fc8bfe579789927cb0f0ebe6d001d3471500de1aa059d7edc6f72fdf494a9d"
sys.path.insert(0,str(src.parent));import wasserstofforbitale as m
browserexe=os.environ.get('CHROMIUM_EXECUTABLE',str(here.parents[2]/'release-tools'/'chromium'))
checks=[];errors=[];external=[]
def check(s,c):assert c,s;checks.append(s);print("OK",s,flush=True)
rng=np.random.default_rng(42)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=browserexe,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
 c=b.new_context(viewport={'width':1366,'height':768},offline=True)
 p=c.new_page()
 def watch(pg):
  pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
  pg.on('request',lambda r:external.append(r.url) if r.url.startswith(('http://','https://')) else None)
 watch(p);p.goto((here.parent/'simulation.html').resolve().as_uri());p.wait_for_timeout(200)
 state=lambda:p.evaluate('QM15.snapshot()')
 def field(k,v):p.locator('#'+k+'-field').fill(str(v));p.locator('#'+k+'-field').press('Enter');p.wait_for_timeout(70)
 def shot(name):p.wait_for_timeout(180);p.screenshot(path=str(here/name))
 check("Offline default",state()['p']==asdict(m.DEFAULT));shot('QM15_HTML_Start_1366x768.png')
 tasks=[];ref=[];ind=[]
 for n in range(1,5):
  for l in range(n):
   for mm in range(-l,l+1):
    for real in [False,True]:
     for x,y,z in rng.uniform(-20,20,(20,3)):
      r=math.sqrt(x*x+y*y+z*z);co=z/r;ph=math.atan2(y,x);Y=m.angular(l,mm,np.array(co),np.array(ph),real);P=m.psi(n,l,mm,np.array(x),np.array(y),np.array(z),real);R=m.radial(n,l,r)
      tasks.append([n,l,mm,float(x),float(y),float(z),real]);ref.append([R,Y.real,Y.imag,P.real,P.imag])
      a=abs(mm);Y0=sph_harm_y(l,a,math.acos(co),ph)
      Yi=(Y0.real if mm==0 else math.sqrt(2)*(-1)**a*(Y0.real if mm>0 else Y0.imag)) if real else (Y0 if mm>=0 else (-1)**a*Y0.conjugate())
      rho=2*r/n;Ri=(2/n)**1.5*math.sqrt(math.factorial(n-l-1)/(2*n*math.factorial(n+l)))*math.exp(-rho/2)*rho**l*eval_genlaguerre(n-l-1,2*l+1,rho)
      ind.append([Ri,Yi.real,Yi.imag,(Ri*Yi).real,(Ri*Yi).imag])
 actual=np.asarray(p.evaluate('(a)=>a.map(([n,l,m,x,y,z,real])=>{let r=Math.hypot(x,y,z),R=QM15.model.radial(n,l,r),A=QM15.model.angular(l,m,z/r,Math.atan2(y,x),real),P=QM15.model.psi(n,l,m,x,y,z,real);return [R,...A,...P]})',tasks))
 print("parity cases",len(actual),"max Python delta",np.max(abs(actual-np.array(ref))),"independent delta",np.max(abs(actual-np.array(ind))),flush=True)
 check("Python and independent SciPy equations",np.allclose(actual,ref,rtol=1e-10,atol=1e-12) and np.allclose(actual,ind,rtol=1e-10,atol=1e-12))
 for n in range(1,5):
  for l in range(n):
   r=np.linspace(0,15*n*n,12001);R=np.array(p.evaluate('([n,l,r])=>r.map(x=>QM15.model.radial(n,l,x))',[n,l,r.tolist()]));norm=np.trapezoid(r**2*R**2,r);mean=np.trapezoid(r**3*R**2,r)
   check(f"Radial normalization and moment {n},{l}",abs(norm-1)<1e-8 and abs(mean-(3*n*n-l*(l+1))/2)<1e-7)
   for mm in range(-l,l+1):
    for real in [False,True]:
     result=p.evaluate('([n,l,m,real])=>{let A=QM15.model.sample(n,l,m,real,5000,12),N=A[3].length,v=0,d=0,q=0;for(let i=0;i<N;i++){v+=A[3][i];d=Math.max(d,Math.abs(Math.hypot(A[0][i],A[1][i],A[2][i])-A[3][i]));q+=QM15.model.angular(l,m,A[2][i]/A[3][i],Math.atan2(A[1][i],A[0][i]),real)[0]**2+QM15.model.angular(l,m,A[2][i]/A[3][i],Math.atan2(A[1][i],A[0][i]),real)[1]**2}return [N,v/N,d,q/N]}',[n,l,mm,real])
     # Independent angular expected density-weighted moment integrates |Y|^4.
     xx,ww=np.polynomial.legendre.leggauss(40);phi=np.arange(100)*2*np.pi/100;ct,ph=np.meshgrid(xx,phi);Y=m.angular(l,mm,ct,ph,real);aavg=np.sum(abs(Y)**4*ww[None,:])*2*np.pi/100
     check(f"5000 sample geometry, radial & angular moments {n},{l},{mm},{real}",result[0]==5000 and result[2]<1e-10 and abs(result[1]-(3*n*n-l*(l+1))/2)<.06*(3*n*n-l*(l+1))/2 and abs(result[3]-aavg)<.08*aavg)
 known=p.evaluate('()=>[QM15.model.psi(1,0,0,0,0,0),QM15.model.radial(2,0,2),QM15.model.psi(2,1,1,0,1,0,true)]');check("Known values and nodes",abs(known[0][0]-1/math.sqrt(math.pi))<1e-12 and abs(known[1])<1e-12 and abs(known[2][0])<1e-12)
 # All controls.
 p.locator('#n').select_option('4');p.locator('#l').select_option('3');p.locator('#m').select_option('-3');check("Quantum numbers dependent",state()['p']['n']==4 and state()['p']['l']==3 and state()['p']['m']==-3)
 p.locator('#n').select_option('2');check("Clamp l and m",state()['p']['l']==1 and state()['p']['m']==-1 and p.locator('#m option').count()==3)
 p.locator('#kind').select_option(index=1);p.locator('#plane').select_option(index=1);check("Complex and xy",state()['kind']==m.TYPES[1] and state()['plane']==m.PLANES[1])
 p.locator('#view').select_option(index=1);check("Signed view",state()['view']==m.VIEWS[1]);field('offset','1,25');check("Offset direct",state()['p']['offset']==1.25)
 field('zoom','1,5');check("Zoom direct",state()['p']['zoom']==1.5 and float(p.locator('#zoom-range').input_value())==1.5);shot('QM15_HTML_Realteil_1366x768.png')
 field('zoom','NaN');check("Reject NaN",state()['p']['zoom']==1.5 and p.locator('#msg').inner_text()!='')
 field('zoom','4');check("Reject range",state()['p']['zoom']==1.5)
 p.locator('#zoom-range').evaluate("e=>{e.value=0.5;e.dispatchEvent(new Event('input',{bubbles:true}))}");check("Slider synchronized",state()['p']['zoom']==.5 and p.locator('#zoom-field').input_value()=='0,5')
 p.locator('#kind').select_option(index=0);p.locator('#n').select_option('3');p.locator('#l').select_option('2');p.locator('#m').select_option('2');p.locator('#plane').select_option(index=1);field('offset','0');field('zoom','1');p.locator('#view').select_option(index=1);shot('QM15_HTML_3d_Vorzeichen_1366x768.png')
 p.locator('#view').select_option(index=2);p.wait_for_timeout(150);check("Hits switch active controls",p.locator('#offset-field').is_disabled() and p.locator('#count-field').is_enabled() and p.locator('#new').is_enabled() and p.locator('#hitlegend').is_visible());field('count','5000');check("Count",state()['p']['count']==5000);seed=state()['seed'];p.locator('#new').click();check("New sample seed",state()['seed']==seed+1);shot('QM15_HTML_Treffer_1366x768.png')
 p.locator('#plane').select_option(index=2);check("yz projection stable seed",state()['plane']==m.PLANES[2] and state()['seed']==seed+1)
 p.locator('#reset').click();check("Full reset",state()=={'p':asdict(m.DEFAULT),'kind':m.TYPES[0],'view':m.VIEWS[0],'plane':m.PLANES[0],'seed':12})
 for w,h in [(1024,768),(1366,768),(1920,1080)]:
  for dpr in [1,1.25,1.5,2]:
   cx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True);pg=cx.new_page();watch(pg);pg.goto((here.parent/'simulation.html').resolve().as_uri());pg.wait_for_timeout(150)
   layout=pg.evaluate('''()=>({sw:document.documentElement.scrollWidth,w:innerWidth,bad:[...document.querySelectorAll('canvas')].some(s=>{let r=s.getBoundingClientRect();return r.width<70||r.height<60||r.right>innerWidth+1||r.bottom>innerHeight+1||s.width!==Math.round(r.width*devicePixelRatio)||s.height!==Math.round(r.height*devicePixelRatio)})})''')
   check(f"Layout {w}x{h} DPR{dpr}",layout['sw']==w and not layout['bad'])
   if dpr in [1,2]:pg.screenshot(path=str(here/f"QM15_HTML_{w}x{h}_DPR{dpr}.png"))
   cx.close()
 check("No JS errors or HTTP requests",not errors and not external)
 c.close();b.close()
print(len(checks),"Prüfgruppen bestanden")
