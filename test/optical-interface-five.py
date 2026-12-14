"""Current canonical optical controls, icon family, report reading planes and ambient surfaces.
Runtime errors remain separate from Playwright's screenshot-only CSP diagnostics.
"""
import json,os,threading,functools,re,io,math
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from PIL import Image
root=Path(os.environ['SITE_ROOT']).resolve();out=Path(os.environ['OUT']);out.mkdir(parents=True,exist_ok=True)
engine=os.environ['ENGINE'];assert engine in ('chromium','webkit')
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
pages=['index.html','buhgalterskoe-obsluzhivanie.html','kadrovoe-obsluzhivanie.html','upravlencheskiy-uchet.html','vosstanovlenie-ucheta.html','registraciya-ooo-ip.html','privacy.html','consent.html']
rows=[];fail=[]
def setup(browser,w,h,theme,motion='reduce'):
 ctx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=1,color_scheme=theme,reduced_motion=motion,is_mobile=w<500,has_touch=w<500)
 ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
 page=ctx.new_page();errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('Content Security Policy' in m.text or 'integrity' in m.text.lower()) else None)
 return ctx,page,errors
def openpage(page,file):
 page.goto(base+'/'+file,wait_until='load');page.evaluate('()=>document.fonts.ready')
def capture(page,path,errors,diagnostics,clip=None):
 assert not errors,errors
 page.screenshot(path=str(path),clip=clip)
 for e in errors:
  assert 'Refused to apply a stylesheet because its hash' in e and 'Content Security Policy' in e,e
 diagnostics.extend(errors);errors.clear()
def visible_icons(page):
 return page.evaluate("""()=>[...document.querySelectorAll('a svg,button svg,summary svg')].filter(e=>e.getBoundingClientRect().width>0&&e.getBoundingClientRect().height>0&&getComputedStyle(e).visibility!=='hidden'&&!!e.closest('a,button,summary').getClientRects().length).map(e=>{
 const b=e.getBoundingClientRect(),s=getComputedStyle(e),c=e.closest('a,button,summary'),v=e.viewBox.baseVal;
 const label=c.getAttribute('aria-label')||c.innerText.trim()||c.getAttribute('title')||'';
 return {control:c.id||c.className||c.getAttribute('href')||c.tagName,icon:e.id||e.getAttribute('class')||'anonymous',label,hidden:e.getAttribute('aria-hidden'),focusable:e.getAttribute('focusable'),w:b.width,h:b.height,view:[v.width,v.height],stroke:s.stroke,strokeWidth:s.strokeWidth,linecap:s.strokeLinecap,linejoin:s.strokeLinejoin,shapes:e.querySelectorAll('path,rect,circle,line,polyline,polygon,ellipse').length,micro:e.classList.contains('oi-micro'),images:e.querySelectorAll('image').length}
 })""")
def assert_icons(items):
 for i in items:
  assert i['label'] and i['hidden']=='true' and i['w']>=12 and i['h']>=12 and i['shapes']>0 and i['view'][0]>0 and i['view'][1]>0,i
  if i['micro']:assert i['view']==[36,36] and i['images']==0,i
  else:assert i['view'][0]==i['view'][1],i
def state(el):
 return el.evaluate("""e=>{let b=e.getBoundingClientRect(),s=getComputedStyle(e);return {w:b.width,h:b.height,x:b.x,right:b.right,outline:s.outlineStyle,outlineWidth:s.outlineWidth,focus:e.matches(':focus-visible'),background:s.backgroundImage,color:s.color,border:s.borderTopColor,shadow:s.boxShadow,scale:s.scale,transform:s.transform,pressed:e.getAttribute('aria-pressed'),filter:s.backdropFilter||s.webkitBackdropFilter||'none'}}""")
def check_command(page,el,motion):
 el.scroll_into_view_if_needed();a=state(el)
 assert a['w']>=44 and a['h']>=44 and a['filter']=='none',a
 el.focus();page.keyboard.press('Tab');page.keyboard.press('Shift+Tab')
 # Actual keyboard focus must return to the same control.
 assert el.evaluate("e=>document.activeElement===e&&e.matches(':focus-visible')")
 f=state(el);assert f['outline']!='none' and float(f['outlineWidth'].replace('px',''))>=2,f
 box=el.bounding_box();x=box['x']+box['width']/2;y=box['y']+box['height']/2
 page.mouse.move(x,y);page.wait_for_timeout(180);h=state(el)
 page.mouse.down();page.wait_for_timeout(120);pressed=state(el);page.mouse.up()
 # The actuation is real; CSS scale is required only when motion is allowed.
 if motion=='no-preference':assert pressed['scale'] not in ('none','1') or pressed['transform']!=h['transform'],(h,pressed)
 else:assert pressed['scale'] in ('none','1'),pressed
 return {'default':a,'focus':f,'hover':h,'press':pressed}
