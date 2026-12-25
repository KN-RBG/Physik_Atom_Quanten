import sys,os,math,itertools,importlib.util
from pathlib import Path
import numpy as np
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parents[1];src=base.parent/'07'/'quantenradierer.py'
if not src.exists():src=base/'quantenradierer.py'
spec=importlib.util.spec_from_file_location('quantenradierer',src);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
count=0
def ok(c,label):
 global count
 assert c,label
 count+=1;print('PASS',label,flush=True)
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH',str(base.parent.parent/'release-tools/chromium')),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote']);ctx=browser.new_context(viewport={'width':1366,'height':768},offline=True);page=ctx.new_page();err=[];urls=[];page.on('pageerror',lambda e:err.append(str(e)));page.on('request',lambda r:urls.append(r.url));page.goto((base/'simulation.html').as_uri());page.wait_for_function('window.QM07');state=lambda:page.evaluate('QM07.state()');ok(state()['p']==m.DEFAULT and state()['mode']==0,'offline direct and defaults')
 xx=np.linspace(-3,3,121);cases=list(itertools.product((0,17.5,45,90,135,180),(0,45,90,180),(0,30,45,90,135),(-45,0,45,180)));vals=page.evaluate('args=>args[0].map(c=>args[1].map(x=>QM07.densities(x,...c)))',[cases,xx.tolist()]);maxerr=0
 for (a,b,t,p),z in zip(cases,vals):
  rad=np.radians([a,b,t,p]);u=np.array([np.cos(rad[0]),np.sin(rad[0])]);v=np.array([np.cos(rad[1]),np.sin(rad[1])]);pol=np.array([np.cos(rad[2]),np.sin(rad[2])]);per=np.array([-np.sin(rad[2]),np.cos(rad[2])]);psi=u[:,None]+v[:,None]*np.exp(1j*(2*np.pi*xx+rad[3]));plus=abs(pol@psi)**2/12;minus=abs(per@psi)**2/12;refs=np.column_stack((plus+minus,plus,minus));maxerr=max(maxerr,np.max(abs(np.array(z)-refs)));assert np.allclose(z,refs,atol=1e-14) and np.allclose(z,np.array(m.densities(xx,a,b,t,p)).T,atol=1e-14)
 ok(True,f'{len(cases)} independent Jones cases x 121 position values, Python parity max {maxerr:.3g}')
 res=page.evaluate('cs=>cs.map(c=>[QM07.channelProb(...c),QM07.visibility(...c)])',[list(c[:3]) for c in cases]);ok(all(np.allclose(z[0],m.channel_prob(*c[:3])) and np.allclose(z[1],m.visibility(*c[:3])) and abs(z[0][0]+z[0][1]-1)<1e-12 and abs(z[1][0]**2+z[1][-1]**2-1)<1e-12 for c,z in zip(cases,res)),'channel probability and visibility, complementarity all cases')
 r=page.evaluate('()=>Array.from({length:601},(_,i)=>{let x=-3+i/100;let y=i/601;let p=QM07.ringCoordinates(x,y);return [x,QM07.ringToPhase(p[0]**2+p[1]**2)]})');ok(np.max(abs(np.array(r)[:,0]-np.array(r)[:,1]))<1e-12,'601 radial inverse rings')
 sample=np.array(page.evaluate('()=>{let seed=123456;let rng=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};return QM07.sampleEvents(150000,0,90,45,0,rng)}'));ok(abs(np.mean(sample[:,2])-.5)<.004 and abs(np.mean(np.cos(2*np.pi*sample[:,0])*(1-2*sample[:,2]))-.5)<.005 and abs(np.mean(np.cos(2*np.pi*sample[:,0])))<.006,'150000 deterministic sample, channels and complementary Fourier coefficients')
 def wait():page.wait_for_timeout(100)
 def num(k,v):f=page.locator('#'+k+'-field');f.fill(str(v).replace('.',','));f.press('Enter');wait()
 def filtercheck(name,ang,loc=None):
  f=next(z for z in state()['display']['filters'] if z['name']==name);a,b,c,d=f['axis'];actual=math.degrees(math.atan2(d-b,c-a));ok(abs((actual-ang+90)%180-90)<1e-8 and f['angle']==ang and f'{ang:g}'.replace('.',',')+'°' in f['label'] and (loc is None or np.allclose([f['x'],f['y']],loc)),f'filter axis + label + position {name} {ang}')
 filtercheck('P0',45);filtercheck('P3',45,[4.65,2.1]);
 for angle in (0,45,90,135,180):
  for k,n in [('a1','P1'),('a2','P2'),('theta','P3')]:page.locator('#'+k+'-range').fill(str(angle));wait();filtercheck(n,angle,[4.65,2.1] if n=='P3' else None)
 num('a1',27.5);filtercheck('P1',27.5);num('a2',113.5);filtercheck('P2',113.5);num('theta',67.5);filtercheck('P3',67.5,[4.65,2.1]);num('a2','NaN');ok(state()['p']['a2']==113.5 and 'Ungültige' in page.locator('#msg').inner_text(),'invalid entry');page.locator('#orthogonal').click();wait();ok(state()['p']['a2']==90 and state()['p']['theta']==45,'orthogonal preset')
 page.locator('#one').click();page.locator('#hundred').click();wait();ok(state()['events']==101,'101 hits');page.locator('#mode').select_option('1');wait();filtercheck('P3',45,[3.45,2.1]);p=state()['display']['selected'];page.locator('#mode').select_option('2');wait();filtercheck('P3',135,[3.45,2.1]);ok(p+state()['display']['selected']==101 and state()['events']==101,'same cohort, complementary selection');num('theta',135);filtercheck('P3',45,[3.45,2.1]);ok(state()['events']==0,'edit clears cohort');page.locator('#analysis').uncheck();wait();ok(state()['mode']==0 and not state()['analyzer'] and not any(f['name']=='P3' for f in state()['display']['filters']) and page.locator('#theta-field').is_disabled(),'removed analyzer');page.locator('#analysis').check();wait();ok(state()['mode']==1,'reinsert chooses channel +');filtercheck('P3',135,[3.45,2.1]);page.locator('#play').click();page.wait_for_timeout(350);page.locator('#play').click();wait();n=state()['events'];page.wait_for_timeout(300);ok(n>0 and state()['events']==n and not state()['running'],'animation and pause');page.locator('#clear').click();wait();ok(state()['events']==0,'clear');page.locator('#reset').click();wait();ok(state()['p']==m.DEFAULT and state()['mode']==0,'reset');
 def layout(w,h,dpr):
  C=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True);p=C.new_page();p.on('pageerror',lambda e:err.append(str(e)));p.goto((base/'simulation.html').as_uri());p.wait_for_function('window.QM07');p.wait_for_timeout(100);ok(p.evaluate('document.documentElement.scrollWidth <= innerWidth && document.documentElement.scrollHeight <= innerHeight+2'),'no document overflow '+str((w,h,dpr)));ok(p.evaluate('Array.from(document.querySelectorAll("canvas")).every(c=>{let b=c.getBoundingClientRect();return b.width>100&&b.height>100&&c.width===Math.round(b.width*devicePixelRatio)&&c.height===Math.round(b.height*devicePixelRatio)&&Math.abs(c.getContext("2d").getTransform().a-devicePixelRatio)<1e-10})'),'DPR/backing scale');p.screenshot(path=str(base/'tests'/f'QM07_HTML_{w}x{h}_DPR{dpr}.png'));p.locator('#mode').select_option('2');p.locator('#theta-range').fill('135');p.wait_for_timeout(100);p.set_viewport_size({'width':w+10,'height':h+10});p.wait_for_timeout(100);ok(p.evaluate('QM07.state().display.filters.find(f=>f.name==="P3").angle===45 && Array.from(document.querySelectorAll("canvas")).every(c=>Math.abs(c.getContext("2d").getTransform().a-devicePixelRatio)<1e-10)'),'resize, repeated redraw / analyzer');C.close()
 for w,h,dpr in [(1024,768,1),(1366,768,1),(1920,1080,1),(1366,768,1.25),(1366,768,1.5),(1366,768,2)]:layout(w,h,dpr)
 for mode in ('1','2'):
  page.locator('#mode').select_option(mode);page.locator('#hundred').click();wait();page.screenshot(path=str(base/'tests'/f'QM07_HTML_Kanal{mode}.png'))
 page.locator('#mode').select_option('0');num('theta',135);wait();page.screenshot(path=str(base/'tests/QM07_HTML_P3_ausserhalb.png'));ok(not err and all(u.startswith('file:') for u in urls),'no runtime errors or external resources');browser.close()
print(f'{count}/{count} Prüfgruppen bestanden')
