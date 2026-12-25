import os,itertools,hashlib,importlib.util,pathlib,json,math
import numpy as np
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).parent;html=here.parent/'simulation.html';src=here.parents[1]/'19/bb84.py'
if not src.exists():src=here.parent/'bb84.py'
assert hashlib.sha256(src.read_bytes()).hexdigest()=="2526857193b9ff3477f6ce28a014f9c15816d7161e7b42898a4e4f52ff224f21"
sp=importlib.util.spec_from_file_location('approved',src);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
checks=[];errors=[];external=[]
def check(name,ok):checks.append((name,bool(ok)));print('PASS' if ok else 'FAIL',name,flush=True)
def enter(p,k,v):a=p.locator('#'+k+'-field');a.fill(str(v));a.press('Enter');p.wait_for_timeout(40)
def get(p):return p.evaluate('QM19.readState()')
def shot(p,n):p.wait_for_timeout(100);p.screenshot(path=str(here/(n+'.png')))
def layout(p,tag):
 d=p.evaluate("""()=>({dims:[innerWidth,innerHeight,document.documentElement.scrollWidth,document.documentElement.scrollHeight],bad:[...document.querySelectorAll('input,button,select,.panel,h2,canvas,table,th,td')].filter(e=>e.getClientRects().length).filter(e=>{let b=e.getBoundingClientRect();return b.x< -1||b.right>innerWidth+1||b.bottom>innerHeight+1||b.y< -1}).map(e=>e.id||e.tagName),dpr:[...document.querySelectorAll('canvas')].filter(e=>e.getClientRects().length).every(e=>{let b=e.getBoundingClientRect();return e.width===Math.round(b.width*devicePixelRatio)&&e.height===Math.round(b.height*devicePixelRatio)&&e.getContext('2d').getTransform().a===devicePixelRatio})})""")
 check('layout '+tag,d['dims'][2]<=d['dims'][0]+1 and d['dims'][3]<=d['dims'][1]+1 and not d['bad']);check('DPR '+tag,d['dpr'])
