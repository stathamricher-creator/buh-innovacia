"""Actual canonical service scene playback, replay, cleanup and reduced/no-JS.
This gate deliberately separates playback from previous page-wide theme latency.
"""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops,ImageStat
import threading,os,json,re,math
from urllib.parse import urlsplit
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  path=urlsplit(self.path).path
  if path.startswith('/media/') and path.endswith('.mp4'):
   b=Path(path[1:]).read_bytes();total=len(b);a=0;z=total-1;h=self.headers.get('Range')
   if h:
    m=re.fullmatch(r'bytes=(\d+)-(\d*)',h)
    if not m:self.send_error(416);return
    a=int(m[1]);z=min(z,int(m[2])) if m[2] else z
    if a>z:self.send_error(416);return
   self.send_response(206 if h else 200);self.send_header('Content-Type','video/mp4');self.send_header('Accept-Ranges','bytes');self.send_header('Content-Length',str(z-a+1))
   if h:self.send_header('Content-Range',f'bytes {a}-{z}/{total}')
   self.end_headers()
   try:self.wfile.write(b[a:z+1])
   except (BrokenPipeError,ConnectionResetError):pass
   return
  super().do_GET()
s=ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=s.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{s.server_port}'
out=Path('service31-review');out.mkdir(exist_ok=True)
target=os.environ['TARGET'];engine=os.environ['ENGINE'];file={'acc':'buhgalterskoe-obsluzhivanie.html','hr':'kadrovoe-obsluzhivanie.html','management':'upravlencheskiy-uchet.html','restore':'vosstanovlenie-ucheta.html','reg':'registraciya-ooo-ip.html'}[target]
rows=[];fails=[]
def capture(page,stage,path,errors,diagnostics):
 before=len(errors);stage.screenshot(path=str(path))
 new=errors[before:]
 # Playwright's screenshot stylesheet is injected by the test driver, not the application.
 if new and all('Refused to apply a stylesheet because its hash' in e and 'Content Security Policy' in e for e in new):
  diagnostics.extend(new);del errors[before:]
