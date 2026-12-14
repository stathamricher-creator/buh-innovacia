import os,json,threading,functools
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
root=Path('release-preview').resolve();out=Path('preview-smoke');out.mkdir(exist_ok=True)
m=json.loads((root/'preview-manifest.json').read_text());engine=os.environ['ENGINE'];rows=[];fails=[]
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(root)));threading.Thread(target=s.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{s.server_port}'
try:
 with sync_playwright() as pw:
  b=getattr(pw,engine).launch()
  for w,h in ((390,844),(1440,900)):
   for theme in ('light','dark'):
    for name in m['pages']:
     c=b.new_context(viewport={'width':w,'height':h},color_scheme=theme,reduced_motion='reduce')
     page=c.new_page();errors=[];bad=[]
     c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
     page.on('pageerror',lambda e:errors.append(str(e)))
     page.on('response',lambda r:bad.append(r.url) if r.url.startswith(base+'/') and r.status>=400 else None)
     key=f'{engine}-{w}-{theme}-{name}'
     try:
      page.goto(base+'/'+name,wait_until='load');page.evaluate('()=>document.fonts.ready')
      assert page.locator('h1').is_visible()
      assert page.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1')
      if name=='index.html':page.locator('.oi-hero-poster').evaluate('e=>e.decode()')
      elif name not in ('privacy.html','consent.html'):page.locator('.object-stage picture img').evaluate('e=>e.decode()')
      assert not errors and not bad,(errors,bad)
      page.screenshot(path=str(out/(key+'.png')))
      rows.append(key)
     except Exception as e:fails.append({'key':key,'error':str(e)})
     finally:c.close()
  b.close()
finally:s.shutdown();s.server_close()
(out/'report.json').write_text(json.dumps({'engine':engine,'passed':rows,'failures':fails,'limits':'static reduced-motion smoke only; not final QA'},indent=2))
assert len(rows)==32 and not fails,fails
