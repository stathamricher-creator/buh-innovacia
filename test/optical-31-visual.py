"""Capture the same service viewport and scroll positions before/after optical optimization.
No visual approval from automated pixel metrics alone."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops,ImageStat
import threading,os,json
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
servers=[];urls={}
for name,folder in [('before',os.environ['PREVIOUS']),('after',str(Path.cwd()))]:
 s=ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory=folder));threading.Thread(target=s.serve_forever,daemon=True).start();servers.append(s);urls[name]=f'http://127.0.0.1:{s.server_port}'
out=Path('optical31-visual');out.mkdir(exist_ok=True)
target=os.environ['TARGET'];file={'acc':'buhgalterskoe-obsluzhivanie.html','hr':'kadrovoe-obsluzhivanie.html','management':'upravlencheskiy-uchet.html','restore':'vosstanovlenie-ucheta.html','reg':'registraciya-ooo-ip.html'}[target]
rows=[]
try:
 with sync_playwright() as pw:
  b=pw.webkit.launch()
  for w,h,dpr in ((390,844,3),(1440,900,2)):
   for theme in ('light','dark'):
    key=f'{target}-{w}-{theme}'
    positions=['top','map','cases','contact']
    for version in ('before','after'):
     c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,color_scheme=theme,reduced_motion='reduce',is_mobile=w<500,has_touch=w<500)
     p=c.new_page();base=urls[version];errors=[]
     c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
     p.on('pageerror',lambda e:errors.append(str(e)))
     p.on('console',lambda m:errors.append(m.text) if m.type=='error' and 'integrity' in m.text.lower() else None)
     p.goto(base+'/'+file,wait_until='load');p.evaluate('()=>document.fonts.ready');p.wait_for_timeout(350)
     for pos,sel in zip(positions,['#serviceMain','.service-map','#service-cases','#service-contact']):
      if pos=='top':p.evaluate('()=>window.scrollTo(0,0)')
      else:p.locator(sel).scroll_into_view_if_needed()
      p.wait_for_timeout(250)
      p.screenshot(path=str(out/(key+'-'+pos+'-'+version+'.png')))
      assert not errors,errors
     c.close()
    for pos in positions:
     a=out/(key+'-'+pos+'-before.png');z=out/(key+'-'+pos+'-after.png')
     with Image.open(a) as x,Image.open(z) as y:
      delta=sum(ImageStat.Stat(ImageChops.difference(x.convert('RGB'),y.convert('RGB'))).mean)/3
     rows.append({'key':key,'position':pos,'mean_rgb_delta':delta})
  b.close()
finally:
 for s in servers:s.shutdown();s.server_close()
(out/'report.json').write_text(json.dumps({'rows':rows,'scope':'manual visual comparison required; reduced-motion static captures, not physical iPhone'},indent=2))
assert len(rows)==16
