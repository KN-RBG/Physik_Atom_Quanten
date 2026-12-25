import os,itertools,hashlib,importlib.util,pathlib,json,math
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).parent;html=here.parent/'simulation.html';src=here.parents[1]/'16/elektronenkonfiguration.py'
if not src.exists():src=here.parent/'elektronenkonfiguration.py'
assert hashlib.sha256(src.read_bytes()).hexdigest()=="f4228ab9cc1ae2efe8a0277ac01b34f3e6e0c90f56dce86f30a4460db868d0b1"
sp=importlib.util.spec_from_file_location('approved',src);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
checks=[];errors=[];external=[]
def check(name,ok):checks.append((name,bool(ok)));print('PASS' if ok else 'FAIL',name,flush=True)
def enter(p,k,v):a=p.locator('#'+k+'-field');a.fill(str(v));a.press('Enter');p.wait_for_timeout(40)
def get(p):return p.evaluate('QM16.readState()')
def shot(p,n):p.wait_for_timeout(100);p.screenshot(path=str(here/(n+'.png')))
def layout(p,tag):
 d=p.evaluate("""()=>({dims:[innerWidth,innerHeight,document.documentElement.scrollWidth,document.documentElement.scrollHeight],bad:[...document.querySelectorAll('input,button,select,.panel,h2,canvas')].filter(e=>e.getClientRects().length).filter(e=>{let b=e.getBoundingClientRect();return b.x< -1||b.right>innerWidth+1||b.bottom>innerHeight+1||b.y< -1}).map(e=>e.id||e.tagName),dpr:[...document.querySelectorAll('canvas')].filter(e=>e.getClientRects().length).every(e=>{let b=e.getBoundingClientRect();return e.width===Math.round(b.width*devicePixelRatio)&&e.height===Math.round(b.height*devicePixelRatio)&&e.getContext('2d').getTransform().a===devicePixelRatio})})""")
 check('layout '+tag,d['dims'][2]<=d['dims'][0]+1 and d['dims'][3]<=d['dims'][1]+1 and not d['bad']);check('DPR '+tag,d['dpr'])
def checkMode(p,mode):
 p.check('input[name=mode][value='+mode+']');p.wait_for_timeout(40);h=mode=='hydrogen'
 check('mode '+mode,get(p)['mode']==mode and p.locator('#Z-field').is_visible()!=h and p.locator('#ni-field').is_visible()==h and p.locator('#h-view').is_visible()==h and p.locator('#element-view').is_visible()!=h)
