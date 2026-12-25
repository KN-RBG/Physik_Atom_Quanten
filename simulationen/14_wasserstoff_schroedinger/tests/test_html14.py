import sys,os,math,itertools,importlib.util,pathlib
import numpy as np
from scipy.linalg import eigh_tridiagonal
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).resolve().parent
PYFILE=here.parents[1]/'14/wasserstoff_schroedinger.py';spec=importlib.util.spec_from_file_location('qm14p',PYFILE);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
EXE=os.getenv('CHROMIUM_EXECUTABLE') or str(here.parents[2]/'release-tools/chromium');HTML=(here.parent/'simulation.html').as_uri()
checks=[]; errors=[]; rem=[]
def check(n,x):checks.append(bool(x));print('PASS' if x else 'FAIL',n,flush=True)
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=EXE,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-proxy-server']);print('Chromium',browser.version,flush=True)
 def page(w=1366,h=768,d=1):
  cx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=d,offline=True);pg=cx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('request',lambda r:rem.append(r.url) if r.url.startswith(('http:','https:')) else None);pg.goto(HTML);pg.wait_for_function('window.qm14!==undefined&&qm14.result()!==null');pg.wait_for_timeout(120);return cx,pg
 cx,p=page();s=lambda:p.evaluate('qm14.snapshot()');res=lambda:p.evaluate('qm14.result()')
 def entry(k,v,pg=p):
  t=pg.locator('#'+k+'-field');t.fill(str(v));t.press('Enter');pg.wait_for_timeout(70)
 check('offline',p.evaluate('navigator.onLine') is False)
 for l in range(4):
  h=m.HSTEP;r,V,d=m.grid(l);w,v=eigh_tridiagonal(d,np.full(len(d)-1,-1/h**2),select='i',select_range=(0,4-l),tol=1e-12)
  for j,n in enumerate(range(l+1,6)):
   js=p.evaluate('''([l,n])=>{let e=qm14.eigenvalue(l,n),q=qm14.solve({ell:l,n,Z:1,coarse:e*qm14.RY,fine:0,view:30,raw:false});return {e,q:{u:Array.from(q.u),r:Array.from(q.r),nodes:q.nodes,near:q.near,residual:q.residual,norm:qm14.integral(q.density,q.r)}}}''',[l,n]);e=js['e'];q=js['q'];ref=np.r_[0,v[:,j],0];ref/=math.sqrt(m.integral(ref*ref,r));u=np.array(q['u']);shape=min(np.max(abs(u-ref)),np.max(abs(u+ref)));qp=m.state(m.Params(ell=l,n=n,coarse=e*m.RY));pyshape=min(np.max(abs(u-qp['u'])),np.max(abs(u+qp['u'])));
   check(f'FD eigenlevel {l}/{n} independent tridiag energy={abs(w[j]-e):.4g}, shape={shape:.4g}, Python shape={pyshape:.4g}',abs(w[j]-e)<1e-10 and abs(e-m.eigenvalue(l,n))<1e-11 and shape<2e-6 and pyshape<2e-6 and q['near'] and q['nodes']==n-l-1 and abs(q['residual'])<1e-7 and abs(q['norm']-1)<1e-11 and abs(e+1/n**2)<.0002)
   if (l,n) in ((0,1),(0,2),(1,2)):
    exact=2*r*np.exp(-r) if n==1 else (r*(2-r)*np.exp(-r/2)/(2*np.sqrt(2)) if l==0 else r*r*np.exp(-r/2)/(2*np.sqrt(6)))
    check(f'analytic shape {l}/{n}',min(np.max(abs(u-exact)),np.max(abs(u+exact)))<.0015)
   for Z in [2,3]:
    o=p.evaluate('([l,n,Z])=>{let e=qm14.eigenvalue(l,n),q=qm14.solve({ell:l,n,Z,coarse:e*qm14.RY*Z*Z,fine:0,view:30,raw:false});return [q.near,q.matched_n,q.nodes,q.numeric, qm14.integral(q.density,q.r)]}',[l,n,Z]);check(f'Z² scaling {l}/{n}/{Z}',o[0] and o[1]==n and o[2]==n-l-1 and abs(o[3]-e)<1e-12 and abs(o[4]-1)<1e-11)
 conv=p.evaluate('()=>Math.abs(qm14.eigenvalue(0,1,.05,120)+1)/Math.abs(qm14.eigenvalue(0,1,.025,120)+1)');check('2nd order convergence '+str(conv),conv>3.9)
 for l,e in itertools.product(range(4),(-1.02,-.6,-.15,-.04,-.026)):
  q=p.evaluate('([l,e])=>{let q=qm14.matching(l,e);return [q.i,q.residual,[...q.trial].every(Number.isFinite),[...q.rawlog].every(Number.isFinite),Array.from(q.trial.slice(0,100))]}',[l,e]);py=m.matching(l,e);check(f'finite non eigenvalue {l}/{e}',q[2] and q[3] and abs(q[1]-py['residual'])<1e-10 and q[0]==py['i'] and np.max(np.abs(np.array(q[4])-py['trial'][:100]))<1e-9)
 check('trial not normalized',not res()['near'] and res()['norm'] is None and 'keine normierbare' in p.locator('#radNote').inner_text())
 p.locator('#eigen').click();p.wait_for_timeout(100);check('adopt eigen 1s',res()['near'] and res()['nodes']==0 and abs(res()['norm']-1)<1e-10);p.locator('#bohr').click();p.wait_for_timeout(100);check('Bohr approximate not falsely normalized',not res()['near'] and res()['norm'] is None)
 entry('Z','3');check('Z scaling',s()['Z']==3 and abs(s()['coarse']+9*m.RY)<1e-9);entry('ell','3');check('l-dependent n minimum',s()['n']==4 and p.locator('#n-range').get_attribute('min')=='4');entry('n','5');p.locator('#eigen').click();p.wait_for_timeout(120);check('5f eigenfunction',res()['near'] and res()['nodes']==1 and res()['matched_n']==5)
 p.locator('#raw').check();p.wait_for_timeout(70);check('raw toggle', 'Auswärtsintegration' in p.locator('#densityTitle').inner_text());entry('fine','0,0009');check('fine decimal',abs(s()['fine']-.0009)<1e-12 and not res()['near']);entry('fine','99');check('invalid rejected',s()['fine']==.0009 and 'Ungültig' in p.locator('#msg').inner_text());entry('view','85');check('view changed',s()['view']==85)
 p.locator('#reset').click();p.wait_for_timeout(100);check('reset all',s()=={'Z':1,'ell':0,'n':1,'coarse':-13.6,'fine':0,'view':30,'raw':False} and not res()['near']);cx.close()
 for w,h,dpr in ((1024,768,1),(1366,768,1.25),(1920,1080,1.5),(1024,768,2)):
  cx,p=page(w,h,dpr)
  for mode in ('Trial','Eigen','Roh'):
   if mode=='Eigen':entry('ell','1',p);p.locator('#eigen').click();p.wait_for_timeout(100)
   if mode=='Roh':p.locator('#raw').check();p.wait_for_timeout(70)
   p.screenshot(path=str(here/f'QM14_HTML_{mode}_{w}x{h}_DPR{dpr}.png'),full_page=True);r=p.evaluate('''()=>({w:document.documentElement.scrollWidth,h:document.documentElement.scrollHeight,can:[...document.querySelectorAll('canvas')].every(c=>{let b=c.getBoundingClientRect();return b.width>100&&b.height>100&&Math.abs(c.width-Math.round(b.width*devicePixelRatio))<=1&&Math.abs(c.height-Math.round(b.height*devicePixelRatio))<=1}),controls:[...document.querySelectorAll('button, input, select')].every(e=>{let b=e.getBoundingClientRect();return b.x>=0&&b.right<=innerWidth+1&&b.width>0&&b.height>0})})''');check(f'layout {mode} {w} {h} DPR {dpr}: {r}',r['w']<=w+1 and r['h']<=h+1 and r['can'] and r['controls'])
  cx.close()
 check('no JS exceptions / remote requests',not errors and not rem);print('ERRORS',errors,'REMOTE',rem);browser.close()
print(f'RESULT {sum(checks)}/{len(checks)}',flush=True);assert all(checks)
