"""Actual authored management service page: native one-shot motion pilot.
Candidate only: no production changes and no automatic quality approval.
"""
import json,os,threading,hashlib,zipfile,io,time,re,base64
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops,ImageStat
root=Path.cwd();out=Path(os.environ['OUT']);out.mkdir(parents=True,exist_ok=True)
integrated=os.environ.get('INTEGRATED')=='1'
engine=os.environ['ENGINE'];archive=Path(os.environ['MOTION_ARCHIVE'])
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='7fecfa5c917695f285ed07169167e87df9ce2e8a90bb91f793dfac03e87d311d'
assets=root/'.oi-management-motion';assets.mkdir(exist_ok=True)
tiers={384:92,640:92,896:86};sizes={384:115944,640:223264,896:224998};urls={};posters={}
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 v=json.loads(z.read('validation.json'));assert v['target']=='management' and len(v['frames'])==36
 for width,q in tiers.items():
  name=f'management-{width}-q{q}.webp';raw=z.read(name)
  assert len(raw)==sizes[width]<=240000
  with Image.open(io.BytesIO(raw)) as im:
   assert im.size==(width,width) and im.n_frames>=18 and im.info.get('loop')==1
   total=0
   for i in range(im.n_frames):im.seek(i);im.load();total+=im.info.get('duration',0)
   assert total==1500
  path=assets/name;path.write_bytes(raw);urls[width]='./.oi-management-motion/'+name+'?v='+hashlib.sha256(raw).hexdigest()[:12]
  name=f'management-{width}-poster.webp';raw=z.read(name)
  path=assets/name;path.write_bytes(raw);posters[width]='./.oi-management-motion/'+name+'?v='+hashlib.sha256(raw).hexdigest()[:12]
 # Keep high-quality reference for a real contextual comparison, never select it as production candidate.
 name='management-896-q92.webp';raw=z.read(name);assert len(raw)==318206
 (assets/name).write_bytes(raw)
 ref='./.oi-management-motion/'+name+'?v='+hashlib.sha256(raw).hexdigest()[:12]
script=(root/'test/optical-service-motion-controller.js').read_bytes()
(assets/'controller.js').write_bytes(script)
sri='sha384-'+base64.b64encode(hashlib.sha384(script).digest()).decode()
css=(root/'test/optical-service-motion-controller.css').read_bytes()
(assets/'controller.css').write_bytes(css)
css_sri='sha384-'+base64.b64encode(hashlib.sha384(css).digest()).decode()
html=(root/'upravlencheskiy-uchet.html').read_text()
pattern=r'<picture class="oi-native-art">.*?</picture>'
if not integrated:assert len(re.findall(pattern,html))==1
def document(reference=False):
 if integrated:return html
 motion=dict(urls)
 if reference:motion[896]=ref
 markup='<div class="oi-motion-wrap"><picture class="oi-native-art" '+ ' '.join(f'data-motion{w}="{u}"' for w,u in motion.items()) + '>'
 markup+=f'<source media="(max-width:480px) and (max-resolution:1.5dppx)" srcset="{posters[384]}"><img class="oi-motion-art" src="{posters[896]}" width="896" height="896" alt="" decoding="async" fetchpriority="high"></picture></div>'
 doc=re.sub(pattern,lambda _:markup,html)
 return doc.replace('</head>',f'<link rel="stylesheet" href="./.oi-management-motion/controller.css" crossorigin="anonymous" integrity="{css_sri}"><script src="./.oi-management-motion/controller.js" defer crossorigin="anonymous" integrity="{sri}"></script></head>',1)
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
url=base+'/upravlencheskiy-uchet.html'
rows=[];fails=[]
def capture(page,stage,path,errors,diagnostics):
 # WebKit's screenshot implementation may attempt an inline stylesheet.
 # Separate known capture-only messages; never suppress live runtime errors.
 assert not errors,errors
 b=stage.bounding_box();assert b and b['width']>0 and b['height']>0
 page.screenshot(path=str(path),clip=b)
 assert all("Refused to apply a stylesheet because its hash" in e and "Content Security Policy" in e for e in errors),errors
 diagnostics.extend(errors);errors.clear()
def diff(a,b):
 with Image.open(a) as x,Image.open(b) as y:
  assert x.size==y.size,(x.size,y.size)
  return sum(ImageStat.Stat(ImageChops.difference(x.convert('RGB'),y.convert('RGB'))).mean)/3
