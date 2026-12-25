import sys,os,math,itertools,importlib.util,pathlib
from decimal import Decimal as D, localcontext
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).resolve().parent
PYFILE=here.parents[1]/'05/elektronenbeugung.py'
spec=importlib.util.spec_from_file_location('qm05p',PYFILE);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
EXE=os.getenv('CHROMIUM_EXECUTABLE') or str(here.parents[2]/'release-tools/chromium');HTML=(here.parent/'simulation.html').as_uri()
checks=[]; errors=[]; rem=[]
def check(n,x):checks.append(bool(x));print('PASS' if x else 'FAIL',n,flush=True)
def eq(a,b,t=1e-10):return abs(a-b)<t
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=EXE,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-proxy-server'])
 print('Chromium',browser.version,flush=True)
 def page(w=1366,h=768,d=1):
  cx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=d,offline=True);pg=cx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('request',lambda r:rem.append(r.url) if r.url.startswith(('http:','https:')) else None);pg.goto(HTML);pg.wait_for_function('window.qm05!==undefined');pg.wait_for_timeout(120);return cx,pg
 cx,p=page();s=lambda:p.evaluate('qm05.snapshot()')
 def entry(k,v):
  t=p.locator('#'+k+'-field');t.fill(str(v));t.press('Enter');p.wait_for_timeout(60)
 check('offline',p.evaluate('navigator.onLine') is False)
 rows=list(itertools.product([1,1.3,4,6.7,10],[8,13.5,20],[True,False],[True,False]));out=p.evaluate('(r)=>r.map(([U,L,rel,plane])=>{let p={U,L,rel,plane};let rr=qm05.radii(p);return [qm05.wavelength(U,rel),rr,rr.map((r,k)=>qm05.inverse(p,r,k)),rr.map((r,k)=>qm05.approx(p,r,k))]})',rows)
 for (U,L,rel,plane),(lam,rs,inv,app) in zip(rows,out):
  p0=m.Params(U=U,L=L,rel=rel,plane=plane)
  with localcontext() as ctx:
   ctx.prec=50;K=D(str(U))*D('1.602176634e-16');M=D('9.1093837139e-31');C=D('299792458');ref=D('6.62607015e-34')/(2*M*K*(1+K/(2*M*C*C) if rel else 1)).sqrt()
  independent=[L*10*(math.tan(2*math.asin(float(ref)/(2*d))) if plane else math.sin(2*math.asin(float(ref)/(2*d)))) for d in [213e-12,123e-12]]
  check(f'{U}/{L}/{rel}/{plane} λ, r, inverse, small angle',abs(lam-float(ref))<1e-25 and abs(lam-float(m.wavelength(U,rel)))<1e-25 and all(abs(x-y)<1e-10 and abs(x-z)<1e-10 and abs(i-lam)<1e-25 and abs(a-float(m.small_angle(p0,x,k)))<1e-25 for k,(x,y,z,i,a) in enumerate(zip(rs,m.radii(p0),independent,inv,app))))
 check('defaults',eq(s()['U'],4) and eq(s()['L'],13.5) and eq(s()['meas'],float(m.radii(m.Params())[0])))
 entry('U','5,5');entry('L','8,4');check('numbers comma',s()['U']==5.5 and s()['L']==8.4)
 p.locator('#U-range').focus();p.keyboard.press('End');check('range keyboard',s()['U']==10 and p.locator('#U-field').input_value()=='10')
 entry('U','999');check('invalid rejected',s()['U']==10 and 'Ungültige' in p.locator('#msg').inner_text())
 p.locator('#rel').uncheck();p.locator('#plane').select_option('1');p.locator('#ringSel').select_option('1');p.locator('#take').click();check('plane ring take',s()['plane'] and s()['ring']==1 and not s()['rel'] and eq(s()['meas'],float(m.radii(m.Params(U=10,L=8.4,plane=True,rel=False))[1])))
 r=s()['meas'];p.locator('#diameter').check();check('radius to diameter',eq(s()['meas'],2*r) and 'D' in p.locator('#measLabel').inner_text())
 p.locator('#diameter').uncheck();check('diameter to radius',eq(s()['meas'],r))
 p.locator('#plane').select_option('0');entry('meas','100');check('invalid inverse outside sphere', 'außerhalb' in p.locator('#status').inner_text())
 p.locator('#reset').click();p.wait_for_timeout(60);check('complete reset',eq(s()['meas'],float(m.radii(m.Params())[0])) and s()['rel'] and not s()['plane'] and s()['ring']==0 and not s()['diameter'])
 b=p.evaluate('qm05.boxes().screen');r=p.locator('#screen').bounding_box();p.mouse.click(r['x']+b['L']+b['W']*.75,r['y']+b['T']+b['H']/2);p.wait_for_timeout(60);check('screen pointer',abs(s()['meas']-b['xmax']/2)<.3)
 for id in ('rchart','wchart'):
  b=p.evaluate('qm05.boxes().'+id);r=p.locator('#'+id).bounding_box();p.mouse.click(r['x']+b['L']+b['W']*.4,r['y']+b['T']+b['H']/2);p.wait_for_timeout(60);check('curve pointer '+id,abs(s()['U']-4.6)<.08)
 cx.close()
 for w,h,dpr in ((1024,768,1),(1366,768,1.25),(1920,1080,1.5),(1024,768,2)):
  cx,p=page(w,h,dpr);p.screenshot(path=str(here/f'QM05_HTML_{w}x{h}_DPR{dpr}.png'),full_page=True);r=p.evaluate('''()=>({w:document.documentElement.scrollWidth,h:document.documentElement.scrollHeight,can:[...document.querySelectorAll('canvas')].every(c=>{let b=c.getBoundingClientRect();return b.width>100&&b.height>100&&Math.abs(c.width-Math.round(b.width*devicePixelRatio))<=1&&Math.abs(c.height-Math.round(b.height*devicePixelRatio))<=1}),controls:[...document.querySelectorAll('button, input, select')].every(e=>{let b=e.getBoundingClientRect();return b.x>=0&&b.right<=innerWidth+1&&b.width>0&&b.height>0})})''');check(f'layout {w} {h} DPR {dpr}: {r}',r['w']<=w+1 and r['h']<=h+1 and r['can'] and r['controls']);cx.close()
 check('no JS exceptions / remote requests',not errors and not rem);browser.close()
print(f'RESULT {sum(checks)}/{len(checks)}',flush=True);assert all(checks)
