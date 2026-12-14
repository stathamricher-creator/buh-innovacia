"""Release UX package: genuine navigation, dialog focus, responsive reflow and OS visibility.
No production submissions, no forced DOM states, no claim of physical phone testing.
"""
import os,json,threading,functools,subprocess,re,time
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
root=Path.cwd();out=Path(os.environ['OUT']);out.mkdir(parents=True,exist_ok=True)
engine=os.environ['ENGINE']
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
pages=['index.html','buhgalterskoe-obsluzhivanie.html','kadrovoe-obsluzhivanie.html','upravlencheskiy-uchet.html','vosstanovlenie-ucheta.html','registraciya-ooo-ip.html','privacy.html','consent.html']
rows=[];fail=[];life=[];life_fail=[]
def activate(el,mobile):
 if mobile:el.tap()
 else:el.focus();el.press('Enter')
def focus(el):return el.evaluate("e=>document.activeElement===e")
def contexts(browser,w,h,theme,js,motion):
 ctx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=3 if w<500 else 1,color_scheme=theme,reduced_motion=motion,java_script_enabled=js,is_mobile=w<500,has_touch=w<500)
 ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
 page=ctx.new_page();page.bring_to_front();errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('Content Security Policy' in m.text or 'integrity' in m.text.lower()) else None)
 return ctx,page,errors
def reflow(page):
 return page.evaluate("""()=>({width:innerWidth,overflow:document.documentElement.scrollWidth-innerWidth,viewport:document.querySelector('meta[name=viewport]').content,links:[...document.querySelectorAll('a[href]')].filter(a=>a.origin===location.origin).length,heading:document.querySelector('h1')?.textContent?.trim()})""")
