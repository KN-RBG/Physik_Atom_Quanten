import os,pathlib,sys,json,hashlib,importlib.util,itertools,math
import numpy as np
from playwright.sync_api import sync_playwright
base=pathlib.Path(__file__).resolve().parents[1];src=base.parent/'12/franck_hertz.py'
if not src.exists():src=base/'franck_hertz.py'
spec=importlib.util.spec_from_file_location('reference12',src);ref=importlib.util.module_from_spec(spec);spec.loader.exec_module(ref)
results=[];errors=[];requests=[]
def check(name,ok,detail=''):
 results.append({'name':name,'passed':bool(ok),'detail':str(detail)});print('PASS' if ok else 'FAIL',name,detail,flush=True)
def near(a,b,rtol=1e-10,atol=1e-10):return np.allclose(a,b,rtol=rtol,atol=atol)
def new(b,w,h,dpr=1):
 c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True);pg=c.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('request',lambda r:requests.append(r.url));pg.goto((base/'simulation.html').as_uri());pg.wait_for_timeout(200);return c,pg
def st(pg):return pg.evaluate('({p,gas,E0,seed,tau,running,N:measurements.length})')
def field(pg,k,v):pg.locator('#'+k+'-field').fill(str(v));pg.locator('#'+k+'-field').press('Enter');pg.wait_for_timeout(100)
def slider(pg,k,v):pg.locator('#'+k+'-range').evaluate('(e,v)=>{e.value=String(v);e.dispatchEvent(new Event("input",{bubbles:true}))}',v);pg.wait_for_timeout(100)
def shot(pg,n):pg.wait_for_timeout(120);pg.screenshot(path=str(base/'tests'/n),full_page=True,scale='css')
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
 c,pg=new(b,1366,768);default=st(pg)
 check('Freigegebener Python-SHA',hashlib.sha256(src.read_bytes()).hexdigest()=='34f79a3912ec0b0987e6273118cb784424a6337093e53a07a9d4f4397325483f')
 check('Offline-Start',default['p']['U']==12 and default['gas'] and pg.locator('canvas').count()==3)
 check('Hg-Standard ohne Vakuum, Maxima an',not pg.locator('#compare').is_checked() and pg.locator('#peakmarks').is_checked())
 shot(pg,'QM12_HTML_Hg_1366x768.png')
 for k,v in [('U',15.2),('G',1.7),('K',1),('w',.8),('speed',2)]:
  field(pg,k,str(v).replace('.',','));check('Eingabe '+k,st(pg)['p'][k]==v)
 field(pg,'U','NaN');check('NaN abgelehnt',st(pg)['p']['U']==15.2)
 slider(pg,'U',16);check('Regler',st(pg)['p']['U']==16)
 pg.locator('#measure').click();check('Virtueller Messpunkt',st(pg)['N']==1)
 pg.locator('[name=gas][value=false]').check();check('Vakuum',not st(pg)['gas']);pg.locator('#measure').click();check('Vakuum-Messwert',st(pg)['N']==2)
 pg.locator('#compare').check();check('Vergleich an',pg.locator('#compare').is_checked());shot(pg,'QM12_HTML_Vergleich_1366x768.png')
 pg.locator('#compare').uncheck();shot(pg,'QM12_HTML_Vakuum_1366x768.png')
 pg.locator('#clear').click();check('Messreihe löschen',st(pg)['N']==0)
 pg.locator('#next').click();check('Neue Startenergie',0<=st(pg)['E0']<=st(pg)['p']['w'])
 pg.locator('#play').click();pg.wait_for_timeout(500);pg.locator('#play').click();t=st(pg)['tau'];check('Animation und Pause',t>0 and not st(pg)['running']);pg.wait_for_timeout(150);check('Pause hält Zustand',st(pg)['tau']==t)
 pg.locator('#rewind').click();check('Anfang',st(pg)['tau']==0)
 pg.locator('#scan').check();pg.locator('#play').click();pg.wait_for_timeout(600);pg.locator('#play').click();check('Scan erhöht Spannung',st(pg)['p']['U']>16)
 pg.locator('#reset').click();check('Vollständiger Reset',st(pg)==default and not pg.locator('#compare').is_checked() and pg.locator('#peakmarks').is_checked() and not pg.locator('#scan').is_checked())
 pg.locator('#peakmarks').uncheck();check('Maxima aus',not pg.locator('#peakmarks').is_checked());pg.locator('#peakmarks').check();check('Maxima an',pg.locator('#peakmarks').is_checked())
 check('nA und U-Max 28',pg.locator('#read').inner_text().endswith('nA') and pg.locator('#U-range').get_attribute('max')=='28')
 cases=list(itertools.product([0,2,4.9,6.25,9.8,11.15,16.05,25,28],[0,1.5,3],[0,.5],[0,.65,1.5],[True,False]))
 vals=pg.evaluate('cases=>cases.map(z=>[fraction(...z),current(...z)])',cases);worst=0;rng=np.random.default_rng(20261225)
 for z,(f,I) in zip(cases,vals):
  U,G,K,w,gas=z;r=ref.fraction(*z);Iref=ref.current(*z);worst=max(worst,abs(f-r))
  check(f'Python-Parität {z}',abs(r-f)<1e-10 and abs(I-Iref)<1e-8)
  A=max(0,U-K);Es=rng.beta(2,2,30000)*w;pos=np.zeros(len(Es));N=np.zeros(len(Es),int);active=np.ones(len(Es),bool)
  if gas and A>0:
   for j in range(1,1+int((A+w)/4.9)):
    pos=np.maximum(pos,(j*4.9-Es)/A)+rng.exponential(ref.FREE_PATH,len(Es));active&=pos<=1;N+=active
  empirical=np.mean(Es+A-4.9*N>=G-1e-12)
  check(f'Unabhängige MC-Durchlassquote {z}',abs(empirical-f)<.025)
 print('max Python-Durchlassabweichung',worst,flush=True)
 pyu,pyv=ref.curve(1.5,.5,1.5,True);js=pg.evaluate('curve(1.5,.5,1.5,true)');check('Komplette Standardkurve 561 Punkte',near(js['us'],pyu) and near(js['ys'],pyv))
 inds=pg.evaluate('(()=>{let z=curve(1.5,.5,1.5,true);return peakIndices(z.us,z.ys)})()')
 check('Fünf Maxima, 4,90 V',len(inds)==5 and near(np.diff(pyu[inds]),4.9) and near(pyu[inds],[4.3,9.2,14.1,19,23.9]))
 mins=np.where((pyv[1:-1]<pyv[:-2])&(pyv[1:-1]<pyv[2:])&(pyu[1:-1]>4))[0]+1
 check('Wachsende Maxima/Minima/Tiefen, Anstieg nach fünftem Minimum',np.all(pyv[mins]>0) and np.all(np.diff(pyv[inds])>0) and np.all(np.diff(pyv[mins])>0) and np.all(np.diff(pyv[inds]-pyv[mins])>0) and pyv[-1]>pyv[inds[-1]])
 zcases=list(itertools.product([0,.3,1.5],[0,4.9,9.8,12,28],[0,1.5,3],[0,.5],[True,False],[0,19]))
 rs=pg.evaluate('cases=>cases.map(z=>profile(...z))',zcases)
 for z,v in zip(zcases,rs):
  E0,U,G,K,g,seed=z;A=max(0,U-K);coll=v['coll'];en=E0+A-4.9*len(coll)
  check(f'Energiebilanz, Stoßschwellen, Gegenfeld {z}',np.all(np.diff(v['x'])>=0) and min(v['e'])>=0 and abs(v['en']-en)<1e-9 and all(E0+A*t-(j+1)*4.9>=-1e-10 for j,t in enumerate(coll)) and v['ok']==(en>=G-1e-12) and abs(v['e'][-1]-(max(0,en-G) if v['ok'] else 0))<1e-9)
 for w,h,dpr in [(1024,768,1),(1366,768,1.25),(1366,768,1.5),(1366,768,2),(1920,1080,1)]:
  cc,q=new(b,w,h,dpr);q.locator('#measure').click();q.wait_for_timeout(100)
  dims=q.evaluate('()=>({sw:document.documentElement.scrollWidth,sh:document.documentElement.scrollHeight,cs:[...document.querySelectorAll("canvas")].map(x=>{let r=x.getBoundingClientRect();return [r.width,r.height,x.width,x.height]})})')
  check(f'Layout/DPR {w}x{h}/{dpr}',dims['sw']<=w+1 and dims['sh']<=h+1 and all(r[0]>100 and r[1]>80 and r[2]==round(r[0]*dpr) and r[3]==round(r[1]*dpr) for r in dims['cs']),dims)
  shot(q,f'QM12_HTML_{w}x{h}_DPR{str(dpr).replace(".","")}.png');cc.close()
 pg.set_viewport_size({'width':1024,'height':768});pg.wait_for_timeout(120);check('Resize ohne Zustandsverlust',st(pg)==default)
 check('Keine JS-Fehler',not errors,errors);check('Keine externen Ressourcen',all(x.startswith('file:') for x in requests),requests);c.close();b.close()
(base/'tests/results_HTML.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));print('FINAL',sum(r['passed'] for r in results),'/',len(results));sys.exit(0 if all(r['passed'] for r in results) else 1)
