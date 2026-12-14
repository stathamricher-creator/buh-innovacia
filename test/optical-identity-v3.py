"""Verify the compact family at 24/32/48 and actual site components.
No bypass of CSP and no screenshot-injected inline style in security measurements.
"""
import json,os,threading,math
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
root=Path(os.environ['STAGE_ROOT']).resolve();out=Path(os.environ['IDENTITY_OUT']).resolve();out.mkdir(parents=True,exist_ok=True)
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(root),**kw)
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}'
results=[];failures=[]
files=['index.html','buhgalterskoe-obsluzhivanie.html','kadrovoe-obsluzhivanie.html','upravlencheskiy-uchet.html','vosstanovlenie-ucheta.html','registraciya-ooo-ip.html','privacy.html','consent.html']
try:
 with sync_playwright() as pw:
  for engine in ('chromium','webkit'):
   browser=getattr(pw,engine).launch()
   for width,height,expected in ((320,740,24),(390,844,32),(1440,900,48)):
    for theme in ('light','dark'):
     for file in files:
      key=f'{engine}-{width}-{theme}-{file}'
      context=browser.new_context(viewport={'width':width,'height':height},color_scheme=theme,reduced_motion='reduce',is_mobile=width<500,has_touch=width<500)
      page=context.new_page();errors=[]
      page.on('pageerror',lambda e:errors.append(str(e)))
      page.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('Content Security Policy' in m.text or 'integrity' in m.text.lower()) else None)
      context.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base+'/') else route.abort())
      try:
       page.goto(base+'/'+file,wait_until='load');page.evaluate('()=>document.fonts.ready')
       data=page.evaluate("""()=>{const r=e=>{const b=e.getBoundingClientRect();return {x:b.x,y:b.y,w:b.width,h:b.height,right:b.right}};return {theme:document.documentElement.dataset.theme,overflow:document.documentElement.scrollWidth-innerWidth,token:getComputedStyle(document.documentElement).getPropertyValue('--oi-display-weight').trim(),brand:[...document.querySelectorAll('.topbar .brand')].map(r),icons:[...document.querySelectorAll('svg[data-oi-icon]')].map(e=>({key:e.dataset.oiIcon,tab:e.classList.contains('service-icon'),hidden:e.getAttribute('aria-hidden'),...r(e),viewBox:e.getAttribute('viewBox')}))}}""")
       assert data['theme']==theme and data['overflow']<=1 and data['token']=='670',data
       assert all(b['x']>=-1 and b['right']<=width+1 for b in data['brand']),data
       assert all(i['hidden']=='true' and i['viewBox']=='0 0 36 36' for i in data['icons']),data
       if file=='index.html':
        tabs=[i for i in data['icons'] if i['tab']]
        assert {i['key'] for i in tabs}=={'acc','hr','management','restore','reg'},tabs
        assert all(abs(i['w']-expected)<1 and abs(i['h']-expected)<1 for i in tabs),tabs
        for selector,value in [('data-pick-workflow','hr'),('data-clarity-pick','early'),('data-report-pick','bank')]:
         el=page.locator(f'[{selector}="{value}"]');el.click(timeout=10000)
         assert el.get_attribute('aria-pressed')=='true',(selector,value)
        if width==320:
         page.locator('#menu').click();assert page.locator('#menu').get_attribute('aria-expanded')=='true'
         page.keyboard.press('Escape')
        # Legacy atlas replacement used to erase native compact art after
        # IntersectionObserver/decode. Verify the actual vector children
        # after service selection and two frames, not just outer geometry.
        page.locator('#workflowSelect').scroll_into_view_if_needed()
        page.wait_for_timeout(700)
        native=page.evaluate("""()=>[...document.querySelectorAll('#workflowSelect svg.oi-micro')].map(e=>({key:e.dataset.oiIcon,rects:e.querySelectorAll('rect').length,paths:e.querySelectorAll('path').length,images:e.querySelectorAll('image').length,fill:getComputedStyle(e.querySelector('rect')).fill,opacity:getComputedStyle(e).opacity}))""")
        assert len(native)==5 and all(i['rects']>=3 and i['paths']>=1 and i['images']==0 and i['fill'] not in ('none','rgba(0, 0, 0, 0)') and float(i['opacity'])>0 for i in native),native
        data['native_glyphs_after_interaction']=native
        # Save viewport and icon screenshot AFTER separating runtime security
        # messages from browser screenshot implementation side effects.
       assert not errors,errors
       data['runtime_errors']=errors.copy()
       if file=='index.html':
        page.locator('#workflowSelect').screenshot(path=str(out/f'{key}-icons.png'))
       if file in ('index.html','buhgalterskoe-obsluzhivanie.html') and width in (390,1440):
        page.evaluate('()=>scrollTo(0,0)');page.screenshot(path=str(out/f'{key}-header.png'))
       data['capture_errors']=errors[len(data['runtime_errors']):]
       results.append({'key':key,**data})
      except Exception as e:failures.append({'key':key,'error':str(e)})
      finally:context.close()
   browser.close()
finally:server.shutdown();server.server_close()
(out/'report.json').write_text(json.dumps({'results':results,'failures':failures,'limitations':['synthetic browsers, not physical iPhone','visual acceptance of icon screenshots separate','no final hero or material approval']},indent=2))
if failures:raise SystemExit(str(failures))
assert len(results)==96,len(results)
print('96 actual pages; compact icon sizes, navigation, shared tokens and functional interactions verified.')