with sync_playwright() as pw:
 br=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
 for idx,(w,h,dpr) in enumerate([(1024,768,1),(1366,768,1),(1920,1080,1),(1366,768,2)]):
  ctx=br.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True);p=ctx.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None)
  p.goto(html.as_uri());p.wait_for_timeout(180);tag=f'{w}x{h}_DPR{dpr}';check('open '+tag,p.evaluate('typeof QM19')=='object')
  if idx==0:
   rows=list(itertools.product((0,1),repeat=3));z=p.evaluate('rows=>rows.map(x=>QM19.probabilities(...x))',rows)
   check('8 Born Python',np.allclose(z,[m.probabilities(*x) for x in rows],atol=1e-14))
   check('8 independent Born',np.allclose(z,[[1-bit,bit] if pb==mb else [.5,.5] for pb,bit,mb in rows],atol=1e-14))
   rows=list(itertools.product((None,0,1),repeat=2));check('9 expected sift cases',p.evaluate('rows=>rows.map(x=>QM19.expectedSift(...x))',rows)==[m.expected_sift(*x) for x in rows])
   ret=p.evaluate("""()=>{let seed=413,rng=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);let tests=[];for(let f of [0,.25,.5,1]){let ev=QM19.simulate(rng,200000,f);tests.push([QM19.statistics(ev),ev.reduce((a,e)=>a+e[3],0)/ev.length])}return tests}""")
   check('4×200000 independent QBER and intercept',all(abs(r['qber']-f/4)<.005 and abs(fr-f)<.005 and abs(r['sift']/r['total']-.5)<.004 for f,(r,fr) in zip((0,.25,.5,1),ret)) and ret[0][0]['errors']==0)
   ret=p.evaluate("""()=>{let seed=45,rng=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296),out=[];for(let a of [0,1])for(let b of [0,1])for(let bit of [0,1]){let e=QM19.simulate(rng,10000,0,bit,a,b),s=QM19.statistics(e);out.push([a,b,bit,s,e.every(x=>x[0]===bit&&x[1]===a&&x[2]===b&&x[3]===0&&x[4]===-1&&x[5]===-1),e.reduce((a,x)=>a+x[6],0)/e.length])}return out}""")
   check('8×10000 fixed settings',all(valid and s['sift']==(10000 if a==b else 0) and s['errors']==0 and (mean==bit if a==b else abs(mean-.5)<.025) for a,b,bit,s,valid,mean in ret))
   sample=p.evaluate("""()=>{let seed=421,rng=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296),e=QM19.simulate(rng,100000,1),ids=QM19.disclosed(rng,e,.1);return {stat:QM19.statistics(e),n:ids.length,unique:new Set(ids).size,valid:ids.every(i=>e[i][1]===e[i][2]),qber:QM19.sampleQBER(e,ids)}}""")
   check('100000 independent sample with no replacements',sample['n']==round(sample['stat']['sift']*.1)==sample['unique'] and sample['valid'] and abs(sample['qber']-.25)<.025)
   e=m.simulate(np.random.default_rng(42),400,.4).tolist();ids=m.disclosed(np.random.default_rng(11),np.asarray(e),.2).tolist();res=p.evaluate('([e,ids])=>[QM19.statistics(e),QM19.sampleQBER(e,ids)]',[e,ids]);ref=m.statistics(np.asarray(e))
   check('same 400 Python events statistics and same sample error',res[0]==ref and res[1]==m.sample_qber(np.asarray(e),np.asarray(ids)))
   check('empty no sample/QBER',p.evaluate('()=>QM19.disclosed(Math.random,[],.1).length===0&&Number.isNaN(QM19.sampleQBER([],[]))&&Number.isNaN(QM19.statistics([]).qber)'))
  layout(p,tag);shot(p,'QM19_HTML_Start_'+tag)
  check('default state',get(p)['total']==0 and get(p)['eve']==0 and get(p)['abit'] is None)
  p.select_option('#abit','1');p.select_option('#abase','0');p.select_option('#bbase','0');p.click('#one');check('same basis deterministic',get(p)['total']==1 and get(p)['sift']==1 and get(p)['errors']==0 and p.evaluate('QM19.recent()[0][6]')==1)
  p.click('#series');p.click('#large');check('100+1000',get(p)['total']==1101 and get(p)['sift']==1101 and get(p)['errors']==0)
  p.click('#sample-button');st=get(p);check('reveal sample',len(st['sampleIds'])==110 and len(set(st['sampleIds']))==110 and not st['running']);check('table rows',p.locator('#events-table tr').count()==12);shot(p,'QM19_HTML_Gleiche_Basis_'+tag)
  enter(p,'sample','20,0');check('sample change invalidates disclosure',get(p)['sample']==20 and not get(p)['sampleIds'] and get(p)['total']==1101);p.click('#sample-button');check('new sized sample',len(get(p)['sampleIds'])==220)
  p.click('#one');check('new photon invalidates old sample',get(p)['total']==1102 and not get(p)['sampleIds'])
  p.select_option('#bbase','1');check('selection clears',get(p)['total']==0);p.click('#series');check('basis mismatch all discarded',get(p)['sift']==0 and get(p)['total']==100);p.click('#sample-button');check('no sift sample',not get(p)['sampleIds']);shot(p,'QM19_HTML_Verschiedene_Basen_'+tag)
  p.select_option('#abit','');p.select_option('#abase','');p.select_option('#bbase','');enter(p,'eve','100');check('Eve clears',get(p)['total']==0 and get(p)['eve']==100)
  for _ in range(8):p.click('#large')
  st=get(p);check('full intercept statistical QBER',st['total']==8000 and abs(st['errors']/st['sift']-.25)<.06 and abs(st['sift']/st['total']-.5)<.06)
  p.click('#sample-button');check('last event intercepted',p.evaluate('QM19.recent().every(x=>x[3]===1)'));shot(p,'QM19_HTML_Eve_'+tag);layout(p,tag+' Eve')
  enter(p,'speed','2,5');p.click('#play');p.wait_for_timeout(260);p.click('#play');st=get(p);p.wait_for_timeout(140);check('start pause tempo',st['total']>8000 and get(p)['total']==st['total'] and not st['running'])
  p.locator('#eve-range').evaluate("(e)=>{e.value=50;e.dispatchEvent(new Event('input'))}");p.wait_for_timeout(50);check('slider and clear',get(p)['eve']==50 and get(p)['total']==0)
  enter(p,'eve','NaN');check('invalid rejected',get(p)['eve']==50);enter(p,'eve',120);check('clamp',get(p)['eve']==100)
  if idx==0:
   p.evaluate("()=>{for(let i=0;i<51;i++)document.querySelector('#large').click()}");p.wait_for_timeout(100);check('50000 limit',get(p)['total']==50000 and not get(p)['running'] and '50 000' in p.locator('#msg').inner_text())
  p.click('#clear');check('clear button',get(p)['total']==0 and get(p)['eve']==100)
  p.click('#reset');check('reset all',get(p)['total']==0 and get(p)['eve']==0 and get(p)['sample']==10 and get(p)['speed']==1 and get(p)['abit'] is None)
  ctx.close()
 br.close()
check('no JS errors',not errors);check('offline no network calls',not external)
(here/'QM19_HTML_checks.json').write_text(json.dumps({'checks':checks,'errors':errors,'external':external},indent=2))
print(f'{sum(v for k,v in checks)}/{len(checks)} PASS')
assert all(v for k,v in checks),[k for k,v in checks if not v]
