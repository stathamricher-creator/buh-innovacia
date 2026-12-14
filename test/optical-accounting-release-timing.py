"""Targeted actual WebKit page test, packed video vs previously failing WebP route."""
import os,json,re,hashlib,base64,threading,statistics,math
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops,ImageStat
root=Path.cwd();out=Path(os.environ['OUT']);out.mkdir(exist_ok=True,parents=True)
pack=Path(os.environ['PACK_DIR']);t=os.environ['TARGET'];engine=os.environ['ENGINE']
report=json.loads((pack/'report.json').read_text());assert report['target']==t
pagefile={'accounting':'buhgalterskoe-obsluzhivanie.html','hr':'kadrovoe-obsluzhivanie.html','restore':'vosstanovlenie-ucheta.html','registration':'registraciya-ooo-ip.html'}[t]
assets=root/('.oi-packed-'+t);assets.mkdir(exist_ok=True)
urls={};posters={};chosen={}
def write(n,b):
 (assets/n).write_bytes(b);return './'+assets.name+'/'+n+'?v='+hashlib.sha256(b).hexdigest()[:12]
for w in (640,896):
 rows=[r for r in report['transport'] if r['width']==w and r['quality_gate']]
 if not rows:raise RuntimeError(f'No acceptable video quality at {w}; retain original WebP and investigate')
 r=min(rows,key=lambda a:a['bytes']);assert r['bytes']<=240000,(w,r['bytes']);b=(pack/r['file']).read_bytes();assert hashlib.sha256(b).hexdigest()==r['sha256'];urls[w]=write(r['file'],b);chosen[w]=r
 n=f'{t}-{w}-poster.webp';posters[w]=write(n,(pack/n).read_bytes())
n=f'{t}-384-poster.webp';posters[384]=write(n,(pack/n).read_bytes())
def include(n,b,kind):
 u=write(n,b);s='sha384-'+base64.b64encode(hashlib.sha384(b).digest()).decode()
 return f'<script src="{u}" defer integrity="{s}" crossorigin="anonymous"></script>' if kind=='js' else f'<link rel="stylesheet" href="{u}" integrity="{s}" crossorigin="anonymous">'
html=(root/pagefile).read_text()
# Allow only same-origin video; all other existing CSP remains byte-for-byte unchanged.
assert html.count("img-src 'self' data:;")==1
doc=html.replace("img-src 'self' data:;","img-src 'self' data:; media-src 'self';",1)
markup='<div class="oi-motion-wrap"><picture class="oi-native-art" '+ ' '.join(f'data-oi-video{w}="{u}"' for w,u in urls.items())+'>'
markup+=f'<source media="(max-width:480px) and (max-resolution:1.5dppx)" srcset="{posters[384]}"><img class="oi-motion-art" src="{posters[896]}" width="896" height="896" alt="" decoding="async" fetchpriority="high"></picture></div>'
doc,n=re.subn(r'<picture class="oi-native-art">.*?</picture>',lambda _:markup,doc);assert n==1
controller=include('packed.js',(root/'test/optical-accounting-release-timing.js').read_bytes(),'js')
css=include('packed.css',(root/'test/optical-packed-video-controller.css').read_bytes(),'css')
theme=(root/'theme.js').read_text();old='if(canAnimate() && document.startViewTransition){';assert theme.count(old)==1
# Separate scoped candidate: do not create full-page snapshots on service routes.
theme=theme.replace(old,"if(canAnimate() && document.startViewTransition && !document.body.classList.contains('service-page')){")
doc,n=re.subn(r'<script\b[^>]*src="\./theme\.js[^"]*"[^>]*></script>',lambda _:include('theme-local.js',theme.encode(),'js'),doc);assert n==1
doc=doc.replace('</head>',css+controller+'</head>',1)
# Remove only the per-frame compositor shadow in the diagnostic variant; static poster stays identical.
flat=doc.replace('</head>',include('flat-motion.css',b'.service-page .oi-motion-wrap>canvas.oi-motion-image{filter:none}', 'css')+'</head>',1)
static_local,n=re.subn(r'<script\b[^>]*src="\./theme\.js[^"]*"[^>]*></script>',lambda _:include('theme-local.js',theme.encode(),'js'),html);assert n==1
# HTTP Range support is required for Safari's media decoder.
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(root),**kw)
 def log_message(self,*a):pass
 def do_GET(self):
  if self.path.split('?')[0]=='/'+pagefile and (self.path.endswith('?packed=1') or self.path.endswith('?local=1') or self.path.endswith('?flat=1')):
   b=(doc if self.path.endswith('?packed=1') else flat if self.path.endswith('?flat=1') else static_local).encode();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b);return
  if self.path.split('?')[0].endswith('.mp4') and self.path.startswith('/'+assets.name+'/'):
   name=self.path.split('?')[0].rsplit('/',1)[1];b=(assets/name).read_bytes();total=len(b);a=0;z=total-1;rangeh=self.headers.get('Range')
   if rangeh:
    m=re.fullmatch(r'bytes=(\d+)-(\d*)',rangeh)
    if not m:self.send_error(416);return
    a=int(m[1]);z=min(z,int(m[2])) if m[2] else z
    if a>z:self.send_error(416);return
   self.send_response(206 if rangeh else 200);self.send_header('Content-Type','video/mp4');self.send_header('Accept-Ranges','bytes');self.send_header('Content-Length',str(z-a+1))
   if rangeh:self.send_header('Content-Range',f'bytes {a}-{z}/{total}')
   self.end_headers()
   try:self.wfile.write(b[a:z+1])
   except (BrokenPipeError,ConnectionResetError):pass
   return
  super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
