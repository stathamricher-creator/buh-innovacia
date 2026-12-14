"""E04 real route navigation; no synthetic click or forced DOM state."""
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
keys=['request','documents','analysis','decision','support'];rows=[];fails=[]
smoke=os.environ.get('ROUTE_SMOKE')=='1'
try:
 with sync_playwright() as pw:
  browser=getattr(pw,engine).launch()
  for w,h in ((320,740),(390,844),(1440,900)):
   for theme in ('light','dark'):
    for motion,js in (('reduce',True),('no-preference',True),('reduce',False)):
     key=f'{engine}-{w}-{theme}-{motion}-js{js}'
     if smoke and (w,theme,motion,js) not in ((320,'light','reduce',True),(390,'light','reduce',True),(1440,'dark','reduce',True)):continue
     ctx=browser.new_context(viewport={'width':w,'height':h},color_scheme=theme,reduced_motion=motion,java_script_enabled=js,is_mobile=w<500,has_touch=w<500)
     ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
     page=ctx.new_page();page.bring_to_front();errors=[];notes=[]
     page.on('pageerror',lambda e:errors.append(str(e)))
     page.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('Content Security Policy' in m.text or 'integrity' in m.text.lower()) else None)
     phase='navigation';k=None
     try:
      page.goto(base+'/index.html#advantages',wait_until='load');page.evaluate('()=>document.fonts.ready')
      route=page.locator('#advantages');nav=route.locator('.oi-route-nav');stages=route.locator('.oi-route-stages li')
      assert nav.locator('a').count()==stages.count()==5 and not route.locator('.conduit,.process-steps').count()
      assert stages.evaluate_all("es=>es.map(e=>e.id)")==['route-'+k for k in keys]
      assert all(e.is_visible() for e in stages.all())
      assert page.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1')
      img=route.locator('.oi-route-figure img');img.scroll_into_view_if_needed()
      page.wait_for_function("e=>e.complete&&e.naturalWidth===640",arg=img.element_handle(),timeout=10000)
      img.evaluate('e=>e.decode()')
      assert img.evaluate("e=>e.naturalHeight===320&&e.alt===''&&e.currentSrc.includes('6e965e3c9320')")
      records=[]
      # Both themes deliberately retain a dark process stage. Check actual resolved rail colours, not root theme tokens.
      colors=nav.evaluate("""e=>{const rgb=v=>v.match(/\\d+(?:\\.\\d+)?/g).slice(0,3).map(Number);const lum=v=>rgb(v).map(x=>{x/=255;return x<=.04045?x/12.92:((x+.055)/1.055)**2.4}).reduce((a,x,i)=>a+x*[.2126,.7152,.0722][i],0);const ratio=(a,b)=>{let x=lum(a),y=lum(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};let bg=getComputedStyle(e).backgroundColor;return [...e.querySelectorAll('a')].map(a=>{let s=getComputedStyle(a),own=s.backgroundColor;return {foreground:s.color,background:own==='rgba(0, 0, 0, 0)'?bg:own,ratio:ratio(s.color,own==='rgba(0, 0, 0, 0)'?bg:own)}})}""")
      assert all(c['ratio']>=4.5 for c in colors),colors
      for k in keys:
       a=nav.locator(f'a[href="#route-{k}"]');box=a.bounding_box()
       assert box['width']>=44 and box['height']>=44,box
       if w<500:a.tap()
       else:a.focus();a.press('Enter')
       phase='native fragment';page.wait_for_function("(k)=>location.hash==='#route-'+k",arg=k,timeout=5000)
       target=route.locator('#route-'+k)
       phase='target geometry';page.wait_for_function("""e=>{let b=e.getBoundingClientRect();return b.top>=0&&b.top<innerHeight*.5}""",arg=target.element_handle(),timeout=5000)
       if js:
        phase='reading progress';page.wait_for_function("(k)=>document.querySelector('.oi-route-nav a[aria-current=step]')?.hash==='#route-'+k",arg=k,timeout=5000)
        assert nav.locator('[aria-current=step]').count()==1
       else:assert nav.locator('[aria-current]').count()==0
       records.append({'stage':k,'target':target.bounding_box(),'control':box,'current':a.get_attribute('aria-current')})
      assert not errors,errors
      if js and motion=='reduce' and w in (390,1440):
       phase='capture first anchor'
       first=nav.locator('a[href="#route-request"]')
       if w<500:first.tap()
       else:first.focus();first.press('Enter')
       page.wait_for_function("()=>location.hash==='#route-request'&&document.querySelector('.oi-route-nav [aria-current=step]')?.hash==='#route-request'",timeout=5000)
       page.wait_for_function("e=>{let b=e.getBoundingClientRect();return b.top>=0&&b.top<innerHeight*.5}",arg=stages.first.element_handle(),timeout=5000)
       page.screenshot(path=str(out/f'{key}.png'))
       assert all('Refused to apply a stylesheet because its hash' in e and 'Content Security Policy' in e for e in errors),errors
       notes.extend(errors);errors.clear()
      rows.append({'key':key,'records':records,'rail_contrast':colors,'capture_diagnostics':notes})
     except Exception as e:
      state=page.evaluate("""()=>({hash:location.hash,visibility:document.visibilityState,scroll:scrollY,rootPadding:getComputedStyle(document.documentElement).scrollPaddingTop,stages:[...document.querySelectorAll('.oi-route-stages li')].map(e=>({id:e.id,top:e.getBoundingClientRect().top,margin:getComputedStyle(e).scrollMarginTop})),current:document.querySelector('.oi-route-nav [aria-current]')?.hash??null})""")
      fails.append({'key':key,'stage':k,'phase':phase,'state':state,'error':str(e)})
     finally:ctx.close()
  browser.close()
finally:server.shutdown();server.server_close()
(out/'report.json').write_text(json.dumps({'engine':engine,'results':rows,'failures':fails,'limits':['browser touch emulation only','native still; final full scene audit separate']},ensure_ascii=False,indent=2))
assert len(rows)==(3 if smoke else 18) and not fails,fails
