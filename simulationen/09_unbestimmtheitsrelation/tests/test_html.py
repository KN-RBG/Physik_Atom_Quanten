from pathlib import Path
from dataclasses import replace,asdict
import hashlib,sys,os,math
import numpy as np
from playwright.sync_api import sync_playwright
here=Path(__file__).parent;src=here.parent.parent/'09'/'unbestimmtheitsrelation.py'
assert hashlib.sha256(src.read_bytes()).hexdigest()=="94076c7941adff6ecb2ee48bb6d86d831fbbfe6d8e038e7d702dec9fef383fac"
sys.path.insert(0,str(src.parent));import unbestimmtheitsrelation as m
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
 watch(p);p.goto((here.parent/'simulation.html').resolve().as_uri());p.wait_for_timeout(120)
 state=lambda:p.evaluate('QM09.snapshot()')
 def field(k,v):p.locator('#'+k+'-field').fill(str(v));p.locator('#'+k+'-field').press('Enter');p.wait_for_timeout(50)
 def shot(name):p.wait_for_timeout(100);p.screenshot(path=str(here/name))
 check("Offline default",state()['p']==asdict(m.DEFAULT));shot('QM09_HTML_Start_1366x768.png')
 tasks=[];ref=[];ind=[]
 for width in [.15,.3,.7,1.3,3]:
  for k0 in [-12,0,9.3,12]:
   for chirp in [-3,-.4,0,1.2,3]:
    pp=m.Parameters(width,k0,chirp)
    for x,k in zip(rng.uniform(-6,6,8),rng.uniform(-20,20,8)):
     tasks.append([asdict(pp),float(x),float(k)])
     z=m.gaussian_psi(x,pp);q=m.slit_psi(x,pp)
     ref.append([z.real,z.imag,*m.gaussian_stats(pp),float(m.gaussian_density(k,pp)),q.real,q.imag,*m.slit_stats(pp),float(m.slit_density(k,pp))])
     sig=math.sqrt(1+chirp**2)/(2*width);sd=width/(2*math.pi)*np.sinc((k-k0)*width/(2*math.pi))**2
     ind.append([math.exp(-.5*((k-k0)/sig)**2)/(math.sqrt(2*math.pi)*sig),sd])
 actual=np.asarray(p.evaluate('(a)=>a.map(([p,x,k])=>[...QM09.model.gaussian_psi(x,p),...QM09.model.gaussian_stats(p),QM09.model.gaussian_density(k,p),...QM09.model.slit_psi(x,p),...QM09.model.slit_stats(p),QM09.model.slit_density(k,p)])',tasks))
 print("parity cases",len(actual),"max Python delta",np.max(abs(actual-np.array(ref))),"independent delta",np.max(abs(actual[:,[4,9]]-np.array(ind))),flush=True)
 check("Python and independent equations",np.allclose(actual,ref,rtol=1e-10,atol=1e-12) and np.allclose(actual[:,[4,9]],ind,rtol=1e-10,atol=1e-12))
 for md in m.MODES:
  for w,k0,chi in [(.15,12,3),(.7,0,0),(3,-12,-3),(1.2,2.4,.5)]:
   pp=m.Parameters(w,k0,chi);k,ff=m.fourier_fft(md,pp)
   result=p.evaluate('([m,p])=>QM09.model.fourier_fft(m,p)',[md,asdict(pp)])
   print(md,w,k0,chi,"FFT max delta",np.max(np.abs(np.asarray(result[1])-ff)),flush=True)
   check("Actual numerical FFT parity "+md+" "+str(w),np.allclose(result[0],k,rtol=1e-12,atol=1e-12) and np.allclose(result[1],ff,rtol=1e-8,atol=1e-11))
 # Check normalization and uncertainty separately from implementation.
 pp=m.Parameters(.7,2.5,2)
 k=np.linspace(-30,30,100001);y=np.array(p.evaluate('([p,x])=>x.map(v=>QM09.model.gaussian_density(v,p))',[asdict(pp),k.tolist()]))
 norm=np.trapezoid(y,k);mean=np.trapezoid(y*k,k);sigma=np.sqrt(np.trapezoid(y*(k-mean)**2,k))
 check("Integrated Gaussian normalization and moments",abs(norm-1)<1e-9 and abs(mean-pp.k0)<1e-9 and abs(sigma-m.gaussian_stats(pp)[1])<1e-9)
 for key,value,target in [('width','1,25',1.25),('k0','3,4',3.4),('chirp','1,5',1.5)]:
  field(key,value);check("Input "+key,state()['p'][key]==target and float(p.locator('#'+key+'-range').input_value())==target)
 field('width','NaN');check("Reject NaN",state()['p']['width']==1.25 and p.locator('#msg').inner_text()!='')
 field('width','4');check("Reject range",state()['p']['width']==1.25)
 p.locator('#width-range').evaluate("e=>{e.value=0.25;e.dispatchEvent(new Event('input',{bubbles:true}))}");check("Slider synchronized",state()['p']['width']==.25 and p.locator('#width-field').input_value()=='0,25')
 p.locator('#fft').check();p.wait_for_timeout(120);check("FFT enabled",state()['fft'] and p.locator('#fftlegend').is_visible());shot('QM09_HTML_Gauss_FFT_1366x768.png')
 p.locator('#waves').uncheck();p.locator('#marks').uncheck();check("Wave and marks hidden",not state()['waves'] and not state()['marks'])
 p.locator('#mode').select_option(index=1);check("Rectangular slit mode",state()['mode']==m.MODES[1] and state()['p']['chirp']==0 and p.locator('#chirp-field').is_disabled() and 'Spaltbreite' in p.locator('#width-label').inner_text() and 'divergiert' in p.locator('#info').inner_text());p.locator('#waves').check();p.locator('#marks').check();shot('QM09_HTML_Spalt_FFT_1366x768.png')
 p.locator('#play').click();v=state()['p']['width'];p.wait_for_timeout(600);check("Width animation",state()['running'] and abs(state()['p']['width']-v)>.01 and 'nicht die physikalische Zeit' in p.locator('aside').inner_text());p.locator('#play').click();v=state()['p']['width'];p.wait_for_timeout(200);check("Pause stable",not state()['running'] and state()['p']['width']==v)
 p.locator('#play').click();p.wait_for_timeout(200);field('k0','0');check("Parameter change stops animation",not state()['running'])
 p.locator('#mode').select_option(index=0);check("Gauss re-enables chirp",p.locator('#chirp-field').is_enabled())
 p.locator('#reset').click();check("Full reset",state()['p']==asdict(m.DEFAULT) and state()['mode']==m.MODES[0] and state()['waves'] and not state()['fft'] and state()['marks'] and not state()['running'])
 for w,h in [(1024,768),(1366,768),(1920,1080)]:
  for dpr in [1,1.25,1.5,2]:
   cx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True);pg=cx.new_page();watch(pg);pg.goto((here.parent/'simulation.html').resolve().as_uri());pg.wait_for_timeout(150)
   layout=pg.evaluate('''()=>({sw:document.documentElement.scrollWidth,w:innerWidth,bad:[...document.querySelectorAll('canvas')].some(s=>{let r=s.getBoundingClientRect();return r.width<70||r.height<60||r.right>innerWidth+1||r.bottom>innerHeight+1||s.width!==Math.round(r.width*devicePixelRatio)||s.height!==Math.round(r.height*devicePixelRatio)})})''')
   check(f"Layout {w}x{h} DPR{dpr}",layout['sw']==w and not layout['bad'])
   if dpr in [1,2]:pg.screenshot(path=str(here/f"QM09_HTML_{w}x{h}_DPR{dpr}.png"))
   cx.close()
 check("No JS errors or HTTP requests",not errors and not external)
 c.close();b.close()
print(len(checks),"Prüfgruppen bestanden")
