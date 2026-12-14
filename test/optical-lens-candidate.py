"""Actual native disclosure, keyboard/touch, no-JS and source integrity in both themes."""
import os,json,threading,functools
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
root=Path.cwd();out=Path(os.environ['OUT']);out.mkdir(parents=True,exist_ok=True)
engine=os.environ['ENGINE'];smoke=os.environ.get('LENS_SMOKE')=='1'
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
rows=[];fails=[]
try:
 with sync_playwright() as pw:
  browser=getattr(pw,engine).launch()
  for w,h in ((320,740),(390,844),(1440,900)):
   for theme in ('light','dark'):
    for motion,js in (('reduce',True),('no-preference',True),('reduce',False)):
     if smoke and (w,theme,motion,js) not in ((320,'light','reduce',False),(1440,'dark','no-preference',True)):continue
     key=f'{engine}-{w}-{theme}-{motion}-js{js}'
     ctx=browser.new_context(viewport={'width':w,'height':h},color_scheme=theme,reduced_motion=motion,java_script_enabled=js,is_mobile=w<500,has_touch=w<500)
     ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
     page=ctx.new_page();page.bring_to_front();errors=[]
     page.on('pageerror',lambda e:errors.append(str(e)))
     page.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('Content Security Policy' in m.text or 'integrity' in m.text.lower()) else None)
     phase='load'
     try:
      page.goto(base+'/index.html#example',wait_until='load');page.evaluate('()=>document.fonts.ready')
      lens=page.locator('#analysisLens');summary=lens.locator('summary');layer=lens.locator('.oi-analysis-layer');im=layer.locator('img')
      assert lens.count()==1 and not lens.evaluate('e=>e.open') and not layer.is_visible()
      assert summary.locator('svg').count()==1 and summary.evaluate("e=>getComputedStyle(e,'::after').display==='none'")
      facts=page.locator('#report .papers b, #report .summary-print .balance b').all_text_contents()
      assert len(facts)==6
      summary.scroll_into_view_if_needed();box=summary.bounding_box();assert box['height']>=44
      phase='open'
      if w<500:summary.tap()
      else:summary.focus();summary.press('Enter')
      assert lens.evaluate('e=>e.open') and layer.is_visible()
      assert summary.evaluate("e=>getComputedStyle(e,'::after').display==='none'")
      assert 'два источника' in layer.inner_text() and layer.locator('h4').is_visible()
      im.scroll_into_view_if_needed();page.wait_for_function('e=>e.complete&&e.naturalWidth===480',arg=im.element_handle(),timeout=10000)
      detail=im.evaluate("""async e=>{await e.decode();let b=e.getBoundingClientRect();return {w:b.width,h:b.height,left:b.left,right:b.right,source:e.currentSrc,alt:e.alt,center:document.elementFromPoint(b.x+b.width/2,b.y+b.height/2)?.className}}""")
      assert detail['source'].endswith('oi3-finance-lens.webp?v=aca84e4d3d75') and detail['alt']=='' and detail['w']>=100 and detail['left']>=-1 and detail['right']<=w+1,detail
      assert page.locator('#report .papers b, #report .summary-print .balance b').all_text_contents()==facts
      assert page.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1')
      assert not errors,errors
      if w in (390,1440) and motion=='reduce' and js:
       lens.screenshot(path=str(out/f'{key}-open.png'))
       assert all('Refused to apply a stylesheet because its hash' in e and 'Content Security Policy' in e for e in errors),errors
       errors.clear()
      phase='close'
      if w<500:summary.tap()
      else:summary.focus();summary.press('Space')
      assert not lens.evaluate('e=>e.open') and not layer.is_visible()
      assert not errors,errors
      rows.append({'key':key,'art':detail,'facts':facts,'control':box})
     except Exception as e:fails.append({'key':key,'phase':phase,'error':str(e)})
     finally:ctx.close()
  browser.close()
finally:server.shutdown();server.server_close()
(out/'report.json').write_text(json.dumps({'engine':engine,'results':rows,'failures':fails,'limits':['native still and disclosure, not physical-device test','visual review and integration required']},indent=2,ensure_ascii=False))
assert len(rows)==(2 if smoke else 18) and not fails,fails
