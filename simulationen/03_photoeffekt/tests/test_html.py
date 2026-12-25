from pathlib import Path
from dataclasses import replace,asdict
import hashlib,sys,os,math
import numpy as np
from playwright.sync_api import sync_playwright
here=Path(__file__).parent;src=here.parent.parent/'03'/'photoeffekt.py'
assert hashlib.sha256(src.read_bytes()).hexdigest()=="5fef238842d5a8e2923d75048bf4daa25bc7bf3d59e195ea1fa1ccd6512240be"
sys.path.insert(0,str(src.parent));import photoeffekt as m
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
 watch(p)
 p.goto((here.parent/'simulation.html').resolve().as_uri());p.wait_for_timeout(150)
 state=lambda:p.evaluate('QM03.snapshot()')
 def field(k,v):p.locator('#'+k+'-field').fill(str(v));p.locator('#'+k+'-field').press('Enter');p.wait_for_timeout(30)
 def shot(name):p.wait_for_timeout(100);p.screenshot(path=str(here/name))
 check("Offline default",state()['p']==asdict(m.DEFAULT));shot('QM03_HTML_Start_1366x768.png')
 tasks=[];ref=[];ind=[]
 for mat,Ea in m.MATERIALS.items():
  for light in [True,False]:
   for w in [250,300,350,400,472,505,588,611,750,m.HC/Ea]:
    for k in range(10):
     pp=replace(m.DEFAULT,wavelength=w,irradiance=float(rng.uniform(0,100)),aperture=float(rng.uniform(0,100)),light=light,material=mat)
     U=float(rng.uniform(-1,4));t=float(rng.uniform(0,20));tasks.append([asdict(pp),U,t])
     ref.append([m.photon_energy(pp),m.frequency(pp),m.threshold(pp),m.kinetic(pp),float(m.saturation(pp)),float(m.current(pp,U)),float(m.hold(pp,t))])
     E=max(0,m.H*m.C/(m.Q*w*1e-9)-Ea);sat=2*pp.irradiance/100*(pp.aperture/100)**2*w/500 if light and E>1e-12 else 0
     ind.append([E,sat,max(0,min(1,1-U/E))*sat if E>1e-12 else 0,E*(1-math.exp(-sat*t/E)) if E>1e-12 else 0])
 actual=np.asarray(p.evaluate('(a)=>a.map(([p,U,t])=>[QM03.model.photon_energy(p),QM03.model.frequency(p),QM03.model.threshold(p),QM03.model.kinetic(p),QM03.model.saturation(p),QM03.model.current(p,U),QM03.model.hold(p,t)])',tasks))
 print("parity cases",len(actual),"max Python delta",np.max(abs(actual-np.array(ref))),"independent delta",np.max(abs(actual[:,3:]-np.array(ind))),flush=True)
 check("Python and independent equations",np.allclose(actual,ref,rtol=1e-10,atol=1e-12) and np.allclose(actual[:,3:],ind,rtol=1e-10,atol=1e-12))
 for key,value,target in [('wavelength','400,5',400.5),('irradiance','45,7',45.7),('aperture','50',50),('voltage','1,2',1.2)]:
  field(key,value);check("Input "+key,state()['p'][key]==target and float(p.locator('#'+key+'-range').input_value())==target)
 field('voltage','NaN');check("Reject NaN",state()['p']['voltage']==1.2 and p.locator('#msg').inner_text()!='')
 field('voltage','5');check("Reject out of range",state()['p']['voltage']==1.2)
 p.locator('#voltage-range').evaluate("e=>{e.value=-0.5;e.dispatchEvent(new Event('input',{bubbles:true}))}");check("Slider synchronized",state()['p']['voltage']==-.5 and p.locator('#voltage-field').input_value()=='−0,5')
 p.locator('#reset').click();p.locator('#record').click();field('wavelength','350');p.locator('#record').click();field('wavelength','450');p.locator('#record').click();check("Record three values",len(state()['points'])==3);p.wait_for_timeout(100)
 fit=m.fit(state()['points']);actualfit=p.evaluate('QM03.model.fit(QM03.snapshot().points)');check("Fit matches Python",np.allclose(fit,actualfit,rtol=1e-10,atol=1e-40));shot('QM03_HTML_Messreihe_1366x768.png')
 p.locator('#record').click();check("Replace same frequency",len(state()['points'])==3);p.locator('#material').select_option('Zink (Modell)');check("Material clears measurement",len(state()['points'])==0);p.locator('#record').click();check("Threshold no measurement",len(state()['points'])==0)
 p.locator('#reset').click();p.locator('#light').uncheck();check("Light off",not state()['p']['light']);p.locator('#record').click();check("No light not recorded",len(state()['points'])==0);shot('QM03_HTML_Lichtaus_1366x768.png')
 p.locator('#light').check();p.locator('#source').select_option('LED');check("LED locks wavelength",p.locator('#wavelength-field').is_disabled() and p.locator('#led').is_enabled());p.locator('#led').select_option('Gelb – 588 nm');check("LED wavelength",state()['p']['wavelength']==588);p.locator('#source').select_option('Filter');check("Filter unlocks wavelength",p.locator('#wavelength-field').is_enabled() and p.locator('#led').is_disabled())
 p.locator('#reset').click();p.locator('#mode').select_option(index=1);check("Holding mode disables voltage",p.locator('#voltage-field').is_disabled() and state()['time']==0);p.locator('#play').click();p.wait_for_timeout(550);check("Actual time evolves",state()['time']>.3 and state()['running']);p.locator('#play').click();t=state()['time'];p.wait_for_timeout(200);check("Pause stable",state()['time']==t and not state()['running']);shot('QM03_HTML_Haltepotential_1366x768.png')
 p.locator('#rewind').click();check("Rewind",state()['time']==0);p.locator('#play').click();p.wait_for_timeout(200);field('irradiance','50');check("Change stops and rewinds",state()['time']==0 and not state()['running'])
 p.locator('#reset').click();check("Full reset",state()['p']==asdict(m.DEFAULT) and state()['mode']==m.MODES[0] and not state()['points'])
 for w,h in [(1024,768),(1366,768),(1920,1080)]:
  for dpr in [1,1.25,1.5,2]:
   cx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True);pg=cx.new_page();watch(pg);pg.goto((here.parent/'simulation.html').resolve().as_uri());pg.wait_for_timeout(130)
   layout=pg.evaluate('''()=>({sw:document.documentElement.scrollWidth,w:innerWidth,bad:[...document.querySelectorAll('canvas')].some(s=>{let r=s.getBoundingClientRect();return r.width<70||r.height<60||r.right>innerWidth+1||r.bottom>innerHeight+1||s.width!==Math.round(r.width*devicePixelRatio)||s.height!==Math.round(r.height*devicePixelRatio)}),dpr:devicePixelRatio})''')
   check(f"Layout {w}x{h} DPR{dpr}",layout['sw']==w and not layout['bad'])
   if dpr in [1,2]:pg.screenshot(path=str(here/f"QM03_HTML_{w}x{h}_DPR{dpr}.png"))
   cx.close()
 check("No JS errors or HTTP requests",not errors and not external)
 c.close();b.close()
print(len(checks),"Prüfgruppen bestanden")
