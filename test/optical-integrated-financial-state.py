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
rows=[];fails=[]
try:
 with sync_playwright() as pw:
  browser=getattr(pw,engine).launch()
  for w,h in ((320,740),(390,844),(1440,900)):
   for theme in ('light','dark'):
    for motion,js in (('reduce',True),('no-preference',True),('reduce',False)):
     key=f'{engine}-{w}-{theme}-{motion}-js{js}';contexts=[]
     try:
      base_ctx,base_page,base_errors=setup(browser,urls[0],w,h,theme,motion,False);contexts.append(base_ctx)
      base_page.goto(urls[0]+'/index.html',wait_until='load')
      expected=facts(base_page);assert not base_errors,base_errors
      ctx,page,errors=setup(browser,urls[1],w,h,theme,motion,js);contexts.append(ctx);page.bring_to_front()
      page.goto(urls[1]+'/index.html',wait_until='load');page.evaluate('()=>document.fonts.ready')
      assert facts(page)==expected and page.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1')
      def activate(el):
       if w<500:el.tap()
       else:el.focus();el.press('Enter')
      lens=page.locator('#analysisLens');summary=lens.locator('summary')
      activate(summary);assert lens.evaluate('e=>e.open')
      assert page.locator('.oi-route-stages li').count()==5
      count=0
      if js:
       toggle=page.locator('#sortPapers')
       for i in range(6):
        activate(toggle);state=i%2==0
        assert page.locator('#report').evaluate("e=>e.classList.contains('sorted')")==state
        assert page.locator('.summary-print').get_attribute('aria-hidden')==str(not state).lower()
        assert ('35 500' if state else '48 000') in page.locator('#sceneResult').text_content()
        count+=1
       for k in ('bank','slip','act','bank','act'):
        b=page.locator(f'[data-report-pick="{k}"]');activate(b)
        assert b.get_attribute('aria-pressed')=='true' and page.locator(f'[data-report-note="{k}"]').is_visible()
        assert page.locator('[data-report-note]:visible').count()==1
        count+=1
       for k in ('early','later','gap','later','early','gap'):
        b=page.locator(f'[data-clarity-pick="{k}"]');activate(b)
        assert b.get_attribute('aria-pressed')=='true' and page.locator(f'[data-clarity-panel="{k}"]').is_visible()
        assert page.locator('[data-clarity-panel]:visible').count()==1
        count+=1
       other=ctx.new_page();other.bring_to_front()
       hidden=page.evaluate('()=>document.visibilityState')
       page.bring_to_front();other.close()
       page.wait_for_function("()=>document.visibilityState==='visible'",timeout=5000)
       page.wait_for_timeout(900)
       assert page.locator('[data-clarity-pick="gap"]').get_attribute('aria-pressed')=='true'
       assert page.locator('[data-report-pick="act"]').get_attribute('aria-pressed')=='true'
      else:
       hidden='no-js'
       assert page.locator('[data-clarity-panel]:visible').count()==3
       assert page.locator('[data-report-note]:visible').count()==3
       assert not page.locator('#sortPapers').is_visible()
      assert lens.evaluate('e=>e.open');activate(summary);assert not lens.evaluate('e=>e.open')
      assert facts(page)==expected and not errors,errors
      rows.append({'key':key,'facts':expected,'activations':count,'background_visibility':hidden})
     except Exception as e:fails.append({'key':key,'error':str(e)})
     finally:
      for ctx in contexts:ctx.close()
  browser.close()
finally:
 for server in servers:server.shutdown();server.server_close()
(out/'report.json').write_text(json.dumps({'engine':engine,'results':rows,'failures':fails,'limits':['headless tab visibility may remain visible; not equivalent to physical device','no manual screen reader']},ensure_ascii=False,indent=2))
assert len(rows)==18 and not fails,fails
