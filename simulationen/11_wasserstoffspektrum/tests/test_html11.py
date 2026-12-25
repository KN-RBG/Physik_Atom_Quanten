import sys,os,math,itertools,importlib.util,pathlib,time
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).resolve().parent
PYFILE=here.parents[1]/'11/wasserstoffspektrum.py';spec=importlib.util.spec_from_file_location('qm11p',PYFILE);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
EXE=os.getenv('CHROMIUM_EXECUTABLE') or str(here.parents[2]/'release-tools/chromium');HTML=(here.parent/'simulation.html').as_uri()
checks=[]; errors=[]; rem=[]
def check(n,x):checks.append(bool(x));print('PASS' if x else 'FAIL',n,flush=True)
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=EXE,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-proxy-server']);print('Chromium',browser.version,flush=True)
 def page(w=1366,h=768,d=1):
  cx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=d,offline=True);pg=cx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('request',lambda r:rem.append(r.url) if r.url.startswith(('http:','https:')) else None);pg.goto(HTML);pg.wait_for_function('window.qm11!==undefined');pg.wait_for_timeout(120);return cx,pg
 cx,p=page();s=lambda:p.evaluate('qm11.snapshot()')
 def entry(k,v):
  t=p.locator('#'+k+'-field');t.fill(str(v));t.press('Enter');p.wait_for_timeout(40)
 check('offline',p.evaluate('navigator.onLine') is False)
 E0=4.135667696923859e-15*299792458*10973731.56816/(1+1/1836.15267343)
 rows=[(lo,hi) for lo in range(1,10) for hi in range(lo+1,11)];out=p.evaluate('r=>r.map(([a,b])=>qm11.transition(a,b))',rows)
 for (lo,hi),(de,f,w) in zip(rows,out):
  ref=E0*(1/lo**2-1/hi**2);check('transition '+str((lo,hi)),abs(de-ref)<1e-12 and abs(de-m.transition(lo,hi)[0])<1e-12 and abs(f/m.transition(lo,hi)[1]-1)<1e-14 and abs(w/m.transition(lo,hi)[2]-1)<1e-14 and abs(f*4.135667696923859e-15-de)<1e-12 and abs(w*f/299792458e9-1)<1e-14)
 rows=[dict(lower=lo,upper=hi,mode=mode,incoming=inc,series=0,zoom=False) for lo,hi in rows for mode in range(3) for inc in [0,float(m.transition(lo,hi)[0]),max(0,m.transition(lo,hi)[0]-.01),min(16,m.transition(lo,hi)[0]+.01),16]];out=p.evaluate('rows=>rows.map(qm11.outcome)',rows)
 for q,o in zip(rows,out):
  r=m.outcome(m.Params(**q));check('outcome '+str(q),o[0]==r[0] and abs(o[1]-r[1])<1e-12 and abs(o[2]-r[2])<1e-12)
 check('series 7 counts',p.evaluate('()=>Array.from({length:7},(_,i)=>qm11.lines(i).length)')==[len(m.lines(i)) for i in range(7)])
 check('known Hα Hβ and Lyman α',abs(p.evaluate('qm11.transition(2,3)[2]')-656.47)<.02 and abs(p.evaluate('qm11.transition(2,4)[2]')-486.27)<.02 and abs(p.evaluate('qm11.transition(1,2)[2]')-121.568)<.02)
 for i in range(7):
  p.locator('#preset').select_option(str(i));g=s();lo,hi,mode,inc=m.PRESET_VALUES[i];check('preset '+str(i),g['lower']==lo and g['upper']==hi and g['mode']==mode and abs(g['incoming']-(m.transition(lo,hi)[0] if inc is None else inc))<1e-12 and g['phase']==0)
 p.locator('#reset').click();check('start defaults and no incoming',s()['mode']==0 and s()['lower']==2 and p.locator('#incoming-field').is_disabled())
 p.locator('#upper-range').focus();p.keyboard.press('End');check('native slider',s()['upper']==10)
 entry('lower','3');check('entry level',s()['lower']==3);entry('upper','2');check('reject crossed levels',s()['upper']==10)
 p.locator('#mode').select_option('1');entry('incoming','1,25');check('decimal comma',s()['incoming']==1.25);p.locator('#match').click();check('match resonance',abs(s()['incoming']-m.transition(3,10)[0])<1e-12)
 p.locator('#play').click();p.wait_for_timeout(400);a=s();check('animation advances',a['running'] and 0<a['phase']<1);p.locator('#play').click();b=s();p.wait_for_timeout(150);check('pause stable',not s()['running'] and s()['phase']==b['phase']);p.locator('#play').click();p.wait_for_timeout(2100);check('completed discrete change',s()['phase']==1 and p.evaluate('qm11.levelNow()')==10 and p.locator('#play').inner_text()=='Erneut');p.locator('#begin').click();check('rewind',s()['phase']==0 and p.evaluate('qm11.levelNow()')==3)
 p.locator('#preset').select_option('4');p.locator('#play').click();p.wait_for_timeout(2200);check('nonresonance no transition',p.evaluate('qm11.levelNow()')==2);p.locator('#preset').select_option('5');p.wait_for_timeout(120);check('stoß surplus', 'Restenergie' in p.locator('#balance').inner_text());p.locator('#series').select_option('2');p.locator('#zoom').check();p.wait_for_timeout(50)
 for id,target in [('visible',486.27),('spectrum',656.47)]:
  b=p.evaluate('qm11.boxes().'+id);r=p.locator('#'+id).bounding_box();v=target if id=='visible' else math.log10(target);p.mouse.click(r['x']+b['L']+b['W']*(v-b['xmin'])/(b['xmax']-b['xmin']),r['y']+b['T']+b['H']/2);p.wait_for_timeout(70);check('click spectrum '+id,s()['lower']==2 and s()['upper']==(4 if id=='visible' else 3))
 p.locator('#reset').click();check('reset all',s()['lower']==2 and s()['upper']==3 and s()['mode']==0 and s()['series']==0 and not s()['zoom'] and s()['phase']==0);cx.close()
 for w,h,dpr in ((1024,768,1),(1366,768,1.25),(1920,1080,1.5),(1024,768,2)):
  cx,p=page(w,h,dpr)
  for i,name in ((0,'Emission'),(3,'Absorption'),(5,'Stoss')):
   p.locator('#preset').select_option(str(i));p.wait_for_timeout(70);p.screenshot(path=str(here/f'QM11_HTML_{name}_{w}x{h}_DPR{dpr}.png'),full_page=True);r=p.evaluate('''()=>({w:document.documentElement.scrollWidth,h:document.documentElement.scrollHeight,can:[...document.querySelectorAll('canvas')].every(c=>{let b=c.getBoundingClientRect();return b.width>100&&b.height>100&&Math.abs(c.width-Math.round(b.width*devicePixelRatio))<=1&&Math.abs(c.height-Math.round(b.height*devicePixelRatio))<=1}),controls:[...document.querySelectorAll('button, input, select')].every(e=>{let b=e.getBoundingClientRect();return b.x>=0&&b.right<=innerWidth+1&&b.width>0&&b.height>0})})''');check(f'layout {name} {w} {h} DPR {dpr}: {r}',r['w']<=w+1 and r['h']<=h+1 and r['can'] and r['controls'])
  cx.close()
 check('no JS exceptions / remote requests',not errors and not rem);print('ERRORS',errors,'REMOTE',rem);browser.close()
print(f'RESULT {sum(checks)}/{len(checks)}',flush=True);assert all(checks)
