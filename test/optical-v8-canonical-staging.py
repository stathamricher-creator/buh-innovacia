"""Run canonical candidate, not HTML response substitution. Actual error fallback and replay."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops,ImageStat
import os,json,threading,re
root=Path.cwd();out=Path('hero-browser-evidence');out.mkdir(exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=s.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{s.server_port}'
rows=[];fails=[]
def capture(page,path,errors):
 assert not errors,errors
 page.screenshot(path=str(path))
 assert all('Refused to apply a stylesheet because its hash' in e and 'Content Security Policy' in e for e in errors),errors
 diagnostics=errors.copy();errors.clear();return diagnostics
try:
 with sync_playwright() as pw:
  engine=os.environ['ENGINE'];b=getattr(pw,engine).launch()
  for w,h,dpr in ((390,844,3),(1280,800,1),(1440,900,2)):
   for theme in ('light','dark'):
    for mode,js,failure in (('reduce',True,False),('reduce',False,False),('no-preference',True,False),('no-preference',True,True)):
     key=f'{engine}-{w}-{theme}-{mode}-js{js}-failure{failure}';errors=[];requests=[];bad=[]
     c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,color_scheme=theme,reduced_motion=mode,java_script_enabled=js,is_mobile=w<500,has_touch=w<500)
     def route(r):
      if failure and re.search(r'oi3-hero-v8-\d+\.webp',r.request.url):return r.abort()
      return r.continue_() if r.request.url.startswith(base+'/') else r.abort()
     c.route('**/*',route);page=c.new_page()
     page.on('pageerror',lambda e:errors.append(str(e)))
     page.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('Content Security Policy' in m.text or 'integrity' in m.text.lower()) else None)
     page.on('request',lambda r:requests.append(r.url) if re.search(r'oi3-hero-v8-\d+\.webp',r.url) else None)
     page.on('response',lambda r:bad.append(r.url) if r.url.startswith(base+'/') and r.status>=400 else None)
     phase='load';replay_delta=None;diagnostics=[]
     try:
      page.goto(base+'/index.html',wait_until='load');page.evaluate('()=>document.fonts.ready')
      assert page.locator('h1').is_visible() and page.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1')
      stage=page.locator('.oi-native-hero');poster=page.locator('.oi-hero-poster');poster.evaluate('e=>e.decode()')
      assert not bad,bad
      if mode=='reduce':
       assert not requests and poster.is_visible() and not page.locator('#replay').is_visible()
       assert page.locator('canvas.folio').count()==0
      else:
       page.locator('#scene').scroll_into_view_if_needed()
       if failure:
        phase='native failure and legacy fallback'
        page.wait_for_function("()=>['legacy','fallback'].includes(document.querySelector('.oi-native-hero').dataset.motionState)",timeout=12000)
        assert len(requests)==1
        assert page.locator('canvas.folio').is_visible() or poster.is_visible()
        diagnostics.extend(capture(page,out/(key+'-fallback.png'),errors))
       else:
        phase='first native playback'
        page.wait_for_function("()=>document.querySelector('.oi-native-hero').dataset.motionState==='playing'",timeout=12000)
        assert len(requests)==1 and page.locator('canvas.folio').count()==0,{'requests':requests,'canvas':page.locator('canvas.folio').count()}
        first=page.locator('.oi-hero-moving').element_handle();assert first is not None
        first_src=first.evaluate('e=>e.currentSrc||e.src')
        phase='first playback settled'
        page.wait_for_function("()=>document.querySelector('.oi-native-hero').dataset.motionState==='settled'",timeout=8000)
        assert poster.is_visible() and page.locator('.oi-hero-moving').count()==0,{'poster':poster.is_visible(),'moving':page.locator('.oi-hero-moving').count()}
        phase='replay'
        page.locator('#replay').click()
        page.wait_for_function("()=>document.querySelector('.oi-native-hero').dataset.motionState==='playing'",timeout=10000)
        moving=page.locator('.oi-hero-moving');second=moving.element_handle()
        assert second and second.evaluate('e=>e.currentSrc||e.src')==first_src
        assert first.evaluate('e=>!e.isConnected') and moving.count()==1
        # A cache hit need not generate another network request. Require actual
        # painted change and exact same resource, never duplicate downloads.
        assert 1<=len(requests)<=2 and len(set(requests))==1,requests
        phase='replay actual painted movement'
        shot1=out/(key+'-replay-early.png');shot2=out/(key+'-replay-late.png')
        assert moving.is_visible(),{'state':stage.get_attribute('data-motion-state'),'requests':requests}
        assert not errors,errors
        stage.screenshot(path=str(shot1));assert all('Refused to apply a stylesheet because its hash' in e and 'Content Security Policy' in e for e in errors),errors
        diagnostics.extend(errors);errors.clear()
        page.wait_for_timeout(450)
        stage.screenshot(path=str(shot2));assert all('Refused to apply a stylesheet because its hash' in e and 'Content Security Policy' in e for e in errors),errors
        diagnostics.extend(errors);errors.clear()
        with Image.open(shot1) as x,Image.open(shot2) as y:
         assert x.size==y.size,(x.size,y.size)
         replay_delta=sum(ImageStat.Stat(ImageChops.difference(x.convert('RGB'),y.convert('RGB'))).mean)/3
        assert replay_delta>.04,{'pixel_delta':replay_delta,'requests':requests,'state':stage.get_attribute('data-motion-state')}
        phase='reduced motion after replay'
        page.emulate_media(reduced_motion='reduce')
        page.wait_for_function("()=>document.querySelector('.oi-native-hero').dataset.motionState==='poster'",timeout=5000)
        assert poster.is_visible() and page.locator('.oi-hero-moving').count()==0,{'poster':poster.is_visible(),'moving':page.locator('.oi-hero-moving').count()}
       phase='financial interaction'
       page.locator('[data-clarity-pick="early"]').click()
       assert page.locator('[data-clarity-pick="early"]').get_attribute('aria-pressed')=='true'
      phase='final capture';diagnostics.extend(capture(page,out/(key+'.png'),errors))
      rows.append({'key':key,'requests':requests,'state':stage.get_attribute('data-motion-state'),'capture_diagnostics':diagnostics,'replay_pixel_delta':replay_delta})
     except Exception as e:fails.append({'key':key,'phase':phase,'requests':requests,'error':str(e),'repr':repr(e)})
     finally:c.close()
  b.close()
finally:s.shutdown();s.server_close()
(out/'report.json').write_text(json.dumps({'engine':engine,'results':rows,'failures':fails,'status':'canonical candidate only; final performance and visual acceptance pending'},indent=2))
assert len(rows)==24 and not fails,fails
