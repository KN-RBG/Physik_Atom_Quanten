import sys,os,math,itertools,importlib.util,pathlib
import numpy as np
from scipy.linalg import expm
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).resolve().parent
PYFILE=here.parent/'laser_quantenmodell.py'
if not PYFILE.exists(): PYFILE=here.parents[1]/'17/laser_quantenmodell.py'
spec=importlib.util.spec_from_file_location('qm17p',PYFILE);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
EXE=os.getenv('CHROMIUM_EXECUTABLE') or str(here.parents[2]/'release-tools/chromium');HTML=(here.parent/'simulation.html').as_uri()
checks=[]; errors=[]; rem=[]
def check(n,x):checks.append(bool(x));print('PASS' if x else 'FAIL',n,flush=True)
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=EXE,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-proxy-server']);print('Chromium',browser.version,flush=True)
 def page(w=1366,h=768,d=1):
  cx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=d,offline=True);pg=cx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('request',lambda r:rem.append(r.url) if r.url.startswith(('http:','https:')) else None);pg.goto(HTML);pg.wait_for_function('window.qm17!==undefined');pg.wait_for_timeout(120);return cx,pg
 cx,p=page();s=lambda:p.evaluate('qm17.snapshot()')
 def entry(k,v,pg=p):
  t=pg.locator('#'+k+'-field');t.fill(str(v));t.press('Enter');pg.wait_for_timeout(70)
 check('offline',p.evaluate('navigator.onLine') is False)
 rows=list(itertools.product([0,.6,1.2,2],[0,.15,1,2],[[1,0,0],[0,1,0],[0,0,1],[.2,.3,.5]],[0,.05,.3,2,10,20]));out=p.evaluate('rows=>rows.map(([pump,stim,pop,t])=>qm17.evolve({pump,stim},pop,t))',rows)
 maxerr=0
 for (P,S,pop,t),js in zip(rows,out):
  A=np.array([[-P-S,.25+S,0],[S,-.25-S,4],[P,0,-4]])
  ref=expm(A*t)@np.array(pop);err=np.max(np.abs(np.array(js)-ref));maxerr=max(err,maxerr);py=m.evolve(m.Params(pump=P,stim=S),pop,t)
  check(f'uniformization {P}/{S}/{pop}/{t}: {err:.3g}',err<1e-12 and max(abs(np.array(js)-py))<1e-12 and min(js)>=-1e-13 and abs(sum(js)-1)<1e-12)
 print('max independent deviation',maxerr,flush=True)
 for ev,x in itertools.product(range(3),[0,.13,.5,1.3,2.7]):
  u,v=p.evaluate('([a,b])=>qm17.eventWaves(a,b)',[ev,x]);check('schematic waves '+str((ev,x)),abs(u-math.cos(2*math.pi*x))<1e-12 and ((v is None or math.isnan(v)) if ev==0 else abs(v-math.cos(2*math.pi*x+(1.25 if ev==1 else 0)))<1e-12))
 check('default population',s()['pop']==[1,0,0] and s()['history']==[[0,1,0,0]])
 entry('pump','1,6');entry('stim','0,25');check('entries decimal',s()['pump']==1.6 and s()['stim']==.25);entry('tempo','1,5');check('tempo decimal',s()['tempo']==1.5)
 p.locator('#stim-range').focus();p.keyboard.press('End');check('native slider',s()['stim']==2 and p.locator('#stim-field').input_value()=='2');entry('stim','100');check('invalid rejected',s()['stim']==2 and 'Ungültige' in p.locator('#msg').inner_text())
 p.locator('#play').click();p.wait_for_timeout(500);r=s();check('start actual time & growth',r['running'] and r['t']>0 and len(r['history'])>2 and r['pop'][1]>0 and abs(sum(r['pop'])-1)<1e-12)
 p.locator('#play').click();r=s();p.wait_for_timeout(200);check('pause stable',not s()['running'] and s()['t']==r['t'] and s()['pop']==r['pop'])
 p.locator('#off').click();check('pump off preserves paused state and history',s()['pump']==0 and s()['pop']==r['pop'] and s()['history']==r['history'])
 for i in range(3):p.locator('#event').select_option(str(i));p.wait_for_timeout(50);check('single process '+str(i),s()['event']==i and s()['pop']==r['pop'] and ['Absorption','Spontane','Stimulierte'][i] in p.locator('#eventTitle').inner_text())
 p.locator('#begin').click();check('rewind retains parameters',s()['pump']==0 and s()['event']==2 and s()['t']==0 and s()['pop']==[1,0,0]);p.locator('#reset').click();check('reset all',s()['pump']==1.2 and s()['stim']==.15 and s()['tempo']==1 and s()['event']==2 and s()['pop']==[1,0,0] and not s()['running']);cx.close()
 for w,h,dpr in ((1024,768,1),(1366,768,1.25),(1920,1080,1.5),(1024,768,2)):
  cx,p=page(w,h,dpr);p.locator('#play').click();p.wait_for_timeout(1500);p.locator('#play').click();p.wait_for_timeout(80)
  for i,name in ((0,'Absorption'),(1,'Spontan'),(2,'Stimuliert')):
   p.locator('#event').select_option(str(i));p.wait_for_timeout(70);p.screenshot(path=str(here/f'QM17_HTML_{name}_{w}x{h}_DPR{dpr}.png'),full_page=True);r=p.evaluate('''()=>({w:document.documentElement.scrollWidth,h:document.documentElement.scrollHeight,can:[...document.querySelectorAll('canvas')].every(c=>{let b=c.getBoundingClientRect();return b.width>100&&b.height>100&&Math.abs(c.width-Math.round(b.width*devicePixelRatio))<=1&&Math.abs(c.height-Math.round(b.height*devicePixelRatio))<=1}),controls:[...document.querySelectorAll('button, input, select')].every(e=>{let b=e.getBoundingClientRect();return b.x>=0&&b.right<=innerWidth+1&&b.width>0&&b.height>0})})''');check(f'layout {name} {w} {h} DPR {dpr}: {r}',r['w']<=w+1 and r['h']<=h+1 and r['can'] and r['controls'])
  cx.close()
 check('no JS exceptions / remote requests',not errors and not rem);print('ERRORS',errors,'REMOTE',rem);browser.close()
print(f'RESULT {sum(checks)}/{len(checks)}',flush=True);assert all(checks)