try:
 with sync_playwright() as pw:
  # First perform conventional UX checks. Use the same binaries for the real-window checks below.
  browser=getattr(pw,engine).launch()
  for w,h in ((320,740),(390,844),(1440,900)):
   mobile=w<500
   for theme in ('light','dark'):
    for js,motion in ((True,'reduce'),(True,'no-preference'),(False,'reduce')):
     key=f'{engine}-{w}-{theme}-{motion}-js{js}'
     ctx,page,errors=contexts(browser,w,h,theme,js,motion)
     phase='load'
     try:
      page.goto(base+'/index.html',wait_until='load');page.evaluate('()=>document.fonts.ready')
      d=reflow(page);assert d['overflow']<=1 and d['heading'] and 'viewport-fit=cover' in d['viewport'] and 'user-scalable=no' not in d['viewport'] and 'maximum-scale=1' not in d['viewport'],d
      if js:
       phase='menu and focus'
       if mobile:
        menu=page.locator('#menu');activate(menu,True)
        pop=page.locator('#menuPop');assert pop.is_visible() and menu.get_attribute('aria-expanded')=='true' and focus(pop.locator('a').first)
        page.keyboard.press('Escape');assert not pop.is_visible() and focus(menu)
        activate(menu,True);activate(pop.locator('a[href="#services"]'),True)
        page.wait_for_function("()=>location.hash==='#services'")
        assert not pop.is_visible() and not page.locator('#top').evaluate('e=>e.inert')
       else:
        nav=page.locator('.topbar .nav a[href="#services"]');nav.focus()
        page.keyboard.press('Tab');page.keyboard.press('Shift+Tab')
        assert focus(nav) and nav.evaluate("e=>e.matches(':focus-visible')")
        nav.press('Enter');page.wait_for_function("()=>location.hash==='#services'")
       phase='consultation'
       trigger=page.locator('.hero [data-consult]').first
       activate(trigger,mobile);dialog=page.locator('#consultDialog')
       assert dialog.evaluate('e=>e.open') and not page.locator('#leadForm').is_visible()
       assert dialog.locator('a.max-public').get_attribute('href')=='https://max.ru/id2311366770_biz'
       assert dialog.locator('button[data-copy]').count()>=1
       for keypress in ('Tab','Shift+Tab'):
        visited=set()
        for _ in range(8):
         page.keyboard.press(keypress)
         focused=page.evaluate("()=>({tag:document.activeElement?.tagName,id:document.activeElement?.id,inside:document.querySelector('#consultDialog').contains(document.activeElement)})")
         assert focused['inside'],focused
         visited.add((focused['tag'],focused['id']))
        assert len(visited)>=2,visited
       page.keyboard.press('Escape');assert not dialog.evaluate('e=>e.open')
       page.wait_for_function("e=>document.activeElement===e",arg=trigger.element_handle(),timeout=5000)
       phase='quiz and native disclosure'
       # The service questionnaire is local: choose options, go back, then continue.
       start=page.locator('#startQuiz')
       if start.count() and start.is_visible():activate(start,mobile)
       question=page.locator('#questions')
       if question.is_visible():
        nextb=page.locator('#quizNext');first=question.locator('.options label').first
        assert first.count()
        activate(first,mobile) if mobile else first.click()
        activate(nextb,mobile)
        back=page.locator('#quizBack')
        if back.is_visible() and back.is_enabled():activate(back,mobile)
       summary=page.locator('#analysisLens summary');activate(summary,mobile)
       assert page.locator('#analysisLens').evaluate('e=>e.open');activate(summary,mobile)
       assert not page.locator('#analysisLens').evaluate('e=>e.open')
      else:
       assert not page.locator('#menu').is_visible() and not page.locator('#theme').is_visible()
       assert page.locator('[data-clarity-panel]:visible').count()==3
       assert page.locator('[data-report-note]:visible').count()==3
       activate(page.locator('#analysisLens summary'),mobile);assert page.locator('#analysisLens').evaluate('e=>e.open')
      phase='actual service links and browser history'
      link_records=[]
      for file in pages[1:6]:
       a=page.locator('.delivery-list a[href="./'+file+'"]');assert a.count()==1
       activate(a,mobile);page.wait_for_url('**/'+file)
       state=reflow(page);assert state['overflow']<=1 and state['heading'],state
       assert page.locator('.service-hero .actions a').count()>0
       page.go_back(wait_until='load');page.wait_for_url('**/index.html*')
       assert reflow(page)['overflow']<=1
       link_records.append({'page':file,'heading':state['heading']})
      phase='legal and narrow reflow'
      for file in pages[-2:]:
       page.goto(base+'/'+file,wait_until='load');state=reflow(page)
       assert state['overflow']<=1 and state['heading'],state
      page.goto(base+'/index.html',wait_until='load')
      # Actual narrower viewport is a reflow proxy; do not label it physical pinch/zoom.
      if not mobile:
       page.set_viewport_size({'width':720,'height':900})
       assert reflow(page)['overflow']<=1
       page.set_viewport_size({'width':320,'height':740})
       assert reflow(page)['overflow']<=1
      assert not errors,errors
      if js and motion=='reduce':
       page.screenshot(path=str(out/f'{key}.png'))
       assert all('Refused to apply a stylesheet because its hash' in e and 'Content Security Policy' in e for e in errors),errors
      rows.append({'key':key,'links':link_records,'viewport':d,'capture_diagnostics':errors,'reflow_proxy':not mobile})
     except Exception as e:fail.append({'key':key,'phase':phase,'error':str(e)})
     finally:ctx.close()
  browser.close()
  # Real GUI windows under Xvfb + a window manager. Minimise the browser window,
  # observe actual visibility events, restore it. Never set document.hidden.
  launch={'headless':False}
  if engine=='chromium':
   launch['ignore_default_args']=['--disable-backgrounding-occluded-windows','--disable-renderer-backgrounding','--disable-background-timer-throttling']
  browser=getattr(pw,engine).launch(**launch)
  for theme in ('light','dark'):
   ctx,page,errors=contexts(browser,1440,900,theme,True,'no-preference')
   phase='visible'
   try:
    page.goto(base+'/index.html',wait_until='load')
    page.locator('#replay').wait_for(state='visible',timeout=15000)
    page.bring_to_front()
    page.evaluate("""()=>{window.__visibilityEvidence=[];document.addEventListener('visibilitychange',()=>window.__visibilityEvidence.push({state:document.visibilityState,hidden:document.hidden,at:performance.now()}))}""")
    # Actual financial interaction before leaving the window.
    toggle=page.locator('#sortPapers');toggle.click()
    assert page.locator('#report').evaluate("e=>e.classList.contains('sorted')")
    phase='minimise real browser window'
    other=ctx.new_page();other.goto(base+'/index.html#max',wait_until='load');other.bring_to_front()
    page.wait_for_timeout(300)
    method='real-tab-switch'
    if page.evaluate('()=>document.visibilityState')!='hidden':
     page.bring_to_front();page.wait_for_timeout(300)
     wid=subprocess.check_output(['xdotool','getactivewindow'],text=True).strip()
     title=subprocess.check_output(['xdotool','getwindowname',wid],text=True).strip()
     assert title and re.search(r'бух|chrom|webkit|mini',title,re.I),title
     subprocess.run(['xdotool','windowminimize',wid],check=True)
     method='os-minimize'
    else:wid=None
    try:page.wait_for_function("()=>document.hidden&&document.visibilityState==='hidden'",polling=100,timeout=5000)
    except Exception as e:raise AssertionError('Actual OS visibility not reproduced; no hidden-state acceptance: '+str(e)) from e
    before=page.evaluate("""()=>({events:window.__visibilityEvidence.slice(),running:document.querySelectorAll('#scene video').length?[...document.querySelectorAll('#scene video')].filter(v=>!v.paused).length:0,active:document.querySelector('#report').getAnimations({subtree:true}).filter(a=>a.playState==='running').length,sorted:document.querySelector('#report').classList.contains('sorted')})""")
    assert before['sorted'] and before['running']==0 and before['active']==0 and any(e['hidden'] for e in before['events']),before
    phase='restore'
    if wid:
     subprocess.run(['xdotool','windowmap',wid],check=True)
     subprocess.run(['xdotool','windowactivate','--sync',wid],check=True,timeout=10)
    page.bring_to_front();page.wait_for_function("()=>!document.hidden&&document.visibilityState==='visible'",polling=100,timeout=5000)
    other.close()
    assert page.locator('#report').evaluate("e=>e.classList.contains('sorted')")
    events=page.evaluate('()=>window.__visibilityEvidence');assert events[-1]['state']=='visible'
    page.emulate_media(reduced_motion='reduce')
    page.wait_for_function("()=>document.querySelectorAll('#report').length===1&&document.querySelector('#report').getAnimations({subtree:true}).every(a=>a.playState!=='running')",timeout=5000)
    assert not errors,errors
    life.append({'theme':theme,'method':method,'before':before,'events':events})
   except Exception as e:life_fail.append({'theme':theme,'phase':phase,'error':str(e)})
   finally:ctx.close()
  browser.close()
finally:server.shutdown();server.server_close()
(out/'report.json').write_text(json.dumps({'engine':engine,'results':rows,'failures':fail,'visibility':life,'visibility_failures':life_fail,'limitations':['viewport reflow proxy not native pinch/zoom; no physical iPhone or screen reader','lead form intentionally disabled on static site, deployment smoke covers server form separately','existing hero lifecycle only; rerun final native scene']},indent=2,ensure_ascii=False))
assert len(rows)==18 and not fail,fail
assert len(life)==2 and not life_fail,life_fail
