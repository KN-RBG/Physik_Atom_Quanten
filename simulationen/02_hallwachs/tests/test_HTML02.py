import os,math,itertools,hashlib,importlib.util,pathlib,sys
import numpy as np
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).parent;src=here.parent/"hallwachs.py"
if not src.exists():src=here.parents[1]/"02/hallwachs.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="d95e1dd6ef52d089d2e093074567c727bc3cf2d60e4a719395df93b789903a7b"
sp=importlib.util.spec_from_file_location('approved_hall',src);m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;sp.loader.exec_module(m)
checks=[];errors=[];external=[]
def check(label,ok):
 checks.append(bool(ok));print('PASS' if ok else 'FAIL',label,flush=True)
def enter(p,k,v):
 x=p.locator('#'+k+'-field');x.fill(str(v));x.press('Enter');p.wait_for_timeout(60)
def state(p):return p.evaluate('QM02.readState()')
def layout(p,label):
 a=p.evaluate("""()=>({w:innerWidth,h:innerHeight,sw:document.documentElement.scrollWidth,sh:document.documentElement.scrollHeight,bad:[...document.querySelectorAll('input,button,select,.panel,h2,canvas')].filter(e=>e.getClientRects().length).filter(e=>{let b=e.getBoundingClientRect();return b.x< -1||b.right>innerWidth+1||b.bottom>innerHeight+1||b.y< -1}).map(e=>e.id||e.tagName)})""")
 check('layout '+label,a['sw']<=a['w']+1 and a['sh']<=a['h']+1 and not a['bad'])
 if a['bad']:print(a)
def shot(p,name):p.wait_for_timeout(100);p.screenshot(path=str(here/(name+'.png')))
def scrub(p,v):p.locator('#time').evaluate("(e,v)=>{e.value=v;e.dispatchEvent(new Event('input'))}",v);p.wait_for_timeout(70)
with sync_playwright() as pw:
 exe=os.getenv('CHROMIUM',str(here.parents[2]/'release-tools/chromium'))
 browser=pw.chromium.launch(executable_path=exe,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
 for idx,(w,h,dpr) in enumerate([(1024,768,1),(1366,768,1),(1920,1080,1),(1366,768,1.5)]):
  ctx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True)
  p=ctx.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None);p.goto((here.parent/'simulation.html').as_uri());p.wait_for_timeout(250)
  tag=f'{w}x{h}_DPR{dpr}';check('standalone '+tag,p.title().startswith('02') and p.evaluate('typeof QM02')=='object')
  if idx==0:
   args=[dict(lam=l,intensity=i,tempo=1,charge=c,glass=g) for l,i,c,g in itertools.product([200,254,288,289,400,550,700],[0,.1,1,2,3],[-1,0,1],[False,True])]
   q=p.evaluate('a=>a.map(x=>[QM02.model(x),[0,.01,1,3,5,8,12].map(t=>[QM02.voltage(x,t),QM02.escapedCount(x,t)])])',args)
   modelok=True;vok=True;energyok=True
   for a,(j,v) in zip(args,q):
    b=m.Params(**a);z=m.model(b)
    modelok&=all(j[k]==z[k] if isinstance(z[k],bool) else math.isclose(j[k],z[k],rel_tol=1e-12,abs_tol=1e-14) for k in z)
    for t,(u,n) in zip([0,.01,1,3,5,8,12],v):
     vok&=math.isclose(u,float(m.voltage(b,t)),rel_tol=1e-12,abs_tol=1e-12) and math.isclose(n,float(m.escaped_count(b,t)),rel_tol=2e-12,abs_tol=1e-5)
     energyok&=math.isclose(n*m.QE,m.CAP*(u-a['charge']*m.V0),abs_tol=1e-22) and u>=a['charge']*5-1e-12 and u<=max(a['charge']*5,j['k'])+1e-12
   check(f'{len(args)} independent model configurations',modelok);check(f'{len(args)*7} Python time-state comparisons',vok);check('charge balance and bounded potential',energyok);check('independent photon energy at 254 nm',abs(q[0][0]['eph']-1239.841984/200)<1e-7)
  layout(p,tag);shot(p,'HTML_QM02_Start_'+tag)
  scrub(p,6);check('negative plate discharges and weak positive possible',p.evaluate('QM02.readModel().v')>0);shot(p,'HTML_QM02_UV_'+tag)
  p.check('#glass');check('filter resets time & blocks',state(p)['t']==0 and not p.evaluate('QM02.model(QM02.readState()).trans'));scrub(p,10);check('glass stays negative',p.evaluate('QM02.readModel().v')==-5);shot(p,'HTML_QM02_Glas_'+tag)
  p.uncheck('#glass');p.click('#visible');scrub(p,12);check('visible photons insufficient',p.evaluate('QM02.readModel().v')==-5)
  p.click('#uv');p.check('[name=charge][value="0"]');scrub(p,8);check('neutral becomes positive',p.evaluate('QM02.readModel().v')>0)
  p.check('[name=charge][value="1"]');scrub(p,12);check('positive remains positive',p.evaluate('QM02.readModel().v')==5)
  enter(p,'lam','250,5');check('integer rounding',state(p)['lam']==250)
  enter(p,'lam','800');check('invalid rejected',state(p)['lam']==250)
  enter(p,'intensity','1,6');check('decimal intensity',state(p)['intensity']==1.6)
  p.locator('#intensity-range').evaluate("(e)=>{e.value=0;e.dispatchEvent(new Event('input'))}");check('intensity slider',state(p)['intensity']==0)
  p.click('#reset');p.click('#play');p.wait_for_timeout(300);check('animation',state(p)['running'] and state(p)['t']>0);p.click('#play');v=state(p)['t'];p.wait_for_timeout(130);check('pause stable',not state(p)['running'] and state(p)['t']==v)
  p.click('#rewind');check('rewind',state(p)['t']==0);enter(p,'tempo','3');check('tempo',state(p)['tempo']==3)
  scrub(p,11.8);p.click('#play');p.wait_for_timeout(250);check('end',state(p)['t']==12 and not state(p)['running']);p.click('#play');p.wait_for_timeout(60);check('replay',state(p)['t']<2 and state(p)['running'])
  p.click('#reset');p.wait_for_timeout(80);check('reset',state(p)==dict(lam=254,intensity=1,tempo=1,charge=-1,glass=False,t=0,running=False));check('DPR canvas',p.evaluate("[...document.querySelectorAll('canvas')].every(e=>e.width===Math.round(e.getBoundingClientRect().width*devicePixelRatio))"));layout(p,tag+' reset');ctx.close()
 browser.close()
check('no external request',not external);check('no runtime exception',not errors);print(errors);print(f'{sum(checks)}/{len(checks)} PASS');assert all(checks)