with sync_playwright() as pw:
 br=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
 for idx,(w,h,dpr) in enumerate([(1024,768,1),(1366,768,1),(1920,1080,1),(1366,768,2)]):
  ctx=br.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True);p=ctx.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None)
  p.goto(html.as_uri());p.wait_for_timeout(180);tag=f'{w}x{h}_DPR{dpr}';check('open '+tag,p.evaluate('typeof QM16')=='object')
  if idx==0:
   a=p.evaluate('()=>Array.from({length:36},(_,j)=>QM16.config(j+1))')
   check('36 Python configurations',a==[list(m.configuration(z).values()) for z in range(1,37)])
   for z,q in enumerate(a,1):
    target=[min(z,2),max(0,min(z-2,2)),max(0,min(z-4,6)),max(0,min(z-10,2)),max(0,min(z-12,6)),max(0,min(z-18,2)),max(0,min(z-20,10)),max(0,min(z-30,6))]
    if z in (24,29):target[5]=1;target[6]+=1
    assert target==q and sum(q)==z
   check('36 independent configurations',True)
   occ=[(l,k) for q in a for (_,l),k in zip(m.ORDER,q)]
   got=p.evaluate('rows=>rows.map(x=>QM16.occupancy(...x))',occ)
   check('288 Python occupancies',got==[[list(v) for v in m.orbital_occupancy(l,k)] for l,k in occ])
   check('288 independent Hund/Pauli',all(sum(u+v for u,v in q)==k and all(u>=v for u,v in q) and (not any(v for u,v in q) or all(u for u,v in q)) for (l,k),q in zip(occ,got)))
   states=[(n,l,j) for n in range(1,6) for l in range(n) for j in range(-l,l+1)];pairs=list(itertools.product(states,repeat=2));got=p.evaluate('rows=>rows.map(x=>QM16.transition(...x))',pairs)
   check('3025 Python E1 comparisons',all(math.isclose(q[0],m.transition(i,f)[0],abs_tol=1e-12) and q[1]==m.transition(i,f)[1] for (i,f),q in zip(pairs,got)))
   check('3025 independent E1 / energies',all(math.isclose(q[0],13.605693122994/i[0]**2-13.605693122994/f[0]**2,abs_tol=1e-12) and q[1]==(i[0]!=f[0] and abs(f[1]-i[1])==1 and abs(f[2]-i[2])<=1) for (i,f),q in zip(pairs,got)))
   check('invalid case',p.evaluate('QM16.transition([2,2,0],[1,0,0])[0]') is None)
  checkMode(p,'elements');layout(p,tag);shot(p,'QM16_HTML_Elemente_'+tag);enter(p,'Z','24');check('Chrom',get(p)['Z']==24 and 'Cr' in p.locator('#orbital-title').inner_text());enter(p,'Z','29');check('Kupfer',get(p)['Z']==29 and 'Cu' in p.locator('#orbital-title').inner_text());shot(p,'QM16_HTML_Kupfer_'+tag)
  enter(p,'Z','36,0');check('direct comma',get(p)['Z']==36 and p.locator('#Z-range').input_value()=='36');p.click('#begin');check('empty start',get(p)['progress']==0);p.click('#play');p.wait_for_timeout(250);check('animation progresses',0<get(p)['progress']<1);checkMode(p,'hydrogen');check('mode stops animation, separate Z',not get(p)['running'] and get(p)['progress']==1 and get(p)['Z']==36 and 'Z = 1' in p.locator('#h-view h2').inner_text());check('allowed emission','Emission:' in p.locator('#rule').inner_text());layout(p,tag+' H');shot(p,'QM16_HTML_Wasserstoff_'+tag)
  enter(p,'ni','1');check('dependent clamp',get(p)['li']==0 and get(p)['mi']==0);enter(p,'nf','5');enter(p,'lf','4');enter(p,'mf','-4');check('forbidden','nicht erfüllt' in p.locator('#rule').inner_text());shot(p,'QM16_HTML_Verboten_'+tag)
  enter(p,'mf','9');check('bounded m',get(p)['mf']==4 and p.locator('#mf-range').get_attribute('max')=='4');checkMode(p,'elements');check('element retained',get(p)['Z']==36);checkMode(p,'hydrogen');check('hydrogen retained',get(p)['ni']==1 and get(p)['nf']==5 and get(p)['mf']==4)
  p.click('#reset');check('reset not mode',get(p)['mode']=='hydrogen' and get(p)['Z']==6 and get(p)['ni']==3 and get(p)['nf']==2 and get(p)['progress']==1)
  p.click('#begin');p.click('#play');p.wait_for_timeout(300);p.click('#play');a=get(p)['progress'];p.wait_for_timeout(120);check('H animation pause',0<a<1 and get(p)['progress']==a and not get(p)['running']);enter(p,'ni','NaN');check('invalid rejected',get(p)['ni']==3)
  checkMode(p,'elements');p.locator('#Z-range').evaluate("(e)=>{e.value=12;e.dispatchEvent(new Event('input'))}");p.wait_for_timeout(50);check('slider Mg',get(p)['Z']==12 and 'Mg' in p.locator('#orbital-title').inner_text());ctx.close()
 br.close()
check('no JS errors',not errors);check('offline no network calls',not external)
(here/'QM16_HTML_checks.json').write_text(json.dumps({'checks':checks,'errors':errors,'external':external},indent=2))
print(f'{sum(v for k,v in checks)}/{len(checks)} PASS')
assert all(v for k,v in checks),[k for k,v in checks if not v]
