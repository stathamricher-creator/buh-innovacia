"""Interactive-first Hero regression: real Canvas motion, pause, scrub and V8 fallback.
No physical iPhone claim. Timing and final visual superiority are separate gates."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops,ImageStat
import os,json,threading,re,base64,io
out=Path('interactive-hero-evidence');out.mkdir(exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=s.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{s.server_port}'
rows=[];fails=[]
def snapshot(canvas):
 return canvas.evaluate("e=>e.toDataURL()")
def delta(a,b):
 with Image.open(io.BytesIO(base64.b64decode(a.split(',')[1]))) as x,Image.open(io.BytesIO(base64.b64decode(b.split(',')[1]))) as y:
  assert x.size==y.size,(x.size,y.size)
  return sum(ImageStat.Stat(ImageChops.difference(x.convert('RGBA'),y.convert('RGBA'))).mean)/4
def capture(page,path,errors):
 assert not errors,errors
 page.screenshot(path=str(path))
 assert all('Refused to apply a stylesheet because its hash' in e and 'Content Security Policy' in e for e in errors),errors
 d=errors.copy();errors.clear();return d
try:
 with sync_playwright() as pw:
  engine=os.environ['ENGINE'];browser=getattr(pw,engine).launch()
  for w,h,dpr in ((390,844,3),(1280,800,1),(1440,900,2)):
   for theme in ('light','dark'):
    for mode in ('interactive','reduce','no-js','canvas-unavailable'):
     key=f'{engine}-{w}-{theme}-{mode}';errors=[];requests=[];bad=[];phase='load';result={}
     c=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,color_scheme=theme,reduced_motion='reduce' if mode in ('reduce','no-js') else 'no-preference',java_script_enabled=mode!='no-js',is_mobile=w<500,has_touch=w<500)
     c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
     if mode=='canvas-unavailable':
      c.add_init_script("const old=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,...a){return t==='2d'?null:old.call(this,t,...a)}")
     page=c.new_page()
     page.on('pageerror',lambda e:errors.append(str(e)))
     page.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('Content Security Policy' in m.text or 'integrity' in m.text.lower()) else None)
     page.on('request',lambda r:requests.append(r.url) if re.search(r'oi3-hero-v8-\\d+\\.webp',r.url) else None)
     page.on('response',lambda r:bad.append(r.url) if r.url.startswith(base+'/') and r.status>=400 else None)
     try:
      page.goto(base+'/index.html',wait_until='load')
      stage=page.locator('.oi-native-hero');poster=page.locator('.oi-hero-poster');scene=page.locator('#scene');canvas=page.locator('canvas.folio');button=page.locator('#replay')
      assert page.locator('h1').is_visible() and page.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1')
      assert not bad,bad
      if mode in ('reduce','no-js'):
       poster.evaluate('e=>e.decode()')
       assert poster.is_visible() and not requests and canvas.count()==0 and not button.is_visible()
      elif mode=='canvas-unavailable':
       phase='native fallback'
       scene.scroll_into_view_if_needed()
       page.wait_for_function("()=>['playing','settled'].includes(document.querySelector('.oi-native-hero').dataset.motionState)",timeout=12000)
       assert canvas.count()==0 and len(set(requests))==1,requests
       page.wait_for_function("()=>document.querySelector('.oi-native-hero').dataset.motionState==='settled'",timeout=9000)
       assert poster.is_visible()
      else:
       phase='primary Canvas'
       scene.scroll_into_view_if_needed()
       page.wait_for_function("()=>document.querySelector('#scene').dataset.oiHeroMode==='interactive'",timeout=12000)
       assert canvas.count()==1 and canvas.is_visible() and not stage.is_visible() and not requests
       phase='automatic painted movement'
       a=snapshot(canvas);page.wait_for_timeout(650);b=snapshot(canvas)
       motion=delta(a,b)
       if motion<=.04:
        page.wait_for_timeout(1800);motion=delta(b,snapshot(canvas))
       assert motion>.04,motion
       phase='pause'
       button.click();page.wait_for_timeout(200)
       a=snapshot(canvas);page.wait_for_timeout(250);assert delta(a,snapshot(canvas))==0
       phase='pointer drag (browser mouse input)'
       r=canvas.bounding_box();x=r['x']+r['width']*.28;y=r['y']+r['height']*.48
       page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+r['width']*.38,y,steps=8);page.mouse.up()
       dragged=delta(a,snapshot(canvas));assert dragged>.04,dragged
       phase='keyboard scrub'
       button.focus();a=snapshot(canvas);button.press('ArrowRight');keyboard=delta(a,snapshot(canvas));assert keyboard>.04,keyboard
       result={'motion_delta':motion,'drag_delta':dragged,'keyboard_delta':keyboard}
       phase='reduced motion after interactive playback'
       page.emulate_media(reduced_motion='reduce')
       page.wait_for_function("()=>document.querySelector('#scene').dataset.oiInteractiveState==='static'")
       assert not button.is_visible()
       a=snapshot(canvas);page.wait_for_timeout(300);assert delta(a,snapshot(canvas))==0
       assert not requests
      phase='capture';result['capture_diagnostics']=capture(page,out/(key+'.png'),errors)
      rows.append({'key':key,'requests':requests,**result})
     except Exception as e:fails.append({'key':key,'phase':phase,'error':repr(e),'requests':requests,'browser_errors':errors})
     finally:c.close()
  browser.close()
finally:s.shutdown();s.server_close()
(out/'report.json').write_text(json.dumps({'engine':engine,'results':rows,'failures':fails,'limits':['mouse drag on browser emulation; not physical touch or iPhone','no claim of final performance or art acceptance']},indent=2))
assert len(rows)==24 and not fails,fails
