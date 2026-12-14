"""Browser and semantic verification for native financial candidate.
Actual scenario values are parsed from the canonical HTML, not fabricated.
"""
import os,json,re,threading,functools
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
root=Path(os.environ['SITE_ROOT']).resolve();baseline=Path(os.environ['BASELINE_ROOT']).resolve()
out=Path(os.environ['OUT']);out.mkdir(parents=True,exist_ok=True);engine=os.environ['ENGINE']
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
servers=[ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(p))) for p in (baseline,root)]
for server in servers:threading.Thread(target=server.serve_forever,daemon=True).start()
urls=[f'http://127.0.0.1:{s.server_port}' for s in servers]
def amount(s):
 s=s.replace('\u00a0',' ').replace('\u202f',' ').strip()
 assert re.fullmatch(r'[+−-]?\d[\d ]* ₽',s),s
 return int(s.replace(' ','').replace('₽','').replace('−','-'))
def facts(page):
 report=page.locator('#report')
 source={k:amount(report.locator('.papers .'+k+' b').text_content()) for k in ('act','bank','slip')}
 totals=[amount(x) for x in report.locator('.summary-print .balance b').all_text_contents()]
 assert source['act']==source['bank'] and totals==[source['bank'],source['slip'],source['bank']+source['slip']],(source,totals)
 scenarios={}
 for p in page.locator('[data-clarity-panel]').all():
  key=p.get_attribute('data-clarity-panel');balances=[amount(x) for x in p.locator('.clarity-balances dd').all_text_contents()]
  labels=p.locator('.clarity-balances dt').all_text_contents()
  events={}
  for raw in p.locator('.clarity-events strong').all_text_contents():
   day,val=raw.split(' · ',1);events[day]=events.get(day,0)+amount(val)
  assert len(labels)==len(balances)==6 and len(events)==2
  calc=[balances[0]]
  for day in labels[1:]:calc.append(calc[-1]+events.get(day,0))
  assert calc==balances,(key,calc,balances)
  assert [amount(x) for x in p.locator('.clarity-totals strong').all_text_contents()]==[min(calc),calc[-1]],key
  scenarios[key]={'balances':balances,'events':events,'summary':p.locator('.clarity-insight').text_content().strip()}
 assert len(scenarios)==3
 links=page.locator('.delivery-list a').evaluate_all("es=>es.map(e=>({href:e.getAttribute('href'),text:e.innerText}))")
 assert len(links)==5 and page.locator('#deliverables .chapter-links a[href="#max"]').count()==1
 return {'source':source,'totals':totals,'scenarios':scenarios,'links':links}
def setup(browser,url,w,h,theme,motion,js):
 ctx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=1,color_scheme=theme,reduced_motion=motion,java_script_enabled=js,is_mobile=w<500,has_touch=w<500)
 ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url+'/') else r.abort())
 page=ctx.new_page();errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('Content Security Policy' in m.text or 'integrity' in m.text.lower()) else None)
 return ctx,page,errors
def ready_image(page,im):
 # Native lazy loading is asynchronous even after scroll_into_view_if_needed.
 # Do not call decode on an image whose source selection has not started yet.
 im.scroll_into_view_if_needed()
 im.evaluate("e=>e.scrollIntoView({block:'center',inline:'nearest',behavior:'instant'})")
 try:
  page.wait_for_function("e=>e.complete&&e.naturalWidth>0&&!!e.currentSrc",arg=im.element_handle(),timeout=10000)
  im.evaluate("e=>e.decode()")
 except Exception as exc:
  state=im.evaluate("""e=>({src:e.getAttribute('src'),currentSrc:e.currentSrc,complete:e.complete,w:e.naturalWidth,loading:e.loading,rect:e.getBoundingClientRect().toJSON(),resources:performance.getEntriesByName(e.currentSrc).map(r=>({name:r.name,bytes:r.encodedBodySize,duration:r.duration}))})""")
  raise AssertionError(f'Native image failed actual load/decode: {state}; {exc}') from exc
