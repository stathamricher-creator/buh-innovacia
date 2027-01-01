"""Focused mobile WebKit playback/blank-frame regression; no full matrix."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops,ImageStat
import threading,io
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=ThreadingHTTPServer(('127.0.0.1',0),H)
threading.Thread(target=s.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{s.server_port}'
finance_keys=('finance-documents','finance-cashflow','finance-finale')
keys=('acc','hr','management','restore','reg')+finance_keys
def ctx(b,reduced='no-preference'):
 return b.new_context(viewport={'width':390,'height':844},device_scale_factor=3,is_mobile=True,has_touch=True,color_scheme='light',reduced_motion=reduced)
def move(p,sel):
 p.locator(sel).evaluate("e=>e.scrollIntoView({block:'center',behavior:'instant'})")
def ready(p,sel):
 p.wait_for_function("""sel=>{const e=document.querySelector(sel),i=e?.querySelector('img.oi-home-film');return e?.dataset.homeCinemaState==='playing'&&i?.complete&&i.naturalWidth>0&&getComputedStyle(i).opacity==='1'}""",arg=sel,timeout=12000)
def poster(p,sel):
 return p.locator(sel+' .oi-home-poster').evaluate("""e=>e.complete&&e.naturalWidth>0&&getComputedStyle(e).visibility==='visible'&&getComputedStyle(e).opacity==='1'&&e.getBoundingClientRect().height>0""")
try:
 with sync_playwright() as pw:
  b=pw.webkit.launch()
  c=ctx(b);p=c.new_page();errors=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto(base+'/index.html',wait_until='domcontentloaded')
  assert p.locator('#replay,#heroMode,.oi-home-replay').count()==0
  for key in keys:
   sel=f'[data-home-cinema="{key}"]'
   proof=0
   for attempt in range(2):
    if attempt:
     p.evaluate("window.scrollTo({top:0,behavior:'instant'})")
     p.wait_for_timeout(250)
    move(p,sel)
    p.wait_for_function("sel=>{const i=document.querySelector(sel+' .oi-home-poster');return i?.complete&&i.naturalWidth>0}",arg=sel)
    assert poster(p,sel),('initial poster',key)
    ready(p,sel)
    assert poster(p,sel),('poster hidden',key)
    box=p.locator(sel+' .oi-home-screen').bounding_box()
    assert box and box['width']>100 and box['height']>100,box
    clip={'x':max(0,box['x']),'y':max(0,box['y']),'width':min(390,box['x']+box['width'])-max(0,box['x']),'height':min(844,box['y']+box['height'])-max(0,box['y'])}
    if clip['width']<=0 or clip['height']<=0:continue
    a=Image.open(io.BytesIO(p.screenshot(clip=clip))).convert('RGB')
    p.wait_for_timeout(140)
    if p.locator(sel).get_attribute('data-home-cinema-state')!='playing':continue
    z=Image.open(io.BytesIO(p.screenshot(clip=clip))).convert('RGB')
    if p.locator(sel).get_attribute('data-home-cinema-state')=='playing':
     proof=sum(ImageStat.Stat(ImageChops.difference(a,z)).mean)/3
     if proof>.025:break
   assert proof>.025,('no rendered movement',key,proof)
   print(key,'rendered frame delta',round(proof,3),flush=True)
   p.wait_for_function("sel=>document.querySelector(sel).dataset.homeCinemaState==='settled'",arg=sel,timeout=8000)
   assert poster(p,sel)
  # Interrupt a live financial scene, then return after it leaves the viewport.
  first,second=[f'[data-home-cinema="{k}"]' for k in finance_keys[:2]]
  p.evaluate("window.scrollTo({top:0,behavior:'instant'})")
  p.wait_for_timeout(250)
  for target,previous in ((first,None),(second,first),(first,second)):
   move(p,target);ready(p,target)
   assert p.locator('[data-home-cinema] .oi-home-film').count()==1
   if previous:
    assert p.locator(previous+' .oi-home-film').count()==0
    assert poster(p,previous)
  assert not errors,errors
  c.close()
  # Reduced motion: no financial decoder even after entering each viewport.
  c=ctx(b,'reduce');p=c.new_page()
  p.goto(base+'/index.html',wait_until='domcontentloaded')
  for key in finance_keys:
   sel=f'[data-home-cinema="{key}"]';move(p,sel)
   p.wait_for_function("sel=>{const i=document.querySelector(sel+' .oi-home-poster');return i?.complete&&i.naturalWidth>0}",arg=sel)
   p.wait_for_timeout(350)
   assert poster(p,sel)
   assert p.locator(sel).get_attribute('data-home-cinema-state')=='poster'
   assert p.locator('[data-home-cinema] .oi-home-film').count()==0
  c.close()
  # Forced media error: the poster must remain visible and decoded.
  c=ctx(b)
  c.route('**/*',lambda r:r.abort() if '-auto-' in r.request.url else r.continue_())
  p=c.new_page();p.goto(base+'/index.html',wait_until='domcontentloaded')
  sel='[data-home-cinema="acc"]';move(p,sel)
  p.wait_for_function("sel=>document.querySelector(sel).dataset.homeCinemaState==='error'",arg=sel,timeout=12000)
  assert poster(p,sel)
  print('forced animated media failure: decoded static fallback visible',flush=True)
  c.close()
  # Standalone service page, same mobile transport.
  c=ctx(b);p=c.new_page();p.goto(base+'/buhgalterskoe-obsluzhivanie.html',wait_until='domcontentloaded')
  move(p,'[data-oi-service-motion]')
  p.wait_for_function("""()=>{const w=document.querySelector('[data-oi-service-motion]'),i=w.querySelector('.oi-cinema-frame');return w.dataset.cinemaState==='playing'&&i?.complete&&i.naturalWidth>0&&getComputedStyle(i).opacity==='1'}""",timeout=12000)
  assert p.locator('[data-service-replay]').count()==0
  assert p.locator('[data-oi-service-motion] picture img').evaluate("e=>e.complete&&e.naturalWidth>0&&getComputedStyle(e).visibility==='visible'")
  print('standalone service autoplay with poster underneath',flush=True)
  c.close();b.close()
finally:s.shutdown()