probe="""()=>{window.__p={frames:[],clicks:[],done:false};let t0=performance.now(),last=null;function tick(t){if(last!==null)window.__p.frames.push(t-last);last=t;if(t-t0<5000)requestAnimationFrame(tick);else window.__p.done=true}requestAnimationFrame(tick);document.addEventListener('click',e=>{if(!e.target.closest('#theme'))return;let start=performance.now();requestAnimationFrame(()=>requestAnimationFrame(()=>window.__p.clicks.push(performance.now()-start)))},true)}"""
rows=[];fails=[]
def capture(page,stage,path,errors,diagnostics):
 assert not errors,errors
 page.screenshot(path=str(path),clip=stage.bounding_box())
 assert all('Refused to apply a stylesheet because its hash' in e and 'Content Security Policy' in e for e in errors),errors
 diagnostics.extend(errors);errors.clear()
def diff(a,b):
 with Image.open(a) as x,Image.open(b) as y:return sum(ImageStat.Stat(ImageChops.difference(x.convert('RGB'),y.convert('RGB'))).mean)/3
try:
 with sync_playwright() as pw:
  browser=getattr(pw,engine).launch()
  for w,h,dpr in ((390,844,3),(1440,900,2)):
   for theme in ('light','dark'):
    for variant,mode,js,repeat,visual in [('baseline','no-preference',True,r,False) for r in (1,2,3)]+[(v,'no-preference',True,r,False) for v in ('packed','flat','static-local-theme') for r in (1,2,3)]+[(v,'no-preference',True,4,True) for v in ('packed','flat')]+[('packed','reduce',True,1,False),('packed','reduce',False,1,False)]:
     key=f'{t}-{engine}-{w}-dpr{dpr}-{theme}-{variant}-{mode}-js{js}-r{repeat}'
     ctx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,color_scheme=theme,reduced_motion=mode,java_script_enabled=js,is_mobile=w<500,has_touch=w<500)
     page=ctx.new_page();page.bring_to_front();errors=[];diagnostics=[];requests=[]
     page.on('pageerror',lambda e:errors.append(str(e)))
     page.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('Content Security Policy' in m.text or 'integrity' in m.text.lower()) else None)
     page.on('request',lambda r:requests.append(r.url) if '.mp4?' in r.url else None)
     ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
     phase='load'
     try:
      page.goto(base+'/'+pagefile+('?packed=1' if variant=='packed' else '?flat=1' if variant=='flat' else '?local=1' if variant=='static-local-theme' else ''),wait_until='load')
      stage=page.locator('.object-stage');stage.scroll_into_view_if_needed();poster=stage.locator('picture img');poster.evaluate('e=>e.decode()')
      assert page.locator('.service-hero h1').is_visible() and page.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1')
      if mode=='reduce' or not js:
       page.wait_for_timeout(400);assert not requests and poster.is_visible()
       rows.append({'key':key,'mode':'poster','requests':requests});continue
      page.evaluate(probe)
      trace=[];delta=None
      if variant in ('packed','flat'):
       phase='video playback'
       state=stage.locator('picture');page.wait_for_function("()=>['playing','unavailable','complete'].includes(document.querySelector('picture[data-oi-video640]').dataset.motionState)",timeout=12000)
       assert state.get_attribute('data-motion-state')=='playing','packed video unavailable or missed playback'
       if visual:
        a=out/f'{key}-early.png';b=out/f'{key}-late.png';capture(page,stage,a,errors,diagnostics);page.wait_for_timeout(650);capture(page,stage,b,errors,diagnostics)
        delta=diff(a,b);assert delta>.04,{'pixel_delta':delta}
       phase='poster restore and resource release'
       page.wait_for_function("()=>document.querySelector('picture[data-oi-video640]').dataset.motionState==='complete'",timeout=7000)
       assert poster.is_visible() and stage.locator('video,canvas').count()==0,{'poster_visible':poster.is_visible(),'nodes':stage.locator('video,canvas').count(),'state':state.get_attribute('data-motion-state')}
       frames=int(state.get_attribute('data-frames'));trace=json.loads(state.get_attribute('data-motion-trace'));assert len(trace)==frames
       if visual:capture(page,stage,out/f'{key}-complete.png',errors,diagnostics)
       # Preserve the frame gate for every uninstrumented timing repeat. Visual captures are a separate measurement, not discarded.
       if not visual:assert frames>=18,{'frames':frames,'trace':trace}
      else:frames=None
      page.wait_for_function('()=>window.__p.done',timeout=16000)
      phase='theme click'
      prev=page.evaluate('()=>document.documentElement.dataset.theme');page.locator('#theme').click();page.wait_for_function('()=>window.__p.clicks.length===1')
      assert prev!=page.evaluate('()=>document.documentElement.dataset.theme')
      raw=page.evaluate('()=>window.__p');s=sorted(raw['frames']);assert len(s)>=10 and not errors
      rows.append({'key':key,'mode':variant,'frames_drawn':frames,'requests':requests,'p95_ms':s[math.ceil(.95*len(s))-1],'long_frame_ratio':sum(x>25 for x in s)/len(s),'interaction_ms':raw['clicks'][0],'raw':raw,'capture_diagnostics':diagnostics,'repeat':repeat,'visual_capture':visual,'frame_trace':trace,'pixel_delta':delta,'width':w,'theme':theme})
     except Exception as e:fails.append({'key':key,'phase':phase,'error':str(e),'repr':repr(e)})
     finally:ctx.close()
  browser.close()