def capture(page,selector,path,errors,notes):
 el=page.locator(selector);el.scroll_into_view_if_needed()
 for im in el.locator('img.oi-finance-native,img.oi-finance-documents').all():
  ready_image(page,im)
 assert not errors,errors
 el.screenshot(path=str(path),type='jpeg',quality=90)
 assert all('Refused to apply a stylesheet because its hash' in e and 'Content Security Policy' in e for e in errors),errors
 notes.extend(errors);errors.clear()
rows=[];fails=[]
try:
 with sync_playwright() as pw:
  browser=getattr(pw,engine).launch()
  for w,h in ((390,844),(1440,900)):
   for theme in ('light','dark'):
    for motion,js in (('reduce',True),('no-preference',True),('reduce',False)):
     key=f'{engine}-{w}-{theme}-{motion}-js{js}';contexts=[]
     try:
      observed=[];notes=[]
      for variant,url in zip(('before','candidate'),urls):
       ctx,page,errors=setup(browser,url,w,h,theme,motion,js);contexts.append(ctx)
       page.goto(url+'/index.html',wait_until='load');page.evaluate('()=>document.fonts.ready')
       f=facts(page);assert page.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1')
       if variant=='candidate':
        art=[]
        for selector,size,budget in (('.oi-finance-documents',(1280,640),95000),('.finance-orbit-art.oi-finance-native',(840,540),90000),('.delivery-art.oi-finance-native',(880,670),130000)):
         im=page.locator(selector);assert im.count()==1;ready_image(page,im)
         a=im.evaluate("""async e=>{await e.decode();let b=e.getBoundingClientRect(),r=performance.getEntriesByName(e.currentSrc)[0];return {source:e.currentSrc,w:e.naturalWidth,h:e.naturalHeight,x:b.x,right:b.right,width:b.width,height:b.height,bytes:r?.encodedBodySize??null,complete:e.complete,alt:e.alt,hidden:e.getAttribute('aria-hidden')}}""")
         assert (a['w'],a['h'])==size and a['complete'] and a['alt']=='' and a['hidden']=='true' and a['width']>80 and a['x']>=-1 and a['right']<=w+1 and a['bytes'] is not None and 0<a['bytes']<=budget,a
         art.append(a)
       else:art=[]
       if js:
        toggle=page.locator('#sortPapers')
        toggle.click();assert page.locator('#report').evaluate("e=>e.classList.contains('sorted')")
        assert page.locator('.summary-print').get_attribute('aria-hidden')=='false'
        assert '35 500' in page.locator('#sceneResult').text_content()
        for k in ('bank','slip','act'):
         b=page.locator(f'[data-report-pick="{k}"]');b.focus();b.press('Space')
         assert b.get_attribute('aria-pressed')=='true' and page.locator(f'[data-report-note="{k}"]').is_visible()
        for k in ('early','later','gap','later','gap'):
         b=page.locator(f'[data-clarity-pick="{k}"]')
         if w<500:b.tap()
         else:b.focus();b.press('Enter')
         assert b.get_attribute('aria-pressed')=='true' and page.locator(f'[data-clarity-panel="{k}"]').is_visible()
         assert page.locator('[data-clarity-panel]:visible').count()==1
       else:
        assert page.locator('[data-clarity-panel]:visible').count()==3
        assert page.locator('[data-report-note]:visible').count()==3
        assert not page.locator('#sortPapers').is_visible()
       assert facts(page)==f and not errors,errors
       if motion=='reduce' and js:
        for selector in ('#example','#cashflow','#deliverables'):capture(page,selector,out/f'{key}-{variant}-{selector[1:]}.jpg',errors,notes)
       observed.append({'facts':f,'art':art})
      assert observed[0]['facts']==observed[1]['facts']
      rows.append({'key':key,'before':observed[0],'candidate':observed[1],'capture_diagnostics':notes})
     except Exception as e:fails.append({'key':key,'error':str(e)})
     finally:
      for ctx in contexts:ctx.close()
  browser.close()
finally:
 for server in servers:server.shutdown();server.server_close()
(out/'report.json').write_text(json.dumps({'engine':engine,'results':rows,'failures':fails,'limits':['native stills, not E03/E04 or full motion','visual review and integration required','physical devices not tested']},indent=2,ensure_ascii=False))
assert len(rows)==12 and not fails,fails
