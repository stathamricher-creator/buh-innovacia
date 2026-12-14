"""Repeatable local baseline/candidate interaction measurements.
RAF intervals are browser scheduling proxies, not physical display FPS.
No external requests, no form submissions, no changes to application code.
"""
import os,json,statistics,math,threading,hashlib
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
root=Path(os.environ['SITE_ROOT']).resolve()
out=Path(os.environ['PERF_OUT']).resolve();out.mkdir(parents=True,exist_ok=True)
variant=os.environ.get('PERF_VARIANT','baseline')
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw):super().__init__(*a,directory=str(root),**kw)
    def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/index.html'
results=[];failures=[]
engines=tuple(os.environ.get('PERF_ENGINES','chromium,webkit').split(','))
assert set(engines)<= {'chromium','webkit'} and len(engines)==len(set(engines))
def summarize(values):
    seq=sorted(values)
    return {'intervals_ms':values,'median_ms':statistics.median(values) if seq else None,'p95_ms':seq[math.ceil(.95*len(seq))-1] if seq else None,
            'long_frames_gt25':sum(x>25 for x in values),'long_frame_ratio':sum(x>25 for x in values)/len(values) if seq else None,'count':len(values),'sufficient':len(seq)>=10}
observer="""() => {
 window.__oiPerf={lcp:[],cls:[],longtask:[],event:[],supported:PerformanceObserver.supportedEntryTypes||[]};
 for(const [type,key] of [['largest-contentful-paint','lcp'],['layout-shift','cls'],['longtask','longtask'],['event','event']]){
  if(!window.__oiPerf.supported.includes(type))continue;
  try{new PerformanceObserver(list=>{for(const e of list.getEntries())window.__oiPerf[key].push({start:e.startTime,duration:e.duration,value:e.value??null,hadRecentInput:e.hadRecentInput??null,name:e.name,interactionId:e.interactionId??null})}).observe({type,buffered:true,...(type==='event'?{durationThreshold:16}:{})});}catch(e){}
 }
}"""
def measure(page,action=None,seconds=6.0):
    page.evaluate("""ms=>{let t0=performance.now(),last=null;window.__oiFrames={values:[],done:false,first_delay:null,elapsed:null,visibility:document.visibilityState};function tick(t){if(last!==null)window.__oiFrames.values.push(t-last);else window.__oiFrames.first_delay=t-t0;last=t;if(t-t0<ms)requestAnimationFrame(tick);else{window.__oiFrames.elapsed=t-t0;window.__oiFrames.done=true;}}requestAnimationFrame(tick)}""",seconds*1000)
    if action:action()
    # Poll from the driver, without evaluating strings via page-side eval under CSP.
    import time
    deadline=time.monotonic()+25
    while not page.evaluate('()=>window.__oiFrames.done'):
        if time.monotonic()>deadline:break
        page.wait_for_timeout(50)
    trace=page.evaluate('()=>window.__oiFrames')
    stats=summarize(trace['values'])
    return {**stats,'completed':trace['done'],'first_delay_ms':trace['first_delay'],'elapsed_ms':trace['elapsed'],'visibility':trace['visibility'],'sufficient':stats['sufficient'] and trace['done'] and trace['visibility']=='visible'}
def switch(page,selector,value):
    target=page.locator(f'[{selector}="{value}"]')
    target.click(timeout=10000)
    assert target.get_attribute('aria-pressed')=='true',(selector,value)