try:
 with sync_playwright() as pw:
  browser=getattr(pw,engine).launch()
  for w,h,dpr in ((390,844,1),(390,844,3),(1440,900,1),(1440,900,2)):
   for theme in ('light','dark'):
    for motion,js,reference in (('reduce',True,False),('reduce',False,False),('no-preference',True,False),('no-preference',True,True)):
     if reference and (integrated or dpr==1):continue
     key=f'{engine}-{w}-dpr{dpr}-{theme}-{motion}-js{js}-ref{reference}'
     ctx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,color_scheme=theme,reduced_motion=motion,java_script_enabled=js,is_mobile=w<500,has_touch=w<500)
     doc=document(reference);requests=[];errors=[];diagnostics=[]
     ctx.route('**/*',lambda r:r.fulfill(status=200,content_type='text/html; charset=utf-8',body=doc) if r.request.url==url else (r.continue_() if r.request.url.startswith(base+'/') else r.abort()))
     page=ctx.new_page();page.bring_to_front();page.on('pageerror',lambda e:errors.append(str(e)))
     page.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('Content Security Policy' in m.text or 'integrity' in m.text.lower()) else None)
     page.on('request',lambda r:requests.append(r.url) if re.search(r'management-\d+-q\d+\.webp',r.url) else None)
     phase='load'
     try:
      page.goto(url,wait_until='load');page.evaluate('()=>document.fonts.ready')
      stage=page.locator('.object-stage');picture=stage.locator('picture');im=picture.locator('img')
      stage.scroll_into_view_if_needed()
      assert page.locator('.service-hero h1').inner_text()=='Управленческий учёт' and page.locator('.service-hero a[data-source-link]').count()==1
      assert page.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1')
      if motion=='reduce' or not js:
       page.wait_for_timeout(300)
       assert not requests,requests
       assert 'poster.webp' in im.evaluate('e=>e.currentSrc')
       if js:assert picture.get_attribute('data-motion-state')=='idle'
       capture(page,stage,out/f'{key}-poster.png',errors,diagnostics)
       rows.append({'key':key,'requests':requests,'mode':'poster','errors':errors.copy(),'capture_diagnostics':diagnostics})
      else:
       phase='native playback'
       page.wait_for_function("()=>['playing','settled'].includes(document.querySelector('.oi-native-art').dataset.motionState)",timeout=8000)
       tier=int(picture.get_attribute('data-motion-tier'))
       assert len(requests)==1 and f'management-{tier}-q' in requests[0],requests
       moving=stage.locator('img.oi-motion-image');assert moving.count()==1 and moving.is_visible()
       assert not im.is_visible() and im.count()==1
       actual=moving.evaluate("""e=>({src:e.currentSrc,w:e.getBoundingClientRect().width,dpr:devicePixelRatio,natural:e.naturalWidth})""")
       assert actual['natural']==tier and tier>=min(actual['w']*dpr,896)-2,actual
       original=im.bounding_box();animated=moving.bounding_box()
       assert original and animated and all(abs(original[k]-animated[k])<=2 for k in ('x','y','width','height')),(original,animated)
       # Actual painted frames, not a mock state counter. Compare early/late stage pixels.
       a=out/f'{key}-early.png';b=out/f'{key}-late.png'
       capture(page,stage,a,errors,diagnostics);page.wait_for_timeout(850);capture(page,stage,b,errors,diagnostics)
       delta=diff(a,b);assert delta>.04,{'pixel_mean_difference':delta,'tier':tier}
       page.wait_for_function("()=>document.querySelector('.oi-native-art').dataset.motionState==='settled'",timeout=5000)
       capture(page,stage,out/f'{key}-settled.png',errors,diagnostics)
       phase='reduced motion switch'
       page.emulate_media(reduced_motion='reduce')
       page.wait_for_function("()=>document.querySelector('.oi-native-art').dataset.motionState==='poster'",timeout=5000)
       assert 'poster.webp' in picture.locator('img').evaluate('e=>e.currentSrc') and im.is_visible()
       assert stage.locator('.oi-motion-image').count()==0
       assert len(requests)==1,requests
       rows.append({'key':key,'requests':requests,'mode':'one-shot','tier':tier,'bytes':318206 if reference and tier==896 else sizes[tier],'pixel_mean_difference':delta,'actual':actual,'errors':errors.copy(),'capture_diagnostics':diagnostics})
      assert not errors,errors
     except Exception as e:fails.append({'key':key,'phase':phase,'error':str(e)})
     finally:ctx.close()
  browser.close()
finally:server.shutdown();server.server_close()
(out/'report.json').write_text(json.dumps({'engine':engine,'results':rows,'failures':fails,'limits':['actual service page candidate, not integrated','q86 Retina quality comparison required','one-shot visual and reduced-motion check, not physical-device/hidden-tab acceptance']},indent=2))
assert len(rows)==(24 if integrated else 28) and not fails,fails
