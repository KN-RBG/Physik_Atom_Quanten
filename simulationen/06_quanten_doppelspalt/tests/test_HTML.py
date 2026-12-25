import os,pathlib,sys,json,hashlib,importlib.util,itertools,math
import numpy as np
from playwright.sync_api import sync_playwright
base=pathlib.Path(__file__).resolve().parents[1];src=base.parent/'06/quanten_doppelspalt.py'
if not src.exists():src=base/'quanten_doppelspalt.py'
spec=importlib.util.spec_from_file_location('reference06',src);ref=importlib.util.module_from_spec(spec);spec.loader.exec_module(ref)
results=[];errors=[];requests=[]
def check(name,ok,detail=''):
 results.append({'name':name,'passed':bool(ok),'detail':str(detail)});print('PASS' if ok else 'FAIL',name,detail,flush=True)
def near(a,b,rtol=1e-10,atol=1e-10):return np.allclose(a,b,rtol=rtol,atol=atol)
def new(b,w,h,dpr=1):
 c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True);p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:requests.append(r.url));p.goto((base/'simulation.html').as_uri());p.wait_for_timeout(120);return c,p
def st(p):return p.evaluate('({mode,slits,rate,running,params,N:hits.length,lam:data.lam})')
def field(p,k,v):p.locator('#'+k+'-field').fill(str(v));p.locator('#'+k+'-field').press('Enter')
def slider(p,k,v):p.locator('#'+k+'-range').evaluate('(e,v)=>{e.value=String(v);e.dispatchEvent(new Event("input",{bubbles:true}))}',v)
def shot(p,n):p.wait_for_timeout(120);p.screenshot(path=str(base/'tests'/n),full_page=True,scale='css')
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
 c,p=new(b,1366,768);default=st(p)
 check('Freigegebener Python-SHA',hashlib.sha256(src.read_bytes()).hexdigest()=='34779be0cbf9a5492d571d57997911ed1dfdb295b5ffe4f8d0b5b6e0a98187c4')
 check('Offline-Start',default['mode']=='photon' and p.locator('canvas').count()==3)
 for k,v in [('lam',650),('d',200),('b1',25),('b2',50),('L',1.25)]:
  p.locator('#one').click();field(p,k,str(v).replace('.',','));check('Eingabe '+k,st(p)['params']['photon'][k]==v and st(p)['N']==0)
 field(p,'L','NaN');check('NaN abgelehnt',st(p)['params']['photon']['L']==1.25)
 for k,v in [('d',180),('b1',35),('b2',45),('rate',100)]:
  slider(p,k,v);check('Regler '+k,st(p)['rate']==v if k=='rate' else st(p)['params']['photon'][k]==v)
 for m in ['classical','photon','electron']:
  p.locator(f'[name=mode][value={m}]').check();check('Objekt '+m,st(p)['mode']==m and st(p)['N']==0)
  for sl in ['left','right','both']:
   p.locator(f'[name=slits][value={sl}]').check();p.locator('#many').click();check(m+' '+sl,st(p)['N']==100)
  check('Wegmarkierung nur quantenmechanisch '+m,p.locator('#which').is_disabled()==(m=='classical'))
  if m!='classical':
   p.locator('#which').check();check('Markierung setzt Statistik zurück '+m,st(p)['N']==0);p.locator('#which').uncheck()
  p.locator('#many').click();p.locator('#theory').uncheck();p.locator('#compare').check();check('Kurven unabhängig und Stichprobe erhalten '+m,st(p)['N']>=100)
  p.locator('#theory').check();p.locator('#compare').uncheck()
  shot(p,'QM06_HTML_'+m+'_1366x768.png')
 p.locator('#clear').click();p.locator('#play').click();p.wait_for_timeout(450);p.locator('#play').click();n=st(p)['N'];check('Animation Treffer und Pause',n>0 and not st(p)['running']);p.wait_for_timeout(160);check('Pause hält Anzahl',st(p)['N']==n)
 p.locator('#reset').click();check('Kompletter Reset',st(p)==default and not p.locator('#which').is_checked() and p.locator('#theory').is_checked() and not p.locator('#compare').is_checked())
 rng=np.random.default_rng(20261225);total=0;worst=0;ind=0
 for m in ref.SP:
  for idx in range(8):
   par={z[0]:float(rng.uniform(z[2],z[3])) for z in ref.SP[m]}
   for sl,wh in itertools.product(['left','right','both'],[False,True]):
    x,y,mix,cdf,lam=ref.distribution(m,par,sl,wh)
    ans=p.evaluate('([m,p,s,w])=>dist(m,p,s,w)',[m,par,sl,wh])
    total+=1;worst=max(worst,float(np.max(abs(np.asarray(ans['y'])-y))))
    check(f'Python-Parität {m}/{idx}/{sl}/{wh}',near(ans['x'],x) and near(ans['y'],y) and near(ans['mix'],mix) and near(ans['cdf'],cdf) and (lam is None and ans['lam'] is None or lam is not None and abs(ans['lam']-lam)<1e-18))
    if m!='classical':
     sc=1e-6 if m=='photon' else 1e-9;d,b1,b2=(par[k]*sc for k in ('d','b1','b2'));u=x*.001/(lam*par['L']);A=b1*np.sinc(b1*u)*np.exp(1j*np.pi*d*u);B=b2*np.sinc(b2*u)*np.exp(-1j*np.pi*d*u)
     raw=abs(A)**2 if sl=='left' else abs(B)**2 if sl=='right' else abs(A)**2+abs(B)**2 if wh else abs(A+B)**2
    else:
     d,b1,b2,L=(par[k] for k in ('d','b1','b2','L'));g=lambda b,z:b*np.exp(-((x-z)/np.hypot(3*L,b/np.sqrt(12)))**2/2)/(np.sqrt(2*np.pi)*np.hypot(3*L,b/np.sqrt(12)));A=g(b1,-d/2);B=g(b2,d/2);raw=A if sl=='left' else B if sl=='right' else A+B
    want=raw/np.trapezoid(raw,x);check(f'Unabhängige Dichte {m}/{idx}/{sl}/{wh}',near(ans['y'],want) and abs(np.trapezoid(ans['y'],x)-1)<1e-10)
    if idx==0:
     rr=rng.random(2000);vals=np.array(p.evaluate('rs=>{let d=data;return rs.map(r=>sample(d,r))}',rr.tolist()));check('Inverse CDF endliche Treffer',np.all(np.isfinite(vals)))
 print('max Dichteabweichung',worst,flush=True)
 for w,h,dpr in [(1024,768,1),(1366,768,1.25),(1366,768,1.5),(1366,768,2),(1920,1080,1)]:
  cc,q=new(b,w,h,dpr);q.locator('#many').click();q.locator('#compare').check();q.wait_for_timeout(100)
  dims=q.evaluate('()=>({sw:document.documentElement.scrollWidth,sh:document.documentElement.scrollHeight,cs:[...document.querySelectorAll("canvas")].map(x=>{let r=x.getBoundingClientRect();return [r.width,r.height,x.width,x.height]})})')
  check(f'Layout/DPR {w}x{h}/{dpr}',dims['sw']<=w+1 and dims['sh']<=h+1 and all(r[0]>100 and r[1]>80 and r[2]==round(r[0]*dpr) and r[3]==round(r[1]*dpr) for r in dims['cs']),dims)
  shot(q,f'QM06_HTML_{w}x{h}_DPR{str(dpr).replace(".","")}.png');cc.close()
 p.set_viewport_size({'width':1024,'height':768});p.wait_for_timeout(120);check('Resize ohne Zustandsverlust',st(p)==default)
 check('Keine JS-Fehler',not errors,errors);check('Keine externen Ressourcen',all(x.startswith('file:') for x in requests),requests);c.close();b.close()
(base/'tests/results_HTML.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));print('FINAL',sum(r['passed'] for r in results),'/',len(results));sys.exit(0 if all(r['passed'] for r in results) else 1)
