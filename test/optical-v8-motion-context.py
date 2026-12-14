"""Full native V8 against exact published Canvas; candidate only, no release modification."""
from pathlib import Path
import os,json,threading,io,zipfile,hashlib,base64,re
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops,ImageStat
root=Path.cwd();out=Path(os.environ['OUT']);out.mkdir(parents=True,exist_ok=True)
assets=root/'.oi-v8-motion-context';assets.mkdir(exist_ok=True)
base_root=Path(os.environ['BASELINE_ROOT']).resolve()
archive=Path(os.environ['V8_ARCHIVE']);assert hashlib.sha256(archive.read_bytes()).hexdigest()=='5b490fcb401aeac05d7d6b33243c70e4f0af45942a1daee36b3aa0258e54501e'
urls={};posters={};sizes={640:793590,896:1269438,1024:1379436}
with zipfile.ZipFile(archive) as z:
 v=json.loads(z.read('validation.json'));assert len(v['frames'])==48
 for w in sizes:
  for suffix in ('','-poster'):
   name=f'hero-v8-{w}{suffix}.webp';raw=z.read(name)
   with Image.open(io.BytesIO(raw)) as im:
    assert im.size==(w,w)
    if not suffix:
     assert len(raw)==sizes[w] and im.n_frames>=24 and im.info.get('loop')==1
     duration=0
     for i in range(im.n_frames):im.seek(i);im.load();duration+=im.info.get('duration',0)
     assert duration==2000
   (assets/name).write_bytes(raw)
   (posters if suffix else urls)[w]='./.oi-v8-motion-context/'+name+'?v='+hashlib.sha256(raw).hexdigest()[:12]
def asset(name):
 raw=(root/'test'/name).read_bytes();(assets/name).write_bytes(raw)
 return 'sha384-'+base64.b64encode(hashlib.sha384(raw).digest()).decode()
js_sri=asset('optical-v8-motion-controller.js');css_sri=asset('optical-v8-motion-controller.css')
html=(root/'index.html').read_text();assert html.count('<figure class="hero-scene"')==1
ring='<svg class="oi-aperture-ring" viewBox="0 0 840 720" aria-hidden="true" fill="none"><g transform="rotate(-24 420 360)"><ellipse cx="420" cy="360" rx="370" ry="226" stroke="currentColor" stroke-opacity=".28"/><path d="M50 360a370 226 0 0 1 270-217M790 360a370 226 0 0 1-270 217" stroke="currentColor" stroke-opacity=".78" stroke-width="1.8" stroke-linecap="round"/><circle cx="50" cy="360" r="5" fill="currentColor" stroke="white" stroke-width="2"/><circle cx="790" cy="360" r="5" fill="currentColor" stroke="white" stroke-width="2"/></g></svg>'
start=html.index('<figure class="hero-scene"');end=html.index('</figure>',start)+len('</figure>')
old=html[start:end];assert '<button type="button" id="replay"' in old
button=old[old.index('<button type="button" id="replay"'):old.index('</button>')+len('</button>')]
markup='<figure class="hero-scene interactive oi-v8-candidate" id="scene" data-oi-native-hero="true" aria-label="Документы объединяются в финансовый отчёт"><div class="oi-native-hero" aria-hidden="true" '+ ' '.join(f'data-motion{w}="{u}"' for w,u in urls.items())+'>'
markup+=ring+f'<img class="oi-hero-art oi-hero-poster" src="{posters[640]}" srcset="{posters[640]} 640w, {posters[896]} 896w, {posters[1024]} 1024w" sizes="(max-width:900px) 445px, 640px" width="640" height="640" alt="" fetchpriority="high"></div>'+button+'</figure>'
candidate=html[:start]+markup+html[end:]
# The original folio remains unmodified in the repository; exclude it only in this
# candidate so one owner runs. The exact published baseline still runs original folio.
candidate,n=re.subn(r'<script\b[^>]*src="\./folio\.js[^"]*"[^>]*></script>','',candidate);assert n==1
candidate=candidate.replace('</head>',f'<link rel="stylesheet" href="./.oi-v8-motion-context/optical-v8-motion-controller.css" crossorigin="anonymous" integrity="{css_sri}"><script src="./.oi-v8-motion-context/optical-v8-motion-controller.js" defer crossorigin="anonymous" integrity="{js_sri}"></script></head>',1)
def serve(path):
 class Handler(SimpleHTTPRequestHandler):
  def __init__(self,*a,**kw):super().__init__(*a,directory=str(path),**kw)
  def log_message(self,*a):pass
 server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
 threading.Thread(target=server.serve_forever,daemon=True).start()
 return server,f'http://127.0.0.1:{server.server_port}'
server,base=serve(root);oldserver,oldbase=serve(base_root)
rows=[];fails=[]
def capture(page,path,errors,diagnostics):
 assert not errors,errors
 page.screenshot(path=str(path))
 assert all('Refused to apply a stylesheet because its hash' in e and 'Content Security Policy' in e for e in errors),errors
 diagnostics.extend(errors);errors.clear()
def diff(a,b):
 with Image.open(a) as x,Image.open(b) as y:
  assert x.size==y.size
  return sum(ImageStat.Stat(ImageChops.difference(x.convert('RGB'),y.convert('RGB'))).mean)/3