def report_contrast(page):
 return page.evaluate("""()=>{const l=rgb=>rgb.map(n=>n/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4).reduce((a,v,i)=>a+v*[.2126,.7152,.0722][i],0);const rgba=s=>{let v=s.match(/[\\d.]+/g).map(Number);return [v.slice(0,3),v.length>3?v[3]:1]};const ratio=(a,b)=>{let x=l(a),y=l(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};let r=document.querySelector('#report');return [...r.querySelectorAll('h3,figcaption span,.loose span,.loose small,.loose b,.balance span,.balance b,.total')].filter(e=>e.getClientRects().length&&getComputedStyle(e).visibility!=='hidden'&&e.getBoundingClientRect().width>0).map(e=>{let s=getComputedStyle(e),fg=rgba(s.color),background=null,layer=e,images=[];while(layer){const c=getComputedStyle(layer);if(c.backgroundImage!=='none')images.push(c.backgroundImage);const a=rgba(c.backgroundColor);if(a[1]===1){background=a[0];break}layer=layer.parentElement}return {text:e.textContent.trim().slice(0,100),fg:s.color,bg:background,images,ratio:background?ratio(fg[0],background):null,fontSize:parseFloat(s.fontSize),fontWeight:parseInt(s.fontWeight),opacity:s.opacity}})}""")
def surface(page,selector):
 return page.locator(selector).evaluate("""e=>{let s=getComputedStyle(e),b=e.getBoundingClientRect();return {w:b.width,h:b.height,background:s.backgroundImage,bgColor:s.backgroundColor,shadow:s.boxShadow,filter:s.backdropFilter||s.webkitBackdropFilter||'none',animation:s.animationName,transition:s.transitionProperty,pointer:s.pointerEvents,position:s.position,role:e.getAttribute('role'),tabindex:e.getAttribute('tabindex'),pseudo:[getComputedStyle(e,'::before').pointerEvents,getComputedStyle(e,'::after').pointerEvents],hit:e.contains(document.elementFromPoint(Math.max(0,Math.min(innerWidth-1,b.x+b.width/2)),Math.max(0,Math.min(innerHeight-1,b.y+b.height/2))))}}""")
