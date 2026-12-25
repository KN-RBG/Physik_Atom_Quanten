import os,math,itertools,hashlib,importlib.util,pathlib,sys
import numpy as np
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).parent;src=here.parent/"mach_zehnder.py"
if not src.exists():src=here.parents[1]/"08/mach_zehnder.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="3fb77a3e75c134be45cabb77965de25e7f642fde3da4667aa8bb9533d4dcd892"
sp=importlib.util.spec_from_file_location('approved_mz',src);m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;sp.loader.exec_module(m)
checks=[];errors=[];external=[]
def check(label,ok):
 checks.append(bool(ok));print('PASS' if ok else 'FAIL',label,flush=True)
def enter(p,k,v):
 x=p.locator('#'+k+'-field');x.fill(str(v));x.press('Enter');p.wait_for_timeout(70)
def state(p):return p.evaluate('QM08.readState()')
def layout(p,label):
 a=p.evaluate("""()=>({w:innerWidth,h:innerHeight,sw:document.documentElement.scrollWidth,sh:document.documentElement.scrollHeight,bad:[...document.querySelectorAll('input,button,select,.panel,h2,canvas')].filter(e=>e.getClientRects().length).filter(e=>{let b=e.getBoundingClientRect();return b.x< -1||b.right>innerWidth+1||b.bottom>innerHeight+1||b.y< -1}).map(e=>e.id||e.tagName)})""")
 check('layout '+label,a['sw']<=a['w']+1 and a['sh']<=a['h']+1 and not a['bad'])
 if a['bad']:print(a)
def shot(p,name):p.wait_for_timeout(90);p.screenshot(path=str(here/(name+'.png')))
def prob(p):return p.evaluate('QM08.readProb()')
with sync_playwright() as pw:
 exe=os.getenv('CHROMIUM',str(here.parents[2]/'release-tools/chromium'))
 browser=pw.chromium.launch(executable_path=exe,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
 for idx,(w,h,dpr) in enumerate([(1024,768,1),(1366,768,1),(1920,1080,1),(1366,768,1.5)]):
  ctx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True)
  p=ctx.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None);p.goto((here.parent/'simulation.html').as_uri());p.wait_for_timeout(250)
  tag=f'{w}x{h}_DPR{dpr}';check('standalone '+tag,p.title().startswith('08') and p.evaluate('typeof QM08')=='object')
  if idx==0:
   args=[dict(phi=ph,rate=5,upper=u,lower=l,recombine=r) for ph,u,l,r in itertools.product(range(361),[False,True],[False,True],[False,True])]
   q=p.evaluate('a=>a.map(x=>[QM08.amplitudes(x),QM08.probabilities(x),QM08.witness(x)])',args)
   amps=pok=ind=wok=True
   for a,(am,pr,wi) in zip(args,q):
    b=m.Params(**a);amps&=all(np.allclose(np.array(x)[...,0]+1j*np.array(x)[...,1],y,atol=2e-14) for x,y in zip(am,m.amplitudes(b)));pok&=np.allclose(pr,m.probabilities(b),atol=2e-14);wok&=wi==m.witness(b)
    u,l=1-int(a['upper']),1-int(a['lower']);f=math.radians(a['phi'])
    expected=[(u+l+2*u*l*math.cos(f))/4,(u+l-2*u*l*math.cos(f))/4,1-(u+l)/2] if a['recombine'] else [u/2,l/2,1-(u+l)/2]
    ind&=np.allclose(pr,expected,atol=2e-14) and abs(sum(pr)-1)<1e-14
   check(f'{len(args)} independent amplitude matches',amps);check(f'{len(args)} probability matches',pok);check('independent analytic formulas and normalization',ind);check('all witness conditions',wok)
   stats=p.evaluate("""()=>{let q=[.25,.25,.5],c=[0,0,0],v=17;for(let i=0;i<100000;i++){v=(Math.imul(v,1664525)+1013904223)>>>0;c[QM08.sample(q,v/4294967296)]++}return c}""");check('independent deterministic 100000-sample check',all(abs(n/100000-q)<.008 for n,q in zip(stats,[.25,.25,.5])))
  layout(p,tag);shot(p,'HTML_QM08_Start_'+tag)
  check('dark port calibrated',prob(p)==[1,0,0]);p.click('#single');p.wait_for_timeout(30);check('single A event',state(p)['counts']==[1,0,0] and state(p)['event']==0);p.click('#batch');check('100 additional A events',state(p)['counts']==[101,0,0])
  enter(p,'phi','180');check('phase setting clears counts',state(p)['counts']==[0,0,0] and prob(p)==[0,1,0]);p.click('#single');check('B event',state(p)['counts']==[0,1,0])
  enter(p,'phi','NaN');check('invalid rejected',state(p)['phi']==180);enter(p,'phi',400);check('out of range rejected',state(p)['phi']==180)
  p.click('#calibrate');check('calibration',prob(p)==[1,0,0] and state(p)['counts']==[0,0,0])
  p.check('#upper');check('one-block witness probabilities',np.allclose(prob(p),[.25,.25,.5]) and p.evaluate('QM08.witness(QM08.readState())'));p.click('#batch');p.wait_for_timeout(100);check('100 outcomes',sum(state(p)['counts'])==100);shot(p,'HTML_QM08_Absorber_'+tag)
  p.check('#lower');check('both blocks',prob(p)==[0,0,1] and state(p)['counts']==[0,0,0]);p.click('#batch');check('all absorption',state(p)['counts']==[0,0,100]);shot(p,'HTML_QM08_Beide_'+tag)
  p.uncheck('#upper');p.uncheck('#lower');p.uncheck('#recombine');check('no 2nd splitter',np.allclose(prob(p),[.5,.5,0]));p.click('#batch');check('no absorption',state(p)['counts'][2]==0);shot(p,'HTML_QM08_Offen_'+tag)
  p.click('#clear');check('clear zeros',state(p)['counts']==[0,0,0]);enter(p,'rate','30');p.click('#play');p.wait_for_timeout(300);check('series',state(p)['running'] and sum(state(p)['counts'])>=3);enter(p,'rate','20');check('rate does not stop/reset',state(p)['running'] and sum(state(p)['counts'])>=3);p.click('#play');n=sum(state(p)['counts']);p.wait_for_timeout(120);check('pause stable',not state(p)['running'] and sum(state(p)['counts'])==n)
  p.locator('#phi-range').evaluate("(e)=>{e.value=90;e.dispatchEvent(new Event('input'))}");check('phase slider',state(p)['phi']==90 and sum(state(p)['counts'])==0);p.click('#reset');p.wait_for_timeout(130);check('full reset',state(p)==dict(phi=0,rate=5,upper=False,lower=False,recombine=True,running=False,counts=[0,0,0],event=None,highlight=False))
  check('DPR canvas',p.evaluate("[...document.querySelectorAll('canvas')].every(e=>e.width===Math.round(e.getBoundingClientRect().width*devicePixelRatio))"));layout(p,tag+' reset');ctx.close()
 browser.close()
check('no external request',not external);check('no runtime exception',not errors);print(errors);print(f'{sum(checks)}/{len(checks)} PASS');assert all(checks)
