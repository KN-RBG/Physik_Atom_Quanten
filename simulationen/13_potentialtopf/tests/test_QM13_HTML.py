import os,math,itertools,hashlib,importlib.util,pathlib,json
import numpy as np
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).parent; html=here.parent/'simulation.html'; src=here.parents[1]/'13/potentialtopf.py'
if not src.exists():src=here.parent/'potentialtopf.py'
assert hashlib.sha256(src.read_bytes()).hexdigest()=="bf5d9e73ec34c14fa2149ebc0752963b92bc608ef529dd9d06aa09f6eb61805b"
sp=importlib.util.spec_from_file_location('approved',src);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
checks=[];errors=[];external=[]
def check(name,ok):checks.append((name,bool(ok)));print('PASS' if ok else 'FAIL',name,flush=True)
def enter(p,k,v):a=p.locator('#'+k+'-field');a.fill(str(v));a.press('Enter');p.wait_for_timeout(40)
def get(p):return p.evaluate('QM13.readState()')
def shot(p,n):p.wait_for_timeout(100);p.screenshot(path=str(here/(n+'.png')))
def layout(p,tag):
 d=p.evaluate("""()=>({dims:[innerWidth,innerHeight,document.documentElement.scrollWidth,document.documentElement.scrollHeight],bad:[...document.querySelectorAll('input,button,select,.panel,h2,canvas')].filter(e=>e.getClientRects().length).filter(e=>{let b=e.getBoundingClientRect();return b.x< -1||b.right>innerWidth+1||b.bottom>innerHeight+1||b.y< -1}).map(e=>e.id||e.tagName),dpr:[...document.querySelectorAll('canvas')].every(e=>{let b=e.getBoundingClientRect();return e.width===Math.round(b.width*devicePixelRatio)&&e.height===Math.round(b.height*devicePixelRatio)&&e.getContext('2d').getTransform().a===devicePixelRatio})})""")
 check('layout '+tag,d['dims'][2]<=d['dims'][0]+1 and d['dims'][3]<=d['dims'][1]+1 and not d['bad']);check('DPR '+tag,d['dpr'])
with sync_playwright() as pw:
 br=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
 for idx,(w,h,dpr) in enumerate([(1024,768,1),(1366,768,1),(1920,1080,1),(1366,768,2)]):
  ctx=br.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True);p=ctx.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None)
  p.goto(html.as_uri());p.wait_for_timeout(180);tag=f'{w}x{h}_DPR{dpr}';check('open '+tag,p.evaluate('typeof QM13')=='object')
  if idx==0:
   rows=list(itertools.product(range(1,9),(.1,.5,1.2,5)))
   got=p.evaluate('rows=>rows.map(([n,L])=>QM13.energy(n,L))',rows)
   check('32 Python energy cases',np.allclose(got,[m.energy(n,L) for n,L in rows],rtol=1e-12))
   check('32 independent energy formula',np.allclose(got,[(6.62607015e-34)**2*n*n/(8*9.1093837139e-31*(L*1e-9)**2*1.602176634e-19) for n,L in rows],rtol=1e-12))
   rows=[(L,n,j,v,ph,c,True,lo,hi) for L in (.1,.5,4) for n,j in ((1,2),(2,1),(7,8)) for v in (0,.5,1) for ph in (-90,0,45) for c in (0,.25,1.5) for lo,hi in ((.1,.9),(.25,.75))]
   probs=p.evaluate('a=>a.map(x=>QM13.prob(...x))',rows);check(f'{len(rows)} exact Python interval values',np.allclose(probs,[m.interval_probability(*x) for x in rows],rtol=1e-11,atol=1e-11))
   independent=[]
   for L,n,j,v,ph,c,sp,lo,hi in rows:
    xx=np.linspace(lo,hi,4001);z=np.sqrt(2)*((1-v)**.5*np.sin(np.pi*n*xx)+v**.5*np.sin(np.pi*j*xx)*np.exp(1j*(np.deg2rad(ph)-2*np.pi*np.sign(j*j-n*n)*c)))
    independent.append(np.trapezoid(abs(z)**2,xx))
   check('Independent integral quadrature',np.allclose(probs,independent,atol=1.5e-6))
   rows2=[(x*L,L,n,j,v,ph,c,sp) for L in (.1,.5,5) for n,j in ((1,2),(8,1)) for v in (0,.4,1) for ph in (-90,45) for c in (0,.25,1.5) for x in (0,.14,.56,1) for sp in (False,True)]
   wg=p.evaluate('a=>a.map(x=>QM13.wave(...x))',rows2);check(f'{len(rows2)} complex wave Python comparisons',np.allclose([complex(*q) for q in wg],[m.wave(*x) for x in rows2],atol=2e-11))
  layout(p,tag);shot(p,'QM13_HTML_Start_'+tag)
  check('default controls',get(p)['n1']==1 and p.locator('#pos-field').is_disabled() and p.locator('#p-field').is_disabled())
  enter(p,'L','0,75');check('decimal comma and slider',abs(get(p)['L']-.75)<1e-12 and float(p.locator('#L-range').input_value())==.75)
  enter(p,'n1','2');check('distinct n',get(p)['n1']==2 and get(p)['n2']==3)
  enter(p,'n1','7');enter(p,'speed','2');p.click('#play');p.wait_for_timeout(850);check('scan advances',get(p)['n1']==8);p.wait_for_timeout(800);check('scan stops',not get(p)['running']);p.click('#play');p.wait_for_timeout(100);check('scan restarts',get(p)['n1']==1);p.click('#play');check('pause',not get(p)['running'])
  p.click('#begin');check('rewind',get(p)['n1']==1)
  p.check('#time');check('time enables cycles',p.locator('#pos-field').is_enabled());p.check('#im');enter(p,'pos','25');check('Im and time',get(p)['im'] and get(p)['cycles']==.25);shot(p,'QM13_HTML_Zeit_'+tag)
  p.select_option('#mode','Superposition');check('superposition enables second controls',not p.locator('#timewrap').is_visible() and p.locator('#p-field').is_enabled());enter(p,'p','37');enter(p,'phase','90');enter(p,'pos','43');enter(p,'lo','90');check('lower clamp',get(p)['lo']==get(p)['hi']);enter(p,'lo',15);enter(p,'hi',85);shot(p,'QM13_HTML_Superposition_'+tag);layout(p,tag+' superposition')
  p.click('#play');p.wait_for_timeout(250);p.click('#play');check('time animation',get(p)['cycles']>.43 and not get(p)['running']);p.click('#begin');check('time rewind',get(p)['cycles']==0)
  p.locator('#L-range').evaluate("(e)=>{e.value=3;e.dispatchEvent(new Event('input'))}");p.wait_for_timeout(30);check('actual slider',abs(get(p)['L']-3)<1e-12)
  enter(p,'L','NaN');check('invalid rejected',abs(get(p)['L']-3)<1e-12);enter(p,'L',100);check('clamp',get(p)['L']==5);p.click('#reset');check('reset all',get(p)['L']==.5 and get(p)['n1']==1 and not get(p)['im'] and not get(p)['running'] and get(p)['mode']=='Eigenzustand')
  ctx.close()
 br.close()
check('no JS errors',not errors);check('offline no network calls',not external)
(here/'QM13_HTML_checks.json').write_text(json.dumps({'checks':checks,'errors':errors,'external':external},indent=2))
print(f'{sum(v for k,v in checks)}/{len(checks)} PASS')
assert all(v for k,v in checks),[k for k,v in checks if not v]
