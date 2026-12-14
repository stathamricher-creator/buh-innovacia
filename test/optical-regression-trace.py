"""Diagnostic trace, not an FPS benchmark or proof of root cause."""
import os,json,gzip,threading,functools,collections
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
engine=os.environ['PERF_ENGINE'];assert engine in ('chromium','webkit')
out=Path('trace-review');out.mkdir(exist_ok=True)
versions={'baseline':('baseline-2','db3ac17f91a7028d2d6d2e296a993584bd930f0a'),'candidate':('candidate-3','8aacb138725d94fc654d322469713d579ab9a5de')}
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
servers={}
for name,(root,sha) in versions.items():
    server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(Path(root).resolve())))
    threading.Thread(target=server.serve_forever,daemon=True).start();servers[name]=server
observer="""() => {
 window.__oiTrace={supported:PerformanceObserver.supportedEntryTypes||[],entries:[]};
 for(const type of ['longtask','largest-contentful-paint','layout-shift','event']){
 if(!window.__oiTrace.supported.includes(type))continue;
 try{new PerformanceObserver(list=>{for(const e of list.getEntries())window.__oiTrace.entries.push({type:e.entryType,name:e.name,start:e.startTime,duration:e.duration,value:e.value??null,hadRecentInput:e.hadRecentInput??null,interactionId:e.interactionId??null})}).observe({type,buffered:true,...(type==='event'?{durationThreshold:16}:{})});}catch(e){window.__oiTrace.entries.push({type:'observer-error',name:type,message:String(e)})}
 }
}"""
results=[];failures=[]
try:
 with sync_playwright() as pw:
  browser=getattr(pw,engine).launch()
  for scene,w,h,dpr,theme in [('hero',1440,900,1,'light'),('services',390,844,3,'dark')]:
   for rep in (1,2):
    # Reverse variant order in second repeat to reduce systematic run-order bias.
    for variant in (('baseline','candidate') if rep==1 else ('candidate','baseline')):
     key=f'{engine}-{scene}-{variant}-{rep}';base=f'http://127.0.0.1:{servers[variant].server_port}'
     ctx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,color_scheme=theme,reduced_motion='no-preference',is_mobile=w==390,has_touch=w==390)
     page=ctx.new_page();errors=[];external=[];events=[];complete=[];trace=None
     page.on('pageerror',lambda e:errors.append(str(e)))
     page.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('Content Security Policy' in m.text or 'integrity' in m.text.lower()) else None)
     page.add_init_script('('+observer+')()')
     def route(r):
      if r.request.url.startswith(base+'/'):r.continue_()
      else:external.append(r.request.url);r.abort()
     ctx.route('**/*',route)
     try:
      if engine=='chromium':
       trace=ctx.new_cdp_session(page)
       trace.on('Tracing.dataCollected',lambda x:events.extend(x['value']))
       trace.on('Tracing.tracingComplete',lambda x:complete.append(x))
       trace.send('Tracing.start',{'categories':'devtools.timeline,disabled-by-default-devtools.timeline,disabled-by-default-devtools.timeline.frame,blink.user_timing,v8,cc,loading','transferMode':'ReportEvents'})
      else:ctx.tracing.start(screenshots=False,snapshots=True,sources=False)
      page.goto(base+'/index.html',wait_until='load')
      page.evaluate('()=>document.fonts.ready')
      assert page.evaluate('()=>document.visibilityState')=='visible'
      if scene=='hero':
       page.locator('#replay').wait_for(state='visible',timeout=15000)
       page.wait_for_timeout(6000)
      else:
       page.locator('#workflowSelect').scroll_into_view_if_needed();page.wait_for_timeout(350)
       for value in ('hr','management','restore','reg','acc'):
        el=page.locator(f'[data-pick-workflow="{value}"]');el.click(timeout=10000)
        assert el.get_attribute('aria-pressed')=='true',value
       page.wait_for_timeout(3000)
      raw=page.evaluate("""()=>({theme:document.documentElement.dataset.theme,dpr:devicePixelRatio,observer:window.__oiTrace,navigation:performance.getEntriesByType('navigation').map(e=>e.toJSON()),waterfall:performance.getEntriesByType('resource').map(e=>e.toJSON()),images:[...document.images].map(e=>({src:e.currentSrc||e.src,complete:e.complete,w:e.naturalWidth,h:e.naturalHeight,rgba_estimate:e.naturalWidth*e.naturalHeight*4})),canvases:[...document.querySelectorAll('canvas')].map(e=>({width:e.width,height:e.height,rgba_estimate:e.width*e.height*4}))})""")
      assert raw['theme']==theme and raw['dpr']==dpr
      assert not errors,errors
      if engine=='chromium':
       trace.send('Tracing.end')
       for _ in range(200):
        if complete:break
        page.wait_for_timeout(50)
       assert complete and len(events)>0,'CDP trace incomplete'
       with gzip.open(out/f'{key}-cdp.json.gz','wt') as f:json.dump({'traceEvents':events},f)
       counts=collections.Counter(e.get('name','') for e in events if e.get('ph')=='X')
       timing={}
       for e in events:
        n=e.get('name','')
        if e.get('ph')=='X' and any(x in n.lower() for x in ('task','layout','paint','raster','gc','script','decode')):
         v=timing.setdefault(n,{'count':0,'inclusive_ms':0,'max_ms':0})
         d=e.get('dur',0)/1000;v['count']+=1;v['inclusive_ms']+=d;v['max_ms']=max(v['max_ms'],d)
       raw['cdp']={'events':len(events),'complete_event':complete[0],'counts':dict(counts),'inclusive_durations_not_additive':timing}
      else:ctx.tracing.stop(path=str(out/f'{key}-playwright.zip'))
      raw.update({'key':key,'variant':variant,'sha':versions[variant][1],'engine':engine,'browser_version':browser.version,'blocked_external':external,'errors':errors})
      (out/f'{key}.json').write_text(json.dumps(raw,indent=2))
      results.append({'key':key,'trace_type':'CDP' if engine=='chromium' else 'Playwright interaction trace (not Web Inspector CPU trace)','resources':len(raw['waterfall']),'images':len(raw['images'])})
     except Exception as e:failures.append({'key':key,'error':str(e)})
     finally:ctx.close()
  browser.close()
finally:
 for server in servers.values():server.shutdown();server.server_close()
(out/'summary.json').write_text(json.dumps({'results':results,'failures':failures,'limitations':['instrumentation overhead; not benchmark samples','RGBA estimate for DOM image intrinsic dimensions and canvas buffers, not measured GPU allocation or CSS atlas/video memory','WebKit Playwright trace is not Web Inspector main thread timeline; unsupported performance entries explicitly listed','inclusive trace durations overlap; root cause requires review']},indent=2))
assert len(results)==8 and not failures,failures
