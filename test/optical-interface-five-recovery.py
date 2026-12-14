"""Recover legal contexts and verify every current command-glass class.
Exact previously reviewed patch; no external actions or submissions."""
import os,json,threading,functools
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
root=Path(os.environ['SITE_ROOT']).resolve();out=Path(os.environ['OUT']);out.mkdir(parents=True,exist_ok=True)
engine=os.environ['ENGINE'];assert engine in ('chromium','webkit')
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
rows=[];fail=[]
def setup(browser,w,h,theme,motion):
 ctx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=1,color_scheme=theme,reduced_motion=motion,is_mobile=w<500,has_touch=w<500)
 ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
 page=ctx.new_page();errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('Content Security Policy' in m.text or 'integrity' in m.text.lower()) else None)
 return ctx,page,errors
def openpage(page,file):
 page.goto(base+'/'+file,wait_until='load');page.evaluate('()=>document.fonts.ready')
def state(el):
 return el.evaluate("""e=>{let b=e.getBoundingClientRect(),s=getComputedStyle(e);return {w:b.width,h:b.height,focus:e.matches(':focus-visible'),outline:s.outlineStyle,outlineWidth:s.outlineWidth,background:s.backgroundImage,color:s.color,border:s.borderTopColor,shadow:s.boxShadow,scale:s.scale,transform:s.transform,filter:s.backdropFilter||s.webkitBackdropFilter||'none'}}""")
def check(page,el,motion):
 el.scroll_into_view_if_needed();page.wait_for_timeout(200)
 a=state(el);assert a['w']>=44 and a['h']>=44 and a['filter']=='none',a
 el.focus();page.keyboard.press('Tab');page.keyboard.press('Shift+Tab')
 assert el.evaluate("e=>document.activeElement===e&&e.matches(':focus-visible')"),'keyboard focus did not return'
 f=state(el);assert f['outline']!='none' and float(f['outlineWidth'].replace('px',''))>=2,f
 b=el.bounding_box();x=b['x']+b['width']/2;y=b['y']+b['height']/2
 assert el.evaluate("e=>{const b=e.getBoundingClientRect();return e.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2))}"),'center occluded'
 page.mouse.move(x,y);page.wait_for_timeout(180);h=state(el)
 page.mouse.down();page.wait_for_timeout(120);press=state(el)
 if motion=='no-preference':assert press['scale'] not in ('none','1') or press['transform']!=h['transform'],(h,press)
 else:assert press['scale'] in ('none','1'),press
 # Release outside the target, never submit or follow external links.
 page.mouse.move(1,1);page.mouse.up()
 return {'default':a,'focus':f,'hover':h,'press':press}
try:
 with sync_playwright() as pw:
  browser=getattr(pw,engine).launch()
  for w,h in ((390,844),(1440,900)):
   for theme in ('light','dark'):
    for file in ('privacy.html','consent.html'):
     key=f'{engine}-{w}-{theme}-{file}'
     ctx,page,errors=setup(browser,w,h,theme,'reduce')
     try:
      openpage(page,file)
      data=page.evaluate("""()=>({theme:document.documentElement.dataset.theme,overflow:document.documentElement.scrollWidth-innerWidth,h1:document.querySelector('h1').textContent.trim(),main:!!document.querySelector('main.page'),links:[...document.querySelectorAll('header a,main a')].map(e=>({label:e.textContent.trim(),href:e.getAttribute('href')})),themeButton:!!document.querySelector('#theme')})""")
      assert data['theme']==theme and data['overflow']<=1 and data['main'] and not data['themeButton'] and len(data['links'])>=4,data
      page.keyboard.press('Tab');assert page.evaluate("()=>document.activeElement.matches('header a')&&document.activeElement.matches(':focus-visible')")
      page.keyboard.press('Tab');assert page.evaluate("()=>document.activeElement.textContent.trim()==='На главную'&&document.activeElement.matches(':focus-visible')")
      page.keyboard.press('Enter');page.wait_for_url(base+'/');assert page.locator('h1').is_visible()
      assert not errors,errors;rows.append({'key':key,'kind':'legal','data':data})
     except Exception as e:fail.append({'key':key,'error':str(e)})
     finally:ctx.close()
    for motion in ('reduce','no-preference'):
     for file,selectors in [('index.html',['.hero .btn-primary','.hero .btn-secondary','.work-guide-actions .share-service']),('buhgalterskoe-obsluzhivanie.html',['.service-hero .btn-primary','.service-hero .btn-secondary'])]:
      key=f'{engine}-{w}-{theme}-{motion}-{file}'
      ctx,page,errors=setup(browser,w,h,theme,motion)
      try:
       openpage(page,file)
       if file=='index.html':
        page.locator('[data-pick-workflow="hr"]').click()
        selectors=selectors+(['#replay'] if motion=='no-preference' else [])
       controls=[]
       for sel in selectors:
        loc=page.locator(sel).filter(visible=True).first
        assert loc.count(),sel
        result=check(page,loc,motion)
        controls.append({'selector':sel,'states':result})
       assert not errors,errors;rows.append({'key':key,'kind':'command','controls':controls})
      except Exception as e:fail.append({'key':key,'error':str(e)})
      finally:ctx.close()
  browser.close()
finally:server.shutdown();server.server_close()
(out/'report.json').write_text(json.dumps({'engine':engine,'results':rows,'failures':fail,'scope':'legal recovery plus actual command classes; no remote submission; no physical iPhone'},ensure_ascii=False,indent=2))
assert len(rows)==24 and not fail,fail
print(f'{engine}: 8 legal + 16 actual command contexts passed')
