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
      rows.append({'key':key,'pixel_delta':delta if motion!='reduce' else None})
     except Exception as e:fails.append({'key':key,'error':str(e),'repr':repr(e)})
     finally:c.close()
  b.close()
finally:s.shutdown()
(out/'report.json').write_text(json.dumps({'engine':engine,'results':rows,'failures':fails,'scope':'3.1 development, not public'},indent=2))
assert len(rows)==8 and not fails,fails