try:
 with sync_playwright() as pw:
  engine=os.environ['ENGINE'];browser=getattr(pw,engine).launch()
  for w,h,dpr in ((390,844,3),(1280,800,1),(1440,900,2)):
   for theme in ('light','dark'):
    for variant,mode,js in [('baseline','no-preference',True),('candidate','no-preference',True),('candidate','reduce',True),('candidate','reduce',False),('failure','no-preference',True)]:
     key=f'{engine}-{w}-{theme}-{variant}-{mode}-js{js}'
     ctx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,color_scheme=theme,reduced_motion=mode,java_script_enabled=js,is_mobile=w<500,has_touch=w<500)
     dest=oldbase if variant=='baseline' else base;url=dest+'/index.html'
     requests=[];errors=[];diagnostics=[]
     def route(r):
      if variant!='baseline' and r.request.url==url:return r.fulfill(status=200,content_type='text/html; charset=utf-8',body=candidate.replace('data-theme="light"',f'data-theme="{theme}"',1))
      if variant=='failure' and re.search(r'hero-v8-\d+\.webp',r.request.url):return r.abort()
      return r.continue_() if r.request.url.startswith(dest+'/') else r.abort()
     ctx.route('**/*',route);page=ctx.new_page()
     page.on('pageerror',lambda e:errors.append(str(e)))
     page.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('Content Security Policy' in m.text or 'integrity' in m.text.lower()) else None)
     page.on('request',lambda r:requests.append(r.url) if re.search(r'hero-v8-\d+\.webp',r.url) else None)
     phase='load'
     try:
      page.goto(url,wait_until='load');page.evaluate('()=>document.fonts.ready')
      d=page.evaluate("""()=>{const r=e=>{let b=e.getBoundingClientRect();return {x:b.x,y:b.y,w:b.width,h:b.height,right:b.right,bottom:b.bottom}};return {heading:document.querySelector('h1').textContent,overflow:document.documentElement.scrollWidth-innerWidth,actions:[...document.querySelectorAll('.hero .actions a')].map(r),scene:r(document.querySelector('#scene'))}}""")
      assert d['overflow']<=1 and all(a['h']>=44 and a['x']>=-1 and a['right']<=w+1 for a in d['actions']),d
      if w>=1280:assert all(a['bottom']<=h for a in d['actions']),d
      if variant=='baseline':
       page.wait_for_function("()=>document.querySelector('#scene canvas.folio')!==null",timeout=10000)
       a=out/f'{key}-early.png';b=out/f'{key}-late.png';capture(page,a,errors,diagnostics);page.wait_for_timeout(900);capture(page,b,errors,diagnostics)
       rows.append({'key':key,'variant':variant,'geometry':d,'pixel_delta':diff(a,b),'capture_diagnostics':diagnostics})
      elif mode=='reduce' or not js:
       page.wait_for_timeout(250);assert not requests and page.locator('.oi-hero-poster').is_visible()
       assert not page.locator('#replay').is_visible()
       capture(page,out/f'{key}-poster.png',errors,diagnostics)
       rows.append({'key':key,'variant':variant,'geometry':d,'requests':requests,'capture_diagnostics':diagnostics})
      elif variant=='failure':
       page.locator('#scene').scroll_into_view_if_needed()
       page.wait_for_function("()=>document.querySelector('.oi-native-hero').dataset.motionState==='fallback'",timeout=8000)
       assert len(requests)==1 and page.locator('.oi-hero-poster').is_visible()
       capture(page,out/f'{key}-fallback.png',errors,diagnostics)
       rows.append({'key':key,'variant':variant,'geometry':d,'requests':requests,'capture_diagnostics':diagnostics})
      else:
       phase='playback'
       page.locator('#scene').scroll_into_view_if_needed()
       page.wait_for_function("()=>['playing','settled'].includes(document.querySelector('.oi-native-hero').dataset.motionState)",timeout=8000)
       assert len(requests)==1,requests
       stage=page.locator('.oi-native-hero');tier=int(stage.get_attribute('data-motion-tier'))
       assert f'hero-v8-{tier}.webp' in requests[0]
       a=out/f'{key}-early.png';b=out/f'{key}-late.png'
       capture(page,a,errors,diagnostics);page.wait_for_timeout(850);capture(page,b,errors,diagnostics)
       delta=diff(a,b);assert delta>.04,delta
       page.wait_for_function("()=>document.querySelector('.oi-native-hero').dataset.motionState==='settled'",timeout=6000)
       capture(page,out/f'{key}-settled.png',errors,diagnostics)
       page.emulate_media(reduced_motion='reduce')
       page.wait_for_function("()=>document.querySelector('.oi-native-hero').dataset.motionState==='poster'",timeout=5000)
       assert page.locator('.oi-hero-poster').is_visible() and page.locator('.oi-hero-moving').count()==0 and len(requests)==1
       phase='functional'
       button=page.locator('[data-clarity-pick="early"]');button.click()
       assert button.get_attribute('aria-pressed')=='true'
       rows.append({'key':key,'variant':variant,'geometry':d,'pixel_delta':delta,'tier':tier,'bytes':sizes[tier],'requests':requests,'capture_diagnostics':diagnostics})
      assert not errors,errors
     except Exception as e:fails.append({'key':key,'phase':phase,'error':str(e)})
     finally:ctx.close()
  browser.close()
finally:
 server.shutdown();server.server_close();oldserver.shutdown();oldserver.server_close()
(out/'report.json').write_text(json.dumps({'engine':os.environ['ENGINE'],'results':rows,'failures':fails,'limits':['actual V8 motion candidate, not integrated','error fallback is native static poster; old Canvas remains on published baseline and in repository','no physical iPhone or final resource budget approval']},indent=2))
assert len(rows)==30 and not fails,fails
