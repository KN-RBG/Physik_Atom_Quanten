import os,math,itertools,hashlib,importlib.util,pathlib
import numpy as np
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).parent;src=here.parent/"schwarzkoerperstrahlung.py"
if not src.exists():src=here.parents[1]/"01/schwarzkoerperstrahlung.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="1554b2c86818f28675a191b7126331dffdfc6628b72db04737aecb57bb13806e"
sp=importlib.util.spec_from_file_location('approved',src);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
checks=[];errors=[];external=[]
def check(label,ok):
 checks.append(bool(ok));print('PASS' if ok else 'FAIL',label,flush=True)
def enter(p,k,v):
 e=p.locator('#'+k+'-field');e.fill(str(v));e.press('Enter');p.wait_for_timeout(70)
def state(p):return p.evaluate('QM01.readState()')
def layout(p,label):
 a=p.evaluate("""()=>({w:innerWidth,h:innerHeight,sw:document.documentElement.scrollWidth,sh:document.documentElement.scrollHeight,bad:[...document.querySelectorAll('input,button,select,.panel,h2,canvas')].filter(e=>e.getClientRects().length).filter(e=>{let b=e.getBoundingClientRect();return b.x< -1||b.right>innerWidth+1||b.bottom>innerHeight+1||b.y< -1}).map(e=>e.id||e.tagName)})""")
 check('layout '+label,a['sw']<=a['w']+1 and a['sh']<=a['h']+1 and not a['bad'])
 if a['bad']:print(a)
def shot(p,name):p.wait_for_timeout(130);p.screenshot(path=str(here/(name+'.png')))
with sync_playwright() as pw:
 exe=os.getenv('CHROMIUM',str(here.parents[2]/'release-tools/chromium'))
 browser=pw.chromium.launch(executable_path=exe,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
 for idx,(w,h,dpr) in enumerate([(1024,768,1),(1366,768,1),(1920,1080,1),(1366,768,1.5)]):
  ctx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True)
  p=ctx.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None);p.goto((here.parent/'simulation.html').as_uri());p.wait_for_timeout(350)
  tag=f'{w}x{h}_DPR{dpr}';check('standalone '+tag,p.title().startswith('01') and p.evaluate('typeof QM01')=='object')
  if idx==0:
   args=list(itertools.product([.03,.12,.38,.55,.78,3,10,60],[300,1200,3000,5800,10000],[0],['Planck','Rayleigh-Jeans','Wien']))+list(itertools.product([3,50,300,450,700,789,1000,6000],[300,1200,3000,5800,10000],[1],['Planck','Rayleigh-Jeans','Wien']))
   vals=p.evaluate('a=>a.map(x=>QM01.spectral(...x))',args);check(f'{len(args)} spectral comparisons',all(np.isclose(v,m.spectral(*a),rtol=3e-13,atol=1e-250) for a,v in zip(args,vals)))
   q=p.evaluate('a=>a.map(T=>[QM01.peak(T,0),QM01.peak(T,1),QM01.exitance(T),QM01.visibleFraction(T)])',[300,500,1200,3000,5800,10000])
   check('6 temperature model comparisons',all(np.allclose(qi,[m.peak(t,0),m.peak(t,1),m.exitance(t),m.visible_fraction(t)],rtol=1e-12,atol=1e-20) for qi,t in zip(q,[300,500,1200,3000,5800,10000])))
   check('independent Stefan and Wien scaling',p.evaluate('Math.abs(QM01.exitance(6000)/QM01.exitance(3000)-16)<1e-12 && Math.abs(QM01.peak(3000)/QM01.peak(6000)-2)<1e-12'))
  layout(p,tag);shot(p,'HTML_QM01_Start_'+tag)
  enter(p,'T','3500,5');check('decimal T1',state(p)['T']==3500.5);enter(p,'T','NaN');check('invalid rejected',state(p)['T']==3500.5);enter(p,'T',20000);check('clamp',state(p)['T']==10000)
  enter(p,'T',300);enter(p,'T2',10000);p.wait_for_timeout(140)
  d=p.evaluate('QM01.data()');check('both peaks included and RJ not clipped',all(d['lo']<x<d['hi'] for x in d['peaks']) and all(c['max']<d['yh'] for c in d['curves']))
  shot(p,'HTML_QM01_Extreme_'+tag)
  p.select_option('#mode','1');p.uncheck('#log');p.check('#wien');p.wait_for_timeout(160)
  d=p.evaluate('QM01.data()');check('frequency/linear/RJ/Wien',state(p)['mode']==1 and not state(p)['log'] and len(d['curves'])==4 and all(c['max']<d['yh'] for c in d['curves']))
  shot(p,'HTML_QM01_Frequenz_'+tag)
  p.select_option('#target','T2');p.click('[data-val="5772"]');check('preset second temperature',state(p)['T2']==5772)
  b=p.evaluate('QM01.box("max")');r=p.locator('#max').bounding_box();p.mouse.click(r['x']+b['L']+b['W']*(6000-300)/9700,r['y']+b['T']+b['H']/2);p.wait_for_timeout(80);check('click max graph',abs(state(p)['T2']-6000)<=50)
  b=p.evaluate('QM01.box("exitance")');r=p.locator('#exitance').bounding_box();p.mouse.click(r['x']+b['L']+b['W']*(4500-300)/9700,r['y']+b['T']+b['H']/2);p.wait_for_timeout(80);check('click exitance graph',abs(state(p)['T2']-4500)<=50)
  p.uncheck('#compare');check('comparison disable',p.locator('#T2-field').is_disabled() and p.locator('#target').is_disabled() and state(p)['target']=='T');p.click('[data-val="1200"]');check('preset first',state(p)['T']==1200)
  p.locator('#T-range').evaluate("(e)=>{e.value=2500;e.dispatchEvent(new Event('input'))}");check('slider',state(p)['T']==2500);p.click('#reset');p.wait_for_timeout(100);check('full reset',state(p)==dict(T=3000,T2=5800,mode=0,compare=True,rj=True,wien=False,log=True,target='T'))
  check('DPR canvas',p.evaluate("[...document.querySelectorAll('canvas')].every(e=>e.width===Math.round(e.getBoundingClientRect().width*devicePixelRatio))"));layout(p,tag+' reset');ctx.close()
 browser.close()
check('no external request',not external);check('no runtime exception',not errors);print(errors);print(f'{sum(checks)}/{len(checks)} PASS');assert all(checks)