try:
    with sync_playwright() as pw:
        for engine in engines:
            browser=getattr(pw,engine).launch()
            for width,height,dpr in ((1440,900,1),(390,844,3)):
                for theme in ('light','dark'):
                    for rep in range(1,4):
                        key=f'{engine}-{width}-{theme}-{rep}'
                        context=browser.new_context(viewport={'width':width,'height':height},device_scale_factor=dpr,color_scheme=theme,reduced_motion='no-preference',is_mobile=(width==390),has_touch=(width==390))
                        page=context.new_page();page.bring_to_front();errors=[];external=[]
                        page.on('pageerror',lambda e:errors.append(str(e)))
                        page.add_init_script('('+observer+')()')
                        def route_handler(route):
                            if route.request.url.startswith(url.rsplit('/',1)[0]+'/'):route.continue_()
                            else:external.append(route.request.url);route.abort()
                        context.route('**/*',route_handler)
                        try:
                            page.goto(url,wait_until='load')
                            page.evaluate('document.fonts.ready')
                            page.locator('#replay').wait_for(state='visible',timeout=15000)
                            assert page.evaluate('()=>document.visibilityState')=='visible'
                            hero=measure(page)
                            page.locator('#workflowSelect').scroll_into_view_if_needed()
                            page.wait_for_timeout(350)
                            def workflow():
                                for v in ('hr','management','restore','reg','acc'):switch(page,'data-pick-workflow',v)
                            services=measure(page,workflow)
                            page.locator('[data-clarity-pick="early"]').scroll_into_view_if_needed()
                            page.wait_for_timeout(350)
                            def cashflow():
                                for v in ('early','later','gap'):switch(page,'data-clarity-pick',v)
                            finance=measure(page,cashflow)
                            page.wait_for_timeout(200)
                            raw=page.evaluate("""()=>({navigation:performance.getEntriesByType('navigation').map(e=>e.toJSON()),resources:performance.getEntriesByType('resource').map(e=>({name:e.name,transferSize:e.transferSize,encodedBodySize:e.encodedBodySize,decodedBodySize:e.decodedBodySize,duration:e.duration})),observers:window.__oiPerf,theme:document.documentElement.dataset.theme,dpr:devicePixelRatio,ua:navigator.userAgent,hero:{className:document.querySelector('#scene').className,videoState:document.querySelector('#scene video')?.readyState??null,canvasCount:document.querySelectorAll('#scene canvas').length}})""")
                            assert raw['theme']==theme and raw['dpr']==dpr,raw
                            assert not errors,errors
                            for name,trace in [('hero',hero),('services',services),('finance',finance)]:
                                if not trace['sufficient']:failures.append(f'{key}/{name}: insufficient samples {trace["count"]}; completed={trace["completed"]}; first_delay={trace["first_delay_ms"]}')
                            results.append({'key':key,'engine':engine,'browser_version':browser.version,'width':width,'height':height,'dpr':dpr,'theme':theme,'rep':rep,'hero':hero,'services':services,'finance':finance,'raw':raw,'blocked_external':external})
                        except Exception as e:failures.append(f'{key}: {e}')
                        finally:context.close()
            browser.close()
finally:server.shutdown();server.server_close()
groups=[]
for engine in engines:
 for width in (1440,390):
  for theme in ('light','dark'):
   rows=[r for r in results if (r['engine'],r['width'],r['theme'])==(engine,width,theme)]
   if len(rows)!=3:continue
   for scene in ('hero','services','finance'):
    if not all(r[scene]['sufficient'] for r in rows):continue
    groups.append({'engine':engine,'width':width,'theme':theme,'scene':scene,'repeats':3,**{k:statistics.median([r[scene][k] for r in rows]) for k in ('median_ms','p95_ms','long_frame_ratio')}})
(out/'performance.json').write_text(json.dumps({'variant':variant,'commit':os.environ.get('SITE_COMMIT'),'index_sha256':hashlib.sha256((root/'index.html').read_bytes()).hexdigest(),'conditions':{'network':'localhost unthrottled; external blocked','cpu':'CI runner unthrottled','cache':'fresh context per repeat','motion':'no-preference','sampling':'6s wall-clock RAF, sequential interactions; initial scheduling delay and all intervals retained; insufficient samples fail'},'results':results,'groups':groups,'failures':failures,'limitations':['synthetic RAF, not physical FPS','LCP/layout shift/event entries when supported; not field CWV or INP','no physical iPhone','CI timing sensitive to runner load']},indent=2),encoding='utf-8')
if failures:raise SystemExit('\n'.join(failures))
assert len(results)==12*len(engines) and len(groups)==12*len(engines)
print(f'{len(results)} independent runs, {3*len(results)} scenario traces, raw measurements retained.')