try:
 with sync_playwright() as pw:
  b=getattr(pw,engine).launch()
  cases=[(w,h,dpr,t,'normal') for w,h,dpr in ((390,844,3),(820,1180,2),(1440,900,2)) for t in ('light','dark')]
  cases += [(w,h,dpr,t,mode) for w,h,dpr in ((390,844,3),(1440,900,2)) for t in ('light','dark') for mode in ('reduce','nojs')]
  cases += [(390,844,3,'light','failure')]
  for w,h,dpr,theme,mode in cases:
   key=f'{engine}-{target}-{w}-{theme}-{mode}';c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,color_scheme=theme,reduced_motion='reduce' if mode=='reduce' else 'no-preference',java_script_enabled=mode!='nojs',is_mobile=w<500,has_touch=w<500)
   p=c.new_page();errors=[];diagnostics=[];requests=[];phase='load'
   def motion(url):return '/media/oi31-' in url and '.mp4?' in url or '/media/oi3-management-' in url and '-q' in url
   def route(r):
    if not r.request.url.startswith(base+'/') or mode=='failure' and motion(r.request.url):r.abort()
    else:r.continue_()
   c.route('**/*',route);p.on('request',lambda r:requests.append(r.url) if motion(r.url) else None)
   p.on('pageerror',lambda e:errors.append(str(e)))
   p.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('Content Security Policy' in m.text or 'integrity' in m.text.lower()) else None)
   try:
    p.goto(base+'/'+file,wait_until='load');p.evaluate('()=>document.fonts.ready')
    stage=p.locator('.object-stage');wrap=stage.locator('[data-oi-service-motion]');pic=wrap.locator('picture img');button=stage.locator('[data-service-replay]')
    stage.scroll_into_view_if_needed();pic.evaluate('e=>e.decode()')
    geometry=stage.bounding_box();assert geometry and p.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1')
    if mode in ('reduce','nojs'):
     p.wait_for_timeout(250);assert not requests and pic.is_visible() and not button.is_visible()
     rows.append({'key':key,'mode':mode,'requests':requests,'geometry':geometry});continue
    button.wait_for(state='visible')
    if mode=='failure':
     p.wait_for_function("()=>document.querySelector('[data-oi-service-motion]').dataset.cinemaState==='error'",timeout=15000)
     assert pic.is_visible() and stage.locator('video,.oi-cinema-frame').count()==0
     rows.append({'key':key,'mode':mode,'requests':requests,'geometry':geometry});continue
    phase='autoplay'
    # Loading may already have completed while fonts were decoded. Replay explicitly if so.
    state=wrap.get_attribute('data-cinema-state')
    if state=='settled':button.click()
    p.wait_for_function("()=>document.querySelector('[data-oi-service-motion]').dataset.cinemaState==='playing'",timeout=15000)
    assert stage.locator('video,.oi-cinema-frame').count()==1
    # Autoplay has actually reached playing above. For visual evidence restart
    # from a known user action if load/screenshot overhead consumes the clip.
    # Require two images captured within the SAME playback epoch; never use
    # the static poster or count a transition into settled as motion evidence.
    deltas=[];epochs=[]
    for attempt in range(3):
     if attempt:
      state=wrap.get_attribute('data-cinema-state')
      if state in ('loading','playing'):button.click()
      if wrap.get_attribute('data-cinema-state') in ('loading','playing'):
       p.wait_for_function("()=>!['loading','playing'].includes(document.querySelector('[data-oi-service-motion]').dataset.cinemaState)")
      button.click()
      p.wait_for_function("()=>document.querySelector('[data-oi-service-motion]').dataset.cinemaState==='playing'",timeout=15000)
     early=out/(key+f'-epoch-{attempt}-early.png')
     # Page capture with an explicit clip avoids locator auto-scroll and
     # redundant per-element stabilization in a 1.5-second scene.
     clip=stage.bounding_box()
     if not clip:raise AssertionError('missing stage bounds')
     x=max(0,clip['x']);y=max(0,clip['y']);right=min(w,clip['x']+clip['width']);bottom=min(h,clip['y']+clip['height'])
     assert right>x and bottom>y,clip
     shot={'x':x,'y':y,'width':right-x,'height':bottom-y}
     def clipped(path):
      before=len(errors);p.screenshot(path=str(path),clip=shot)
      new=errors[before:]
      if new and all('Refused to apply a stylesheet because its hash' in e and 'Content Security Policy' in e for e in new):
       diagnostics.extend(new);del errors[before:]
     if wrap.get_attribute('data-cinema-state')!='playing':continue
     clipped(early)
     if wrap.get_attribute('data-cinema-state')!='playing':continue
     epoch=[]
     for sample in range(3):
      p.wait_for_timeout(110)
      if wrap.get_attribute('data-cinema-state')!='playing':break
      late=out/(key+f'-epoch-{attempt}-motion-{sample}.png')
      clipped(late)
      if wrap.get_attribute('data-cinema-state')!='playing':break
      with Image.open(early) as a,Image.open(late) as b_img:
       epoch.append(sum(ImageStat.Stat(ImageChops.difference(a.convert('RGB'),b_img.convert('RGB'))).mean)/3)
      if epoch[-1]>.04:break
     epochs.append(epoch);deltas.extend(epoch)
     if max(deltas,default=0)>.04:break
    delta=max(deltas,default=0)
    assert delta>.04,{'pixel_deltas':epochs,'state':wrap.get_attribute('data-cinema-state')}
    phase='settled cleanup'
    p.wait_for_function("()=>document.querySelector('[data-oi-service-motion]').dataset.cinemaState==='settled'",timeout=15000)
    assert stage.locator('video,.oi-cinema-frame').count()==0
    assert pic.is_visible() or stage.locator('.oi-cinema-still:visible').count()==1
    capture(p,stage,out/(key+'-settled.png'),errors,diagnostics)
    phase='settled theme switch'
    # Native final artwork is transparent and shared across themes.
    # Check DOM identity rather than merely existence after repaint.
    if target!='management':
     assert stage.locator('.oi-cinema-still').count()==1
     p.evaluate("()=>window.__settledProof=document.querySelector('.oi-cinema-still')")
     before_theme=p.evaluate("()=>document.documentElement.dataset.theme")
     p.locator('#theme').click()
     p.wait_for_function("before=>document.documentElement.dataset.theme!==before",arg=before_theme)
     assert p.evaluate("()=>document.querySelector('.oi-cinema-still')===window.__settledProof")
     assert wrap.get_attribute('data-cinema-state')=='settled' and stage.locator('video').count()==0
     p.locator('#theme').click()
     p.wait_for_function("before=>document.documentElement.dataset.theme===before",arg=before_theme)
     assert p.evaluate("()=>document.querySelector('.oi-cinema-still')===window.__settledProof")
     stage.scroll_into_view_if_needed()
    phase='replay/stop'
    button.click();p.wait_for_function("()=>document.querySelector('[data-oi-service-motion]').dataset.cinemaState==='playing'",timeout=15000)
    button.click();assert stage.locator('video,.oi-cinema-frame').count()==0 and pic.is_visible()
    phase='reduced motion mid-session'
    button.click();p.wait_for_function("()=>document.querySelector('[data-oi-service-motion]').dataset.cinemaState==='playing'",timeout=15000)
    p.emulate_media(reduced_motion='reduce');p.wait_for_function("()=>!document.querySelector('.oi-cinema-film:not(template *),.oi-cinema-frame')",timeout=6000)
    assert pic.is_visible() and not button.is_visible()
    end=stage.bounding_box();assert abs(end['width']-geometry['width'])<=2 and abs(end['height']-geometry['height'])<=2
    assert len(set(requests))==1 and not errors,(requests,errors)
    rows.append({'key':key,'mode':mode,'pixel_delta':delta,'in_playback_deltas':deltas,'requests':requests,'geometry':geometry,'capture_diagnostics':diagnostics})
   except Exception as e:fails.append({'key':key,'phase':phase,'error':repr(e),'requests':requests,'errors':errors})
   finally:c.close()
  b.close()
finally:s.shutdown()
(out/'report.json').write_text(json.dumps({'engine':engine,'target':target,'results':rows,'failures':fails,'limits':['no physical iPhone','theme latency is a separate unresolved performance gate','video backdrop seam requires visual review at all sizes']},indent=2))
assert len(rows)==15 and not fails,fails
