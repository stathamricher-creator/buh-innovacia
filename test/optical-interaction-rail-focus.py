"""G05: current UI state and genuine mouse/touch activation; no external actions."""
import os,json,threading,functools
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
root=Path(os.environ['SITE_ROOT']).resolve();out=Path(os.environ['OUT']);out.mkdir(parents=True,exist_ok=True)
engine=os.environ['ENGINE']
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
rows=[];fail=[]
def inspect(el):
 return el.evaluate("""e=>{let s=getComputedStyle(e),b=e.getBoundingClientRect();return {w:b.width,h:b.height,background:s.backgroundColor,backgroundImage:s.backgroundImage,color:s.color,shadow:s.boxShadow,outline:s.outlineStyle,outlineWidth:s.outlineWidth,cursor:s.cursor,opacity:s.opacity,scale:s.scale,pressed:e.hasAttribute('data-oi-pressed'),current:e.getAttribute('aria-pressed'),disabled:e.disabled??null}}""")
def activate(page,el,mobile):
 if mobile:el.tap()
 else:el.click()
def state(page,el,mobile):
 if not mobile:page.mouse.move(1,1)
 el.scroll_into_view_if_needed();el.evaluate("e=>e.scrollIntoView({block:'center',inline:'nearest',behavior:'instant'})");page.wait_for_timeout(350)
 initial=inspect(el);assert initial['h']>=44 and initial['w']>=44,initial
 hover=None
 if not mobile:
  el.hover();page.wait_for_timeout(320);hover=inspect(el)
  assert any(hover[k]!=initial[k] for k in ('background','backgroundImage','color','shadow')), (initial,hover)
  page.mouse.move(1,1)
 el.focus();page.keyboard.press('Tab');page.keyboard.press('Shift+Tab')
 page.wait_for_timeout(120)
 focus=inspect(el)
 assert el.evaluate("e=>document.activeElement===e&&e.matches(':focus-visible')") and focus['outline']=='solid' and float(focus['outlineWidth'].replace('px',''))>=2,focus
 hit=el.evaluate("e=>{let b=e.getBoundingClientRect(),x=b.x+b.width/2,y=b.y+b.height/2;return {hit:e.contains(document.elementFromPoint(x,y)),x,y,viewport:[innerWidth,innerHeight],scrollY:scrollY,stack:document.elementsFromPoint(x,y).slice(0,6).map(n=>({tag:n.tagName,id:n.id,cls:n.className?.baseVal??n.className}))}}")
 assert hit['hit'],hit
 el.evaluate("""e=>{window.__events=[];let rec=v=>{if(v.type==='pointerdown'&&!e.contains(v.target))return;window.__events.push({type:v.type,trusted:v.isTrusted,kind:v.pointerType,pressed:e.hasAttribute('data-oi-pressed'),shadow:getComputedStyle(e).boxShadow})};window.addEventListener('pointerdown',rec);window.addEventListener('pointerup',rec);window.__clear=()=>{window.removeEventListener('pointerdown',rec);window.removeEventListener('pointerup',rec)}}""")
 activate(page,el,mobile)
 events=page.evaluate("()=>{window.__clear();return window.__events}")
 down=[x for x in events if x['type']=='pointerdown'];up=[x for x in events if x['type']=='pointerup']
 assert len(down)==len(up)==1 and down[0]['trusted'] and up[0]['trusted'] and down[0]['kind']==('touch' if mobile else 'mouse') and down[0]['pressed'] and not up[0]['pressed'],events
 assert not page.locator('[data-oi-pressed]').count()
 return {'initial':initial,'hover':hover,'focus':focus,'events':events,'after':inspect(el)}
try:
 with sync_playwright() as pw:
  browser=getattr(pw,engine).launch()
  for w,h in ((390,844),(1440,900)):
   mobile=w<500
   for theme in ('light','dark'):
    for motion in ('reduce','no-preference'):
     key=f'{engine}-{w}-{theme}-{motion}'
     ctx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=1,color_scheme=theme,reduced_motion=motion,is_mobile=mobile,has_touch=mobile)
     ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
     page=ctx.new_page();errors=[]
     page.on('pageerror',lambda e:errors.append(str(e)))
     page.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('Content Security Policy' in m.text or 'integrity' in m.text.lower()) else None)
     try:
      page.goto(base+'/index.html',wait_until='load');page.evaluate('()=>document.fonts.ready')
      data={}
      for selector in ('[data-pick-workflow="hr"]','[data-clarity-pick="early"]'):
       el=page.locator(selector);assert el.get_attribute('aria-pressed')=='false'
       try:data[selector]=state(page,el,mobile)
       except Exception as e:raise AssertionError(f'{selector}: {e}') from e
       assert el.get_attribute('aria-pressed')=='true'
      el=page.locator('.anatomy-options [data-report-pick="bank"]')
      assert el.count(),'no anatomy option'
      try:data['anatomy']=state(page,el,mobile)
      except Exception as e:raise AssertionError(f'anatomy: {e}') from e
      assert el.get_attribute('aria-pressed')=='true'
      el=page.locator('#theme')
      try:data['theme']=state(page,el,mobile)
      except Exception as e:raise AssertionError(f'theme: {e}') from e
      page.wait_for_function("(t)=>document.documentElement.dataset.theme!==t",arg=theme)
      page.locator('.hero [data-consult]').first.click()
      dialog=page.locator('#consultDialog');assert dialog.is_visible() and dialog.evaluate('e=>e.open'), 'consult dialog not open'
      prep=dialog.locator('#consultMessage');summary=prep.locator('summary')
      assert summary.is_visible(), 'consult draft disclosure not visible'
      if not prep.evaluate('e=>e.open'):activate(page,summary,mobile)
      assert prep.evaluate('e=>e.open'), 'consult draft disclosure did not open'
      draft=prep.locator('#consultDraft');assert draft.is_visible() and draft.input_value().strip(), 'consult draft missing or empty'
      draft.focus();page.keyboard.press('Tab');page.keyboard.press('Shift+Tab')
      f=inspect(draft);assert draft.evaluate("e=>e.matches(':focus-visible')") and f['outline']=='solid' and float(f['outlineWidth'].replace('px',''))>=2,f
      page.keyboard.press('Escape')
      assert not draft.is_visible(),'consult draft failed to close'
      fixture=page.locator('.hero .btn-primary')
      disabled=fixture.evaluate("""e=>{const b=document.createElement('button');b.className='btn btn-primary';b.textContent='Disabled state';b.disabled=true;e.parentElement.append(b);let s=getComputedStyle(b);let r={disabled:b.disabled,background:s.backgroundColor,color:s.color,cursor:s.cursor,opacity:s.opacity};b.remove();return r}""")
      assert disabled['disabled'] and disabled['cursor']=='not-allowed' and disabled['opacity']=='1',disabled
      assert not errors,errors
      rows.append({'key':key,'states':data,'field_focus':f,'disabled_fixture':disabled})
     except Exception as e:fail.append({'key':key,'error':str(e)})
     finally:ctx.close()
  browser.close()
finally:server.shutdown();server.server_close()
(out/'report.json').write_text(json.dumps({'engine':engine,'results':rows,'failures':fail,'limits':['disabled fixture checks CSS, not product form lifecycle','actual browser touch emulation, no physical iPhone','no form submission']},indent=2,ensure_ascii=False))
assert len(rows)==8 and not fail,fail
print(f'{engine}: 8 state contexts')
