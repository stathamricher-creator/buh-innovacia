"""Financial cinema uses actual path coordinates and existing report/route states."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from PIL import Image,ImageStat,ImageChops
import threading,os,json,traceback
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=s.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{s.server_port}'
out=Path('finance31-review');out.mkdir(exist_ok=True)
engine=os.environ['ENGINE'];rows=[];fails=[]
try:
 with sync_playwright() as pw:
  b=getattr(pw,engine).launch()
  for w,h,dpr in ((390,844,3),(1440,900,2)):
   for theme in ('light','dark'):
    for motion in ('no-preference','reduce'):
     key=f'{engine}-{w}-{theme}-{motion}';c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,color_scheme=theme,reduced_motion=motion,is_mobile=w<500,has_touch=w<500);p=c.new_page();errors=[]
     c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
     p.on('pageerror',lambda e:errors.append(str(e)))
     phase='load'
     try:
      p.goto(base+'/index.html',wait_until='load');p.evaluate('()=>document.fonts.ready')
      phase='report arithmetic'
      report=p.locator('#report');sort=p.locator('#sortPapers')
      sort.click();assert report.evaluate("e=>e.classList.contains('sorted')")
      assert '+35 500 ₽' in report.locator('.summary-print .total').inner_text()
      phase='cashflow selection'
      board=p.locator('#clarityBoard');choice=board.locator('[data-clarity-pick=early]')
      choice.scroll_into_view_if_needed();chart=board.locator('[data-clarity-panel=gap] .clarity-chart');chart.scroll_into_view_if_needed()
      # Select via keyboard after scrolling the chart into view (on phone too).
      choice.evaluate('e=>e.focus({preventScroll:true})');p.keyboard.press('Enter')
      assert choice.get_attribute('aria-pressed')=='true'
      current=board.locator('[data-clarity-panel=early]');assert current.is_visible()
      assert '80 000 ₽' in current.locator('.clarity-totals').inner_text()
      trace=None
      if motion!='reduce':
       phase='cashflow native animation'
       marker=current.locator('.oi-cash-cursor')
       p.wait_for_function("()=>Number(document.querySelector('[data-clarity-panel=early] .oi-cash-cursor')?.dataset.progress)>0",timeout=6000)
       trace=marker.evaluate("""e=>{const path=e.parentElement.querySelector('.clarity-line');const x=path.getPointAtLength(0),y=path.getPointAtLength(path.getTotalLength());return {count:Number(e.dataset.samples),start:JSON.parse(e.dataset.first),end:JSON.parse(e.dataset.last),first:[x.x,x.y],last:[y.x,y.y]}}""")
       assert trace['count']==33 and trace['start']==trace['first'] and trace['end']==trace['last'] and trace['start']!=trace['end'],trace
       # Require actual SVG transform, CTM position and progress to advance.
       probe="e=>({transform:e.getAttribute('transform'),x:e.getCTM().e,y:e.getCTM().f,progress:Number(e.dataset.progress)})"
       a=marker.evaluate(probe)
       p.wait_for_function("""a=>{const e=document.querySelector('[data-clarity-panel=early] .oi-cash-cursor');if(!e)return false;const m=e.getCTM();return Number(e.dataset.progress)>a.progress+.04&&Math.hypot(m.e-a.x,m.f-a.y)>.2}""",arg=a,timeout=1400)
       z=marker.evaluate(probe);assert a['transform']!=z['transform'],(a,z)
       trace['observed']=[a,z]
       p.wait_for_function("()=>!document.querySelector('[data-clarity-panel=early] .oi-cash-cursor')",timeout=6000)
      else:assert current.locator('.oi-cash-cursor').count()==0
      phase='native anchor navigation'
      route=p.locator('.oi-route-nav a[href="#route-decision"]')
      route.click()
      p.wait_for_function("()=>document.querySelector('.oi-route-figure').dataset.routeStep==='3'",timeout=6000)
      assert route.get_attribute('aria-current')=='step',{'active':route.get_attribute('aria-current'),'hash':p.evaluate('()=>location.hash')}
      # Verify actual destination, not just a transient aria-current state.
      p.wait_for_function("""()=>{const el=document.querySelector('#route-decision');const y=el.getBoundingClientRect().top;const pad=parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop)||0;const margin=parseFloat(getComputedStyle(el).scrollMarginTop)||0;return location.hash==='#route-decision'&&Math.abs(y-pad-margin)<=6}""",timeout=6000)
      assert route.get_attribute('aria-current')=='step'
      p.wait_for_timeout(250)
      assert route.get_attribute('aria-current')=='step'
      assert p.locator('.oi-route-nav a[aria-current=step]').count()==1
      # Preserve native scroll position while capturing proof of the selected state.
      p.screenshot(path=str(out/(key+'-rail.png')))
      assert p.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1') and not errors,errors
      rows.append({'key':key,'trace':trace,'report':'35500','route':'decision'})
     except Exception as e:fails.append({'key':key,'phase':phase,'error':repr(e),'traceback':traceback.format_exc(),'hash':p.url})
     finally:c.close()
  b.close()
finally:s.shutdown()
(out/'report.json').write_text(json.dumps({'engine':engine,'results':rows,'failures':fails},indent=2))
assert len(rows)==8 and not fails,fails
