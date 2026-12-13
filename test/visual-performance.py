"""Synthetic visual performance; CI runner is not a physical iPhone."""
import json, statistics, os
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from playwright.sync_api import sync_playwright
PROJECT=Path(__file__).resolve().parents[1]
ROOT=Path(os.environ.get("VISUAL_ROOT",str(PROJECT))).resolve()
LABEL=os.environ.get("VISUAL_LABEL","candidate")
OUT=PROJECT/".motion-review"
OUT.mkdir(exist_ok=True)
server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)))
Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}/"
results=[]
REPEATS=3
try:
 with sync_playwright() as p:
  for engine in ("chromium","webkit"):
   browser=getattr(p,engine).launch()
   for width,height,dpr in ((390,844,3),(1440,900,1)):
    page=browser.new_page(viewport={"width":width,"height":height},device_scale_factor=dpr,has_touch=width<500,reduced_motion="no-preference")
    page.add_init_script("""(() => {window.__qualityEntries={}; for(const type of ['largest-contentful-paint','layout-shift','longtask']){try{if(!PerformanceObserver.supportedEntryTypes.includes(type))continue;window.__qualityEntries[type]=0;new PerformanceObserver(list=>{for(const e of list.getEntries()){if(type==='largest-contentful-paint')window.__qualityEntries[type]=e.startTime;else if(type==='layout-shift'&&!e.hadRecentInput)window.__qualityEntries[type]+=e.value;else if(type==='longtask')window.__qualityEntries[type]++}}).observe({type,buffered:true})}catch{}}})()""")
    page.goto(url,wait_until="load")
    page.locator("#scene.interactive canvas").wait_for(timeout=10000)
    page.evaluate("document.fonts.ready")
    page.locator("#scene").scroll_into_view_if_needed()
    samples=[]
    for _ in range(REPEATS):
     frames=page.evaluate("""() => new Promise(resolve=>{let start=performance.now(),last=0,t=[];function frame(now){if(last)t.push(now-last);last=now;if(now-start<9200)requestAnimationFrame(frame);else resolve(t)}requestAnimationFrame(frame)})""")
     assert len(frames)>10,(engine,width)
     samples.append(sorted(frames))
    frames=sorted(v for sample in samples for v in sample)
    metrics=page.evaluate("""() => ({entries:window.__qualityEntries,canvas:[document.querySelector('.folio').width,document.querySelector('.folio').height],resources:performance.getEntriesByType('resource').map(e=>({name:e.name.split('/').pop(),bytes:e.transferSize}))})""")
    results.append({"version":LABEL,"engine":engine,"width":width,"dpr":dpr,"frames":len(frames),"median_ms":round(statistics.median(frames),2),"p95_ms":round(frames[min(len(frames)-1,int(len(frames)*.95))],2),"over_25_ms":sum(v>25 for v in frames),"sample_duration_ms":round(sum(frames),2),"metrics":metrics,"repeat_p95_ms":[round(s[min(len(s)-1,int(len(s)*.95))],2) for s in samples]})
    pictures=set()
    for i in range(3):
     pictures.add(page.locator("#scene").screenshot(path=str(OUT/f"{LABEL}-{engine}-{width}-hero-phase-{i}.png")))
     page.wait_for_timeout(900)
    if LABEL=="candidate":assert len(pictures)>1,("Static hero",engine,width)
    page.close()
   browser.close()
finally:
 server.shutdown()
 server.server_close()
(OUT/f"visual-performance-{LABEL}.json").write_text(json.dumps(results,indent=2))
print(json.dumps(results,indent=2))