finally:server.shutdown();server.server_close()
groups=[];violations=[]
for w in (390,1440):
 for theme in ('light','dark'):
  group={'width':w,'theme':theme,'metrics':{}}
  for variant in ('baseline','packed','flat','static-local-theme'):
   results=[r for r in rows if r.get('width')==w and r.get('theme')==theme and r['mode']==variant and not r['visual_capture']]
   if len(results)!=3:continue
   group['metrics'][variant]={metric:statistics.median(r[metric] for r in results) for metric in ('p95_ms','long_frame_ratio','interaction_ms')}
   if variant in ('packed','flat'):group['metrics'][variant]['min_frames']=min(r['frames_drawn'] for r in results)
  b=group['metrics'].get('baseline',{})
  for variant in ('packed','flat'):
   c=group['metrics'].get(variant,{})
   if not b or not c:continue
   for metric in ('p95_ms','long_frame_ratio','interaction_ms'):
    allowance=max(5,b[metric]*.15) if metric=='p95_ms' else .05 if metric=='long_frame_ratio' else max(50,b[metric]*.15)
    cap=200 if metric=='interaction_ms' else float('inf')
    if c[metric]>b[metric]+allowance or c[metric]>cap:violations.append({'width':w,'theme':theme,'variant':variant,'metric':metric,'baseline':b[metric],'candidate':c[metric]})
  groups.append(group)
(out/'report.json').write_text(json.dumps({'target':t,'engine':engine,'chosen':chosen,'results':rows,'failures':fails,'groups':groups,'violations':violations,'limits':['diagnostic repeated timing independent from screenshot capture; no gate waiver','visual capture counts retained separately; exact frame threshold >=18 for all timing repeats','video alpha is lossy; visual review required','no physical iPhone or production changes']},indent=2))
assert len(rows)==64 and not fails,fails
