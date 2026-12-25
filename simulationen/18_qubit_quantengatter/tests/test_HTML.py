import os,pathlib,sys,json,hashlib,importlib.util,itertools,math
import numpy as np
from playwright.sync_api import sync_playwright
base=pathlib.Path(__file__).resolve().parents[1];src=base.parent/'18/qubit_quantengatter.py'
if not src.exists():src=base/'qubit_quantengatter.py'
spec=importlib.util.spec_from_file_location('reference18',src);ref=importlib.util.module_from_spec(spec);spec.loader.exec_module(ref)
results=[];errors=[];requests=[]
def check(name,ok,detail=''):
 results.append({'name':name,'passed':bool(ok),'detail':str(detail)});print('PASS' if ok else 'FAIL',name,detail,flush=True)
def near(a,b,rtol=1e-10,atol=1e-10):return np.allclose(a,b,rtol=rtol,atol=atol)
def cx(a):
 if a is None:return None
 a=np.asarray(a);return a[...,0]+1j*a[...,1]
def new(b,w,h,dpr=1):
 c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True);pg=c.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('request',lambda r:requests.append(r.url));pg.goto((base/'simulation.html').as_uri());pg.wait_for_timeout(120);return c,pg
def st(pg):return pg.evaluate('({p,mode,target,basis,mix,lesson,rho,v,steps,counts,lastResult,running})')
def field(pg,k,v):pg.locator('#'+k+'-field').fill(str(v));pg.locator('#'+k+'-field').press('Enter')
def slider(pg,k,v):pg.locator('#'+k+'-range').evaluate('(e,v)=>{e.value=String(v);e.dispatchEvent(new Event("input",{bubbles:true}))}',v)
def shot(pg,n):pg.wait_for_timeout(120);pg.screenshot(path=str(base/'tests'/n),full_page=True,scale='css')
def probs(pg,bb):return pg.evaluate('b=>probabilities(rho,b)',bb)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
 c,pg=new(b,1366,768);default=st(pg)
 check('Freigegebener Python-SHA',hashlib.sha256(src.read_bytes()).hexdigest()=='57fba75b09b63f056866acfef769821d7a66337e9b3850850e48fbff839a752a')
 check('Offline-Start 3 Canvas',default['lesson']==0 and pg.locator('canvas').count()==3)
 check('CNOT und Qubit 2 deaktiviert',pg.locator('#CNOT').is_disabled() and pg.locator('[name=target][value="1"]').is_disabled())
 for k,v in [('theta',75.5),('phi',123.5),('gamma',225),('rate',50)]:
  field(pg,k,str(v).replace('.',','));check('Eingabe '+k,st(pg)['p'][k]==v)
 field(pg,'theta','NaN');check('NaN abgelehnt',st(pg)['p']['theta']==75.5)
 for k,v in [('theta',135),('phi',180),('gamma',90),('rate',70)]:
  slider(pg,k,v);check('Regler '+k,st(pg)['p'][k]==v)
 pg.locator('#mix').check();check('Gemisch',st(pg)['mix'] and st(pg)['v'] is None);pg.locator('#mix').uncheck()
 for k in ['X','Z','H','S']:
  before=st(pg);pg.locator('#'+k).click();after=st(pg);a,bv=ref.evolve(cx(before['rho']),cx(before['v']),ref.gate_matrix(k));check('Gatter '+k,near(cx(after['rho']),a) and near(cx(after['v']),bv))
 pg.locator('[name=mode][value=two]').check();check('Zwei Qubits, freie Erkundung',st(pg)['mode']=='two' and st(pg)['lesson']==7 and not pg.locator('#CNOT').is_disabled())
 pg.locator('[name=target][value="1"]').check();before=st(pg);pg.locator('#X').click();after=st(pg);a,bv=ref.evolve(cx(before['rho']),cx(before['v']),ref.gate_matrix('X',1,True));check('Qubit 2 Ziel',near(cx(after['rho']),a))
 pg.locator('#CNOT').click();check('CNOT Schritt',st(pg)['steps'][-1]=='CNOT')
 pg.locator('#bell').click();check('Bell-Preset',near(probs(pg,'Z'),[.5,0,0,.5]) and near(probs(pg,'X'),[.5,0,0,.5]))
 pg.locator('#corr').click();check('Klassisch korreliertes Preset',near(probs(pg,'Z'),[.5,0,0,.5]) and near(probs(pg,'X'),[.25]*4))
 for i in range(8):
  pg.locator('#lesson').select_option(str(i));check('Lernbeispiel '+str(i),st(pg)['lesson']==i and len(pg.locator('#guide').inner_text())>40)
  if i==0:check('Superposition',near(probs(pg,'Z'),[.5,.5]) and near(probs(pg,'X'),[1,0]))
  if i==1:check('Gemisch vs Superposition',near(probs(pg,'X'),[.5,.5]))
  if i==2:
   check('Start Hadamard |0>',near(probs(pg,'Z'),[1,0]));pg.locator('#H').click();check('H einmal',near(probs(pg,'X'),[1,0]));pg.locator('#H').click();check('H zweimal',near(probs(pg,'Z'),[1,0]))
  if i==3:
   pg.locator('#Z').click();check('Z ändert relative Phase',near(probs(pg,'X'),[0,1]))
  if i==4:check('Bell X/Z',near(probs(pg,'X'),[.5,0,0,.5]))
  if i==5:check('Klassisch X/Z',near(probs(pg,'X'),[.25]*4))
  if i==6:check('Katze symbolische Basis',st(pg)['mode']=='cat' and pg.evaluate("labels('Z')")==['A','B'])
  shot(pg,f'QM18_HTML_Lernschritt{i+1}_1366x768.png')
 pg.locator('#reset').click();pg.locator('[name=basis][value=X]').check();pg.locator('#many').click();check('100 Messungen in sicherer Basis',st(pg)['counts']==[100,0]);pg.locator('#one').click();check('Eine Messung',st(pg)['counts']==[101,0]);pg.locator('#project').click();check('Kollaps und Zähler zurück',near(probs(pg,'X'),[1,0]) and st(pg)['counts']==[0,0] and st(pg)['steps'][-1]=='Proj. +')
 pg.locator('#play').click();pg.wait_for_timeout(450);pg.locator('#play').click();n=sum(st(pg)['counts']);check('Animation, Pause',n>0 and not st(pg)['running']);pg.wait_for_timeout(120);check('Pause hält Zähler',sum(st(pg)['counts'])==n)
 pg.locator('#clear').click();check('Zähler null',sum(st(pg)['counts'])==0);pg.locator('#reset').click();check('Kompletter Reset',st(pg)==default)
 rng=np.random.default_rng(20261225);cases=[]
 for _ in range(100):
  t,f,g=rng.uniform(0,[180,360,360])
  for mix,two in itertools.product([False,True],[False,True]):cases.append([float(t),float(f),float(g),mix,two])
 vals=pg.evaluate('cases=>cases.map(q=>{let s=prepare(...q);return {...s,z:probabilities(s.rho,"Z"),x:probabilities(s.rho,"X"),b:blochvec(s.rho),purity:trace(mm(s.rho,s.rho))[0]}})',cases)
 worst=0
 for q,a in zip(cases,vals):
  r,v=ref.prepare(*q);R=cx(a['rho']);V=cx(a['v']);worst=max(worst,float(np.max(abs(R-r))))
  check('Python-Parität Präparation & Messbasen',near(R,r) and (V is None if v is None else near(V,v)) and near(a['z'],ref.probabilities(r,'Z')) and near(a['x'],ref.probabilities(r,'X')) and near(a['b'],ref.bloch(r)))
  t,f,g,mi,tw=q;t,f,g=np.radians([t,f,g]);v0=np.array([np.cos(t/2),np.exp(1j*f)*np.sin(t/2)])*np.exp(1j*g);pr=np.array([np.cos(t/2)**2,np.sin(t/2)**2]);bx=np.array([np.sin(t)*np.cos(f),np.sin(t)*np.sin(f),np.cos(t)]) if not mi else np.array([0,0,np.cos(t)]);check('Analytisch normiert/Spur/Bloch/Born',abs(np.trace(R)-1)<1e-10 and near(a['b'],bx) and near(a['z'],[pr[0],0,pr[1],0] if tw else pr) and near(a['x'],[(1+bx[0])/4]*2+[(1-bx[0])/4]*2 if tw else [(1+bx[0])/2,(1-bx[0])/2]) and abs(a['purity']-(sum(pr**2) if mi else 1))<1e-10)
 gcases=[]
 for q in [q for i in range(0,len(cases),20) for q in cases[i:i+4]]:
  for k in ['X','Z','H','S']+(['CNOT'] if q[-1] else []):
   for j in range(2 if q[-1] and k!='CNOT' else 1):gcases.append([q,k,j])
 vals=pg.evaluate('cases=>cases.map(([q,k,j])=>{let s=prepare(...q),t=evolve(s.rho,s.v,gate(k,j,q[4]));return {...t,z:probabilities(t.rho,"Z"),x:probabilities(t.rho,"X")}})',gcases)
 for (q,k,j),a in zip(gcases,vals):
  r,v=ref.prepare(*q);U=ref.gate_matrix(k,j,q[-1]);r,v=ref.evolve(r,v,U);check('Gatter Python-Parität '+k,near(cx(a['rho']),r) and (a['v'] is None if v is None else near(cx(a['v']),v)) and near(a['z'],ref.probabilities(r,'Z')) and near(a['x'],ref.probabilities(r,'X')))
 for dim,basis in itertools.product([2,4],['X','Z']):
  for k in range(dim):
   probs_=pg.evaluate('([n,b,k])=>{let s=project(id(n),b,k);return probabilities(s.rho,b)}',[dim,basis,k]);check('Projektionsmessung deterministisch',near(probs_,np.eye(dim)[k]))
 check('Born-Stichprobe 60000 Ereignisse',pg.evaluate('()=>{let q=prepare(70,35,0,false,true),p=probabilities(q.rho,"X"),f=[0,0,0,0];for(let i=0;i<60000;i++)f[choose(p)]++;return f.every((v,i)=>Math.abs(v/60000-p[i])<.015)}'))
 print('max Dichteoperator-Abweichung',worst,flush=True)
 for w,h,dpr in [(1024,768,1),(1366,768,1.25),(1366,768,1.5),(1366,768,2),(1920,1080,1)]:
  cc,q=new(b,w,h,dpr);q.locator('#lesson').select_option('4');q.locator('#many').click();q.wait_for_timeout(100)
  dims=q.evaluate('()=>({sw:document.documentElement.scrollWidth,sh:document.documentElement.scrollHeight,cs:[...document.querySelectorAll("canvas")].map(x=>{let r=x.getBoundingClientRect();return [r.width,r.height,x.width,x.height]})})')
  check(f'Layout/DPR {w}x{h}/{dpr}',dims['sw']<=w+1 and dims['sh']<=h+1 and all(r[0]>100 and r[1]>80 and r[2]==round(r[0]*dpr) and r[3]==round(r[1]*dpr) for r in dims['cs']),dims)
  shot(q,f'QM18_HTML_{w}x{h}_DPR{str(dpr).replace(".","")}.png');cc.close()
 pg.set_viewport_size({'width':1024,'height':768});pg.wait_for_timeout(120);check('Resize ohne Zustandsverlust',st(pg)==default)
 check('Keine JS-Fehler',not errors,errors);check('Keine externen Ressourcen',all(x.startswith('file:') for x in requests),requests);c.close();b.close()
(base/'tests/results_HTML.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));print('FINAL',sum(r['passed'] for r in results),'/',len(results));sys.exit(0 if all(r['passed'] for r in results) else 1)
