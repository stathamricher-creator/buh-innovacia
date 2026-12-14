"""F01 actual trusted pointer press, keyboard focus, touch activation and cleanup.
No external navigation, no submitted lead, no synthetic claim about physical iPhone.
"""
import json,os,threading,functools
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
def check(page,el,motion,mobile):
 el.scroll_into_view_if_needed();el.evaluate("e=>e.scrollIntoView({block:'center',inline:'nearest',behavior:'instant'})");page.wait_for_timeout(250)
 initial=el.evaluate("""e=>{let b=e.getBoundingClientRect(),s=getComputedStyle(e);return {w:b.width,h:b.height,shadow:s.boxShadow,filter:s.backdropFilter||s.webkitBackdropFilter||'none'}}""")
 assert initial['w']>=44 and initial['h']>=44 and initial['filter']=='none',initial
 el.focus();page.keyboard.press('Tab');page.keyboard.press('Shift+Tab')
 focus=el.evaluate("""e=>{let s=getComputedStyle(e);let b=e.getBoundingClientRect();return {focused:document.activeElement===e&&e.matches(':focus-visible'),outline:s.outlineStyle,width:s.outlineWidth,hit:e.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2))}}""")
 assert focus['focused'] and focus['outline']!='none' and float(focus['width'].replace('px',''))>=2,focus
 # Keyboard focus already makes the real control visible. Do not start a
 # competing programmatic scroll while the mobile browser settles focus.
 assert focus['hit'],focus
 hit=el.evaluate("""e=>{let b=e.getBoundingClientRect(),x=b.x+b.width/2,y=b.y+b.height/2;return {x,y,hit:e.contains(document.elementFromPoint(x,y)),stack:document.elementsFromPoint(x,y).slice(0,6).map(n=>({tag:n.tagName,id:n.id,cls:n.className?.baseVal??n.className})),scrollY:scrollY,viewport:[innerWidth,innerHeight]}}""")
 assert hit['hit'],hit
 # Observe actual trusted events after application's capture listeners.
 # Suppress only the click on this single tested element, never the pointer lifecycle.
 el.evaluate("""e=>{window.__oiPressSamples=[];const record=event=>{
  if(!e.contains(event.target)&&event.type==='pointerdown')return;
  const s=getComputedStyle(e);window.__oiPressSamples.push({type:event.type,kind:event.pointerType,trusted:event.isTrusted,pressed:e.hasAttribute('data-oi-pressed'),shadow:s.boxShadow,scale:s.scale});
 };
 const stop=event=>{if(e.contains(event.target)){event.preventDefault();event.stopImmediatePropagation()}};
 for(const n of ['pointerdown','pointerup','pointercancel'])window.addEventListener(n,record);
 window.addEventListener('click',stop,true);
 window.__oiPressDispose=()=>{for(const n of ['pointerdown','pointerup','pointercancel'])window.removeEventListener(n,record);window.removeEventListener('click',stop,true)}
 }""")
 b=el.bounding_box();x=b['x']+b['width']/2;y=b['y']+b['height']/2
 if mobile:page.touchscreen.tap(x,y)
 else:
  page.mouse.move(x,y);page.mouse.down();page.wait_for_timeout(140)
  held=el.evaluate("e=>({pressed:e.hasAttribute('data-oi-pressed'),scale:getComputedStyle(e).scale})")
  assert held['pressed'] and (held['scale'] not in ('none','1') if motion=='no-preference' else held['scale'] in ('none','1')),held
  page.mouse.up()
 data=page.evaluate("()=>{window.__oiPressDispose();return window.__oiPressSamples}")
 down=[v for v in data if v['type']=='pointerdown'];up=[v for v in data if v['type']=='pointerup']
 assert len(down)==1 and len(up)==1 and down[0]['trusted'] and up[0]['trusted'] and down[0]['kind']==('touch' if mobile else 'mouse'),data
 assert down[0]['pressed'] and 'inset' in down[0]['shadow'] and down[0]['shadow']!=initial['shadow'] and not up[0]['pressed'],data
 assert not page.locator('[data-oi-pressed]').count()
 return {'initial':initial,'focus':focus,'hit_before_pointer':hit,'events':data}
try:
 with sync_playwright() as pw:
  browser=getattr(pw,engine).launch()
  for w,h in ((390,844),):
   for theme in ('light','dark'):
    for motion in ('no-preference',):
     for file,selectors in [('buhgalterskoe-obsluzhivanie.html',['.service-hero .btn-primary','.service-hero .btn-secondary'])]:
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
        try:result=check(page,loc,motion,w==390)
        except Exception as e:raise AssertionError(f'{sel}: {e}') from e
        controls.append({'selector':sel,'states':result})
       # Prove real activation not suppressed by the temporary observation hook.
       if file=='index.html':
        button=page.locator('#theme');button.scroll_into_view_if_needed()
        if w==390:button.tap()
        else:button.click()
        page.wait_for_function("(t)=>document.documentElement.dataset.theme!==t",arg=theme)
        assert not page.locator('[data-oi-pressed]').count()
       assert not errors,errors
       rows.append({'key':key,'controls':controls})
      except Exception as e:fail.append({'key':key,'error':str(e)})
      finally:ctx.close()
  browser.close()
finally:server.shutdown();server.server_close()
(out/'report.json').write_text(json.dumps({'engine':engine,'results':rows,'failures':fail,'scope':'trusted mouse/touch pointer events, keyboard focus, real theme activation; physical iPhone and later final controls separate'},indent=2,ensure_ascii=False))
assert len(rows)==2 and not fail,fail
print(f'{engine}: 2 missing mobile command contexts pass')
