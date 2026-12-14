"""Repeatable lab CWV evidence, explicitly not field p75 or true INP."""
import os,json,statistics,math,threading,functools
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
root=Path(os.environ['SITE_ROOT']).resolve();out=Path(os.environ['OUT']);out.mkdir(parents=True,exist_ok=True)
engine=os.environ['ENGINE'];assert engine in ('chromium','webkit')
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
observer="""() => {
 const data=window.__labVitals={supported:PerformanceObserver.supportedEntryTypes||[],entries:[],errors:[]};
 for(const type of ['largest-contentful-paint','layout-shift','event','first-input','longtask']){
  if(!data.supported.includes(type))continue;
  try {new PerformanceObserver(list=>{for(const e of list.getEntries())data.entries.push({type:e.entryType,name:e.name,start:e.startTime,duration:e.duration,value:e.value??null,hadRecentInput:e.hadRecentInput??null,interactionId:e.interactionId??null,processingStart:e.processingStart??null,processingEnd:e.processingEnd??null})}).observe({type,buffered:true,...(type==='event'?{durationThreshold:16}:{})});}catch(e){data.errors.push({type,error:String(e)})}
 }
}"""
def cls(entries):
 values=sorted([e for e in entries if e['type']=='layout-shift' and not e['hadRecentInput']],key=lambda e:e['start']);best=0;total=0;first=last=None
 for e in values:
  t=e['start']
  if first is None or t-last>=1000 or t-first>=5000:first=t;total=0
  total+=e['value'];last=t;best=max(best,total)
 return best
rows=[];fail=[]
try:
 with sync_playwright() as pw:
  browser=getattr(pw,engine).launch()
  for w,h,dpr in ((390,844,3),(1440,900,1)):
   for theme in ('light','dark'):
    for rep in (1,2,3):
     key=f'{engine}-{w}-{theme}-{rep}';ctx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,color_scheme=theme,reduced_motion='no-preference',is_mobile=w==390,has_touch=w==390)
     page=ctx.new_page();errors=[];external=[]
     page.add_init_script('('+observer+')()')
     page.on('pageerror',lambda e:errors.append(str(e)))
     page.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('Content Security Policy' in m.text or 'integrity' in m.text.lower()) else None)
     def route(r):
      if r.request.url.startswith(base+'/'):r.continue_()
      else:external.append(r.request.url);r.abort()
     ctx.route('**/*',route)
     try:
      page.goto(base+'/index.html',wait_until='load');page.evaluate('()=>document.fonts.ready');page.wait_for_timeout(2000)
      page.wait_for_function("()=>window.__labVitals.entries.some(e=>e.type==='largest-contentful-paint')",timeout=10000)
      initial=page.evaluate('()=>structuredClone(window.__labVitals)')
      assert page.evaluate('()=>document.visibilityState')=='visible'
      for selector,values in [('data-pick-workflow',['hr','management','restore','reg','acc']),('data-clarity-pick',['early','later','gap'])]:
       for value in values:
        el=page.locator(f'[{selector}="{value}"]');el.scroll_into_view_if_needed();el.click(timeout=10000);assert el.get_attribute('aria-pressed')=='true',value
        page.wait_for_timeout(200)
      page.wait_for_timeout(1000)
      raw=page.evaluate("""()=>({observer:window.__labVitals,theme:document.documentElement.dataset.theme,dpr:devicePixelRatio,navigation:performance.getEntriesByType('navigation').map(e=>e.toJSON()),resources:performance.getEntriesByType('resource').map(e=>e.toJSON())})""")
      assert raw['theme']==theme and raw['dpr']==dpr and not errors and not raw['observer']['errors'],(errors,raw['observer']['errors'])
      entries=raw['observer']['entries'];supported=raw['observer']['supported'];lcp=[e['start'] for e in initial['entries'] if e['type']=='largest-contentful-paint']
      assert lcp,'Missing initial LCP'
      grouped={}
      for e in entries:
       if e['type']=='event' and e['interactionId']:grouped[e['interactionId']]=max(e['duration'],grouped.get(e['interactionId'],0))
      events=[e['duration'] for e in entries if e['type']=='event']
      row={'key':key,'engine':engine,'browser_version':browser.version,'width':w,'theme':theme,'rep':rep,'lcp_ms':max(lcp),'cls':cls(entries) if 'layout-shift' in supported else None,'max_observed_interaction_ms':max(grouped.values()) if grouped else None,'max_observed_event_ms':max(events) if events else None,'observed_interactions':len(grouped),'longtask_count':sum(e['type']=='longtask' and e['duration']>50 for e in entries) if 'longtask' in supported else None,'initial':initial,'raw':raw,'blocked_external':external}
      rows.append(row)
     except Exception as e:fail.append({'key':key,'error':str(e)})
     finally:ctx.close()
  browser.close()
finally:server.shutdown();server.server_close()
groups=[]
for w in (390,1440):
 for theme in ('light','dark'):
  rr=[r for r in rows if r['width']==w and r['theme']==theme]
  if len(rr)!=3:continue
  group={'width':w,'theme':theme,'repeats':3}
  for k in ('lcp_ms','cls','max_observed_interaction_ms','max_observed_event_ms'):
   v=[r[k] for r in rr if r[k] is not None];group[k]={'median':statistics.median(v),'max':max(v),'available':len(v)} if v else None
  groups.append(group)
report={'engine':engine,'commit':os.environ['SITE_COMMIT'],'conditions':'fresh localhost browser context, unthrottled CI runner, external requests blocked, eight scripted interactions, three repeats, initial LCP observer wait up to 10 seconds after 2 seconds, no analytics','targets_field_p75':{'LCP_ms':2500,'CLS':.1,'INP_ms':200},'field_status':'not measured; no real user data accessed; lab interaction max not INP','results':rows,'groups':groups,'failures':fail}
(out/'lab-vitals.json').write_text(json.dumps(report,indent=2))
assert len(rows)==12 and len(groups)==4 and not fail,fail
print(json.dumps(groups))
