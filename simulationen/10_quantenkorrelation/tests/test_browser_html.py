import sys,os,math,itertools,importlib.util
from pathlib import Path
import numpy as np
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parents[1];src=base.parent/'10'/'quantenkorrelation.py'
if not src.exists():src=base/'quantenkorrelation.py'
spec=importlib.util.spec_from_file_location('quantenkorrelation',src);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
count=0
def ok(c,label):
 global count
 assert c,label
 count+=1;print('PASS',label,flush=True)
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH',str(base.parent.parent/'release-tools/chromium')),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote']);ctx=browser.new_context(viewport={'width':1366,'height':768},offline=True);page=ctx.new_page();err=[];urls=[];page.on('pageerror',lambda e:err.append(str(e)));page.on('request',lambda r:urls.append(r.url));page.goto((base/'simulation.html').as_uri());page.wait_for_function('window.QM10');state=lambda:page.evaluate('QM10.state()');ok(state()['p']=={'a':0,'b':22.5,'n':1000,'speed':1} and state()['mode']==0,'offline direct and defaults')
 cases=list(itertools.product(np.linspace(0,180,61).tolist(),repeat=2));res=page.evaluate('cs=>cs.map(c=>QM10.probabilities(...c))',cases);maxerr=0
 for (a,b),z in zip(cases,res):
  q=math.radians(a-b);p=[math.cos(q)**2/2,math.sin(q)**2/2,math.sin(q)**2/2,math.cos(q)**2/2];maxerr=max(maxerr,max(abs(x-y) for x,y in zip(z,p)));assert np.allclose(z,p,atol=1e-14) and np.allclose(z,m.probabilities(a,b),atol=1e-14) and abs(z[0]+z[1]-.5)<1e-14 and abs(z[0]+z[2]-.5)<1e-14
 ok(True,f'{len(cases)} independent angle probability checks and Python max {maxerr:.3g}')
 vals=page.evaluate('()=>[QM10.theoryE(3),QM10.theoryE(4)]');sg=np.array([1,-1,1,1]);ok(abs(np.dot(vals[0],sg)-2)<1e-14 and abs(np.dot(vals[1],sg)-2*math.sqrt(2))<1e-14,'CHSH theoretical S=2 and 2sqrt(2)');ok(all(abs(np.dot(sg,[A0*B0,A0*B1,A1*B0,A1*B1]))==2 for A0,A1,B0,B1 in itertools.product((-1,1),repeat=4)),'16 deterministic local strategies bound')
 for mode in range(5):
  z=page.evaluate('md=>{let seed=123456+md;let rng=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};let d=QM10.simulate(300000,md,0,45,rng);let c=[0,0,0,0],g=Array.from({length:4},()=>[0,0,0,0]);d.out.forEach((v,i)=>{c[v]++;g[d.group[i]][v]++});return {c,g,theory:QM10.expected(md,0,45)}}',mode);c=np.array(z['c'])/300000;ok(np.max(abs(c-z['theory']))<.008 and abs(c[0]+c[1]-.5)<.008 and abs(c[0]+c[2]-.5)<.008,f'mode {mode+1}: 300000 deterministic samples')
  if mode>=3:
   g=np.array(z['g']);s=np.sum(g,axis=1);E=(g[:,0]+g[:,3]-g[:,1]-g[:,2])/s;ok(np.max(abs(s/300000-.25))<.008 and abs(np.dot(E,sg)-(2 if mode==3 else 2*math.sqrt(2)))<.02,'uniform independent settings and CHSH sampled')
 def wait():page.wait_for_timeout(75)
 def num(k,v):f=page.locator('#'+k+'-field');f.fill(str(v).replace('.',','));f.press('Enter');wait()
 ok(page.locator('#a-field').is_disabled() and page.locator('#prev').is_disabled(),'initial control state');ok('unabhängige Münzen' in page.locator('#guide').inner_text(),'guided start')
 page.locator('#next').click();wait();ok(state()['mode']==1 and state()['display']['counts'][1:3]==[0,0],'step 2 correlation')
 page.locator('#next').click();wait();ok(state()['mode']==2 and page.locator('#a-field').is_enabled() and page.locator('#angle45').is_enabled(),'step 3 enables analyzer controls')
 for id,v in [('equal',0),('angle45',45),('angle90',90)]:page.locator('#'+id).click();wait();ok(state()['p']['a']==0 and state()['p']['b']==v and np.allclose(state()['display']['theory'],m.probabilities(0,v)),f'preset {v}')
 num('a',12.5);num('b',37.5);ok(state()['p']['a']==12.5 and state()['p']['b']==37.5 and np.allclose(state()['display']['theory'],m.probabilities(12.5,37.5)),'decimal entry and model synchronous');page.locator('#a-range').fill('45');wait();ok(state()['p']['a']==45 and page.locator('#a-field').input_value()=='45','range sync');num('b','NaN');ok('Ungültige' in page.locator('#msg').inner_text() and state()['p']['b']==37.5,'invalid entry');num('n',5020);ok(state()['p']['n']==5000 and state()['display']['N']==5000,'clamp sample count');num('n',1200)
 page.locator('#next').click();wait();ok(state()['mode']==3 and abs(state()['display']['ST']-2)<1e-12 and page.locator('#a-field').is_disabled(),'step 4 Bell local');page.locator('#next').click();wait();ok(state()['mode']==4 and abs(state()['display']['ST']-2*math.sqrt(2))<1e-12 and page.locator('#next').is_disabled(),'step 5 Bell quantum');page.screenshot(path=str(base/'tests/QM10_HTML_Bell.png'))
 page.locator('#rewind').click();wait();ok(state()['display']['N']==0 and state()['display']['S'] is None,'rewind no fake Bell value');page.locator('#play').click();page.wait_for_timeout(420);page.locator('#play').click();wait();n=state()['display']['N'];page.wait_for_timeout(250);ok(0<n<state()['p']['n'] and state()['display']['N']==n and not state()['running'],'animation pause');page.locator('#new').click();wait();ok(state()['display']['N']==state()['p']['n'],'new sample');page.locator('#prev').click();wait();ok(state()['mode']==3,'previous learning step');page.locator('#reset').click();wait();ok(state()['p']=={'a':0,'b':22.5,'n':1000,'speed':1} and state()['mode']==0,'full reset')
 def layout(w,h,dpr):
  C=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True);p=C.new_page();p.on('pageerror',lambda e:err.append(str(e)));p.goto((base/'simulation.html').as_uri());p.wait_for_function('window.QM10');p.wait_for_timeout(180);ok(p.evaluate('document.documentElement.scrollWidth <= innerWidth && document.documentElement.scrollHeight <= innerHeight+2'),'no document overflow '+str((w,h,dpr)));ok(p.evaluate('Array.from(document.querySelectorAll("canvas")).every(c=>{let b=c.getBoundingClientRect();return b.width>100&&b.height>100&&c.width===Math.round(b.width*devicePixelRatio)&&c.height===Math.round(b.height*devicePixelRatio)&&Math.abs(c.getContext("2d").getTransform().a-devicePixelRatio)<1e-10})'),'DPR/backing scale');p.screenshot(path=str(base/'tests'/f'QM10_HTML_{w}x{h}_DPR{dpr}.png'));p.locator('#mode').select_option('4');p.wait_for_timeout(180);p.set_viewport_size({'width':w+10,'height':h+10});p.wait_for_timeout(180);ok(p.evaluate('QM10.state().mode===4 && document.documentElement.scrollHeight<=innerHeight+2 && Array.from(document.querySelectorAll("canvas")).every(c=>Math.abs(c.getContext("2d").getTransform().a-devicePixelRatio)<1e-10)'),'resize, repeated redraw / Bell mode');C.close()
 for w,h,dpr in [(1024,768,1),(1366,768,1),(1920,1080,1),(1366,768,1.25),(1366,768,1.5),(1366,768,2)]:layout(w,h,dpr)
 for mode in ('1','2','3'):
  page.locator('#mode').select_option(mode);wait();page.screenshot(path=str(base/'tests'/f'QM10_HTML_Schritt{int(mode)+1}.png'))
 ok(not err and all(u.startswith('file:') for u in urls),'no runtime errors or external resources');browser.close()
print(f'{count}/{count} Prüfgruppen bestanden')