try:
 with sync_playwright() as pw:
  browser=getattr(pw,engine).launch()
  for w,h in ((390,844),(1440,900)):
   for theme in ('light','dark'):
    for file in pages:
     key=f'{engine}-{w}-{theme}-{file}'
     ctx,page,errors=setup(browser,w,h,theme)
     try:
      openpage(page,file);diagnostics=[]
      assert page.evaluate('()=>document.documentElement.scrollWidth-innerWidth')<=1
      # Real full page composition; lossless at DPR1, no 32767px mobile encoder overflow.
      total=page.evaluate('()=>document.documentElement.scrollHeight')
      for y in range(0,total,6000):
       assert not errors,errors
       page.screenshot(path=str(out/f'{key}-full-{y:06d}.png'),full_page=True,clip={'x':0,'y':y,'width':w,'height':min(6000,total-y)})
       for e in errors:assert 'Refused to apply a stylesheet because its hash' in e and 'Content Security Policy' in e,e
       diagnostics.extend(errors);errors.clear()
      icons=visible_icons(page);assert_icons(icons)
      # Theme button is a real command on all pages.
      button=page.locator('#theme')
      command=check_command(page,button,'reduce')
      page.wait_for_function("(t)=>document.documentElement.dataset.theme!==t",arg=theme)
      assert button.get_attribute('aria-pressed')==str(theme=='light').lower()
      assert_icons(visible_icons(page))
      button.click();page.wait_for_function("(t)=>document.documentElement.dataset.theme===t",arg=theme)
      report=None;ambient=None;display=None;states=[]
      if file=='index.html':
       if w==390:
        menu=page.locator('#menu');menu.tap();assert menu.get_attribute('aria-expanded')=='true';assert_icons(visible_icons(page));page.keyboard.press('Escape');assert menu.get_attribute('aria-expanded')=='false'
       for selector,value in [('data-pick-workflow','hr'),('data-report-pick','bank'),('data-clarity-pick','early')]:
        el=page.locator(f'[{selector}="{value}"]');el.scroll_into_view_if_needed()
        assert state(el)['h']>=44
        if w==390:el.tap()
        else:el.click()
        assert el.get_attribute('aria-pressed')=='true'
        states.append({'selector':selector,'value':value,'state':state(el)})
       # Inspect actual report before/after real sort, no invented data.
       report=[];rep=page.locator('#report');rep.scroll_into_view_if_needed()
       for action in ('before','after'):
        if action=='after':page.locator('#sortPapers').click();page.wait_for_timeout(350)
        vals=report_contrast(page);assert vals,vals
        for v in vals:
         assert v['ratio'] is not None and not v['images'],v
         assert v['ratio']>= (3 if v['fontSize']>=24 or (v['fontSize']>=18.67 and v['fontWeight']>=700) else 4.5),v
        report.append({'phase':action,'contrast':vals})
        page.locator('#report').scroll_into_view_if_needed()
        b=rep.bounding_box()
        # Clip viewport rather than injecting animation styles.
        if b and b['y']>=0 and b['y']+b['height']<=h: capture(page,out/f'{key}-report-{action}.png',errors,diagnostics,clip=b)
        else:capture(page,out/f'{key}-report-{action}.png',errors,diagnostics)
       panel=page.locator('.formats-spread .format-specific');panel.scroll_into_view_if_needed()
       ambient=surface(page,'.formats-spread .format-specific')
       assert ambient['filter']=='none' and ambient['animation']=='none' and ambient['tabindex'] is None and ambient['role'] is None,ambient
       assert ambient['shadow']!='none',ambient
       panel.locator('a,button').first.scroll_into_view_if_needed()
       assert panel.locator('a,button').first.evaluate("e=>{const b=e.getBoundingClientRect(),hit=document.elementFromPoint(b.x+b.width/2,b.y+b.height/2);return e.contains(hit)}")
       capture(page,out/f'{key}-ambient.png',errors,diagnostics)
       page.locator('.hero [data-consult]').first.click()
       assert page.locator('#consultDialog').is_visible()
       assert_icons(visible_icons(page))
       page.locator('#closeDialog').click();assert not page.locator('#consultDialog').is_visible()
      elif file not in ('privacy.html','consent.html'):
       art=page.locator('.object-stage picture img');assert art.evaluate("async e=>{await e.decode();return e.complete&&e.naturalWidth>0}")
       page.locator('.object-stage').scroll_into_view_if_needed()
       display=surface(page,'.object-stage')
       assert display['w']>100 and display['h']>100 and display['shadow']!='none',display
       capture(page,out/f'{key}-display.png',errors,diagnostics)
      assert not errors,errors
      rows.append({'key':key,'file':file,'width':w,'theme':theme,'height':total,'icons':icons,'command':command,'report':report,'ambient':ambient,'display':display,'states':states,'capture_diagnostics':diagnostics})
     except Exception as e:fail.append({'key':key,'error':str(e)})
     finally:ctx.close()
    # Full-motion controls sampled separately; preserve reduced-motion results above.
    key=f'{engine}-{w}-{theme}-motion'
    ctx,page,errors=setup(browser,w,h,theme,'no-preference')
    try:
     openpage(page,'index.html')
     command=check_command(page,page.locator('#theme'),'no-preference')
     page.wait_for_function("(t)=>document.documentElement.dataset.theme!==t",arg=theme)
     assert not errors,errors
     rows.append({'key':key,'motion_command':command})
    except Exception as e:fail.append({'key':key,'error':str(e)})
    finally:ctx.close()
  browser.close()
finally:server.shutdown();server.server_close()
(out/'report.json').write_text(json.dumps({'engine':engine,'results':rows,'failures':fail,'limitations':['synthetic engines, not physical iPhone','full-page images require visual review','only actual current optical surfaces, not final scene replacement','screenshot-only WebKit diagnostics retained']},ensure_ascii=False,indent=2))
assert len(rows)==36 and not fail,fail
print(f'{engine}: 32 pages and 4 motion contexts passed')
