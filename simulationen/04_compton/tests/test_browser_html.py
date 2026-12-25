import sys,os,math,itertools,importlib.util
from pathlib import Path
import numpy as np
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parents[1];src=base.parent/'04'/'compton.py'
if not src.exists():src=base/'compton.py'
spec=importlib.util.spec_from_file_location('compton',src);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
count=0
def ok(c,label):
 global count
 assert c,label
 count+=1;print('PASS',label,flush=True)
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH',str(base.parent.parent/'release-tools/chromium')),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
 ctx=browser.new_context(viewport={'width':1366,'height':768},offline=True);page=ctx.new_page();err=[];urls=[];page.on('pageerror',lambda e:err.append(str(e)));page.on('request',lambda r:urls.append(r.url));page.goto((base/'simulation.html').as_uri());page.wait_for_function('window.QM04')
 state=lambda:page.evaluate('QM04.state()');ok(state()['p']=={'w':25,'b':90,'speed':1},'Offline and defaults')
 cases=[[float(w),b] for w in np.geomspace(1,1000,51) for b in range(181)];vals=page.evaluate('cs=>cs.map(x=>QM04.scatter(...x))',cases);maxabs=0
 for (w,b),z in zip(cases,vals):
  ref=m.scatter(w,b);r=math.radians(b);ind= [w+m.LC*(1-math.cos(r)),m.HC/w,m.HC/w/(1+m.HC/w/m.M*(1-math.cos(r)))];ind += [ind[1]-ind[2],ind[1]-ind[2]*math.cos(r),-ind[2]*math.sin(r)]
  q=[z[k] for k in ('wp','e','ep','T','px','py')];maxabs=max(maxabs,max(abs(a-b) for a,b in zip(q,ind)));assert np.allclose(q,ref,rtol=1e-12,atol=1e-8) and np.allclose(q,ind,rtol=1e-12,atol=1e-8)
 ok(True,f'{len(cases)} independent kinematics + Python, max absolute error {maxabs:.3g}')
 def num(k,v):f=page.locator('#'+k+'-field');f.fill(str(v).replace('.',','));f.press('Enter');page.wait_for_timeout(60)
 def wait():page.wait_for_timeout(75)
 def check_angle(b):
  z=state()['display'];ok(abs(z['b']-b)<1e-7 and abs(math.degrees(math.atan2(z['q'][1],z['q'][0]))-b)<1e-8 and np.allclose(m.scatter(state()['p']['w'],b),[z['V'][k] for k in ('wp','e','ep','T','px','py')],atol=1e-8),'display angle, momentum and energy synchronized')
 for b in (0,1,45,90,135,180):num('b',b);check_angle(b);ok(f'{b}°' in page.locator('#angle').inner_text(),'numerical angle label')
 num('w',1000);num('b',1);ok('10' in page.locator('#energyvals').inner_text(),'scientific display tiny kinetic energy');num('b','NaN');ok(state()['p']['b']==1 and 'Ungültige' in page.locator('#msg').inner_text(),'invalid input');num('b',181);check_angle(180)
 page.locator('#rewind').click();wait();check_angle(0);ok('Ziel: 180°' in page.locator('#angle').inner_text(),'target at rewind')
 page.locator('#play').click();page.wait_for_timeout(450);page.locator('#play').click();wait();q=state();ok(0<q['progress']<1 and not q['running'] and 'Ziel: 180°' in page.locator('#angle').inner_text(),'scan paused + target');check_angle(q['display']['b'])
 page.locator('#b-range').fill('47');wait();check_angle(47);ok(state()['progress']==1 and not state()['running'] and page.locator('#b-field').input_value()=='47','slider after pause')
 page.locator('#play').click();page.wait_for_timeout(120);num('b',123);check_angle(123);ok(not state()['running'] and state()['progress']==1,'manual edit interrupts scan')
 page.locator('#reset').click();wait();ok(state()['p']=={'w':25,'b':90,'speed':1},'full reset')
 def layout(width,height,dpr):
  C=browser.new_context(viewport={'width':width,'height':height},device_scale_factor=dpr,offline=True);p=C.new_page();p.on('pageerror',lambda e:err.append(str(e)));p.goto((base/'simulation.html').as_uri());p.wait_for_function('window.QM04');p.wait_for_timeout(130);ok(p.evaluate('document.documentElement.scrollWidth <= innerWidth && document.documentElement.scrollHeight <= innerHeight+2'),'no document overflow '+str((width,height,dpr)));ok(p.evaluate('Array.from(document.querySelectorAll("canvas")).every(c=>{let b=c.getBoundingClientRect();return b.width>100&&b.height>100&&c.width===Math.round(b.width*devicePixelRatio)&&c.height===Math.round(b.height*devicePixelRatio)&&Math.abs(c.getContext("2d").getTransform().a-devicePixelRatio)<1e-10})'),'DPR/backing scale');p.screenshot(path=str(base/'tests'/f'QM04_HTML_{width}x{height}_DPR{dpr}.png'));p.locator('#b-range').fill('133');p.wait_for_timeout(70);p.set_viewport_size({'width':width+10,'height':height+10});p.wait_for_timeout(70);ok(p.evaluate('QM04.state().display.b===133 && Array.from(document.querySelectorAll("canvas")).every(c=>Math.abs(c.getContext("2d").getTransform().a-devicePixelRatio)<1e-10)'),'resize and redraw');C.close()
 for w,h,dpr in [(1024,768,1),(1366,768,1),(1920,1080,1),(1366,768,1.25),(1366,768,1.5),(1366,768,2)]:layout(w,h,dpr)
 num('b',135);page.screenshot(path=str(base/'tests/QM04_HTML_135Grad.png'));ok(not err and all(u.startswith('file:') for u in urls),'no runtime errors or external resources');browser.close()
print(f'{count}/{count} Prüfgruppen bestanden')
