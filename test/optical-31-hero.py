"""Actual interactive mode: one renderer, drag, keyboard, switching and cleanup."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops,ImageStat
import threading,os,json
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=s.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{s.server_port}';out=Path('hero31-review');out.mkdir(exist_ok=True)
engine=os.environ['ENGINE'];rows=[];fails=[]
try:
 with sync_playwright() as pw:
  b=getattr(pw,engine).launch()
  for w,h,dpr in ((390,844,3),(1440,900,2)):
   for theme in ('light','dark'):
    for motion in ('no-preference','reduce'):
     key=f'{engine}-{w}-{theme}-{motion}';c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,color_scheme=theme,reduced_motion=motion,is_mobile=w<500,has_touch=w<500);p=c.new_page();errors=[]
     c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
     p.on('pageerror',lambda e:errors.append(str(e)))
     p.on('console',lambda m:errors.append(m.text) if m.type=='error' and 'integrity' in m.text.lower() else None)
     try:
      p.goto(base+'/index.html',wait_until='load');p.evaluate('()=>document.fonts.ready')
      scene=p.locator('#scene');scene.scroll_into_view_if_needed();mode=p.locator('#heroMode');replay=p.locator('#replay');stage=p.locator('.oi-native-hero');canvas=p.locator('canvas.folio')
      if motion=='reduce':assert not mode.is_visible() and canvas.count()==0 and stage.is_visible()
      else:
       mode.wait_for(state='visible');p.wait_for_function("()=>document.querySelector('.oi-native-hero').dataset.motionState==='settled'",timeout=15000)
       # Native cinematic scene must respond before entering the independent Canvas mode.
       b0=scene.bounding_box();assert b0
       before_native=out/(key+'-cinema-before.png');after_native=out/(key+'-cinema-after.png')
       stage.screenshot(path=str(before_native))
       if w<500:
        # WebKit has no Playwright touch-drag API; exercise the PointerEvent path explicitly.
        # This is not a physical iPhone test.
        scene.dispatch_event('pointerdown',{'pointerType':'touch','pointerId':7,'isPrimary':True,'clientX':b0['x']+b0['width']*.45,'clientY':b0['y']+b0['height']*.4})
        scene.dispatch_event('pointermove',{'pointerType':'touch','pointerId':7,'isPrimary':True,'clientX':b0['x']+b0['width']*.83,'clientY':b0['y']+b0['height']*.4})
       else:p.mouse.move(b0['x']+b0['width']*.83,b0['y']+b0['height']*.4)
       p.wait_for_function("()=>document.querySelector('.oi-native-hero').dataset.responding==='true'")
       p.wait_for_timeout(160)
       stage.screenshot(path=str(after_native))
       with Image.open(before_native) as x,Image.open(after_native) as y:native_delta=sum(ImageStat.Stat(ImageChops.difference(x.convert('RGB'),y.convert('RGB'))).mean)/3
       assert native_delta>.04,native_delta
       scene.dispatch_event('pointercancel',{'pointerId':7,'pointerType':'touch'})
       p.wait_for_function("()=>!document.querySelector('.oi-native-hero').dataset.responding")
       mode.click();assert mode.get_attribute('aria-pressed')=='true' and canvas.count()==1 and stage.is_hidden()
       assert p.locator('.oi-hero-moving').count()==0
       before=out/(key+'-before.png');after=out/(key+'-after.png')
       canvas.screenshot(path=str(before))
       replay.focus();p.keyboard.press('ArrowRight');p.keyboard.press('ArrowRight');canvas.screenshot(path=str(after))
       with Image.open(before) as x,Image.open(after) as y:delta=sum(ImageStat.Stat(ImageChops.difference(x.convert('RGB'),y.convert('RGB'))).mean)/3
       assert delta>.04,delta
       for i in range(2):
        mode.click();assert stage.is_visible() and canvas.count()==0 and mode.get_attribute('aria-pressed')=='false'
        mode.click();assert canvas.count()==1 and stage.is_hidden()
       p.emulate_media(reduced_motion='reduce')
       p.wait_for_function("()=>!document.querySelector('canvas.folio')");assert stage.is_visible() and not mode.is_visible()
      assert p.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1') and not errors,errors
      mobile_review=[]
      if w<500:
       for width in (320,390,430):
        p.set_viewport_size({'width':width,'height':844})
        p.locator('#prepTitle').scroll_into_view_if_needed()
        probe=p.locator('#prepTitle').evaluate("""e=>{const word=e.querySelector('em'),r=document.createRange();r.selectNodeContents(word);const rects=Array.from(r.getClientRects());const title=e.getBoundingClientRect(),folder=document.querySelector('#prepare .folder').getBoundingClientRect();return {wordRects:rects.length,wordWidth:rects[0]?.width||0,headingWidth:title.width,overlap:folder.top<title.bottom&&folder.bottom>title.top&&folder.left<title.right&&folder.right>title.left,overflow:document.documentElement.scrollWidth>innerWidth+1,blur:getComputedStyle(document.querySelector('.topbar')).backdropFilter||getComputedStyle(document.querySelector('.topbar')).webkitBackdropFilter}}""")
        assert probe['wordRects']==1 and probe['wordWidth']<=probe['headingWidth']+1 and not probe['overlap'] and not probe['overflow'] and probe['blur']=='none',probe
        p.locator('#prepare').screenshot(path=str(out/(key+f'-prepare-{width}.png')))
        mobile_review.append({'width':width,**probe})
       p.set_viewport_size({'width':390,'height':844})
       # Measure actual synthetic scroll frame intervals (not device FPS certification).
       cadence=p.evaluate("""async()=>{window.scrollTo({top:0,behavior:'instant'});const values=[];let previous=performance.now();for(let i=0;i<100;i++){await new Promise(requestAnimationFrame);const now=performance.now();values.push(now-previous);previous=now;window.scrollBy({top:100,behavior:'instant'});}values.sort((a,b)=>a-b);return {median:values[50],p95:values[95],max:values[99],samples:values.length}}""")
       mobile_review.append({'synthetic_scroll_ms':cadence})
      rows.append({'key':key,'pixel_delta':delta if motion!='reduce' else None,'cinematic_pixel_delta':native_delta if motion!='reduce' else None,'mobile_review':mobile_review})
     except Exception as e:fails.append({'key':key,'error':str(e),'repr':repr(e)})
     finally:c.close()
  b.close()
finally:s.shutdown()
(out/'report.json').write_text(json.dumps({'engine':engine,'results':rows,'failures':fails,'scope':'3.1 development, not public'},indent=2))
assert len(rows)==8 and not fails,fails
