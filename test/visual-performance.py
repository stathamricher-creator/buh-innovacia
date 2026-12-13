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
interactions=[]
REPEATS=3

def measure_interaction(page, selector, name, engine, width, repeat):
    target=page.locator(selector)
    target.scroll_into_view_if_needed()
    # Do not measure scrolling or first-time asset decoding as a button transition.
    page.wait_for_timeout(450)
    result=target.evaluate("""button=>new Promise(resolve=>{
      const intervals=[]; let first=0,last=0;
      function frame(now){
        if(!first){first=last=now;button.click()}
        else {intervals.push(now-last);last=now}
        if(now-first<900)requestAnimationFrame(frame);
        else resolve({intervals,elapsed:now-first})
      }
      requestAnimationFrame(frame)
    })""")
    frames=sorted(result["intervals"])
    assert len(frames)>=5,(name,engine,width,"too few sampled frames")
    interactions.append({"version":LABEL,"engine":engine,"width":width,
        "interaction":name,"repeat":repeat,"frames":len(frames),"median_ms":round(statistics.median(frames),2),
        "p95_ms":round(frames[min(len(frames)-1,int(len(frames)*.95))],2),
        "over_25_ms":sum(v>25 for v in frames),"sample_duration_ms":round(result["elapsed"],2)})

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
    # Common tasks are comparable between baseline and candidate. The additional
    # evidence control is measured on the candidate only. Pointer/keyboard
    # interaction itself is tested separately by motion-browser.py.
    report=page.locator("#report")
    for repeat in range(REPEATS):
     measure_interaction(page,"#sortPapers","report-assemble",engine,width,repeat)
     assert report.evaluate("el=>el.classList.contains('sorted')")
     assert "35 500" in report.locator(".total").inner_text()
     measure_interaction(page,"#sortPapers","report-reset",engine,width,repeat)
     assert not report.evaluate("el=>el.classList.contains('sorted')")
     page.locator('[data-clarity-pick="gap"]').evaluate("el=>el.click()")
     measure_interaction(page,'[data-clarity-pick="early"]',"calendar-scenario",engine,width,repeat)
     assert page.locator("#clarity-early").is_visible()
     if page.locator('#reportAnatomy [data-report-pick="bank"]').count():
      page.locator('[data-report-pick="act"]').evaluate("el=>el.click()")
      measure_interaction(page,'[data-report-pick="bank"]',"report-evidence",engine,width,repeat)
      assert report.get_attribute("data-evidence")=="bank"
    page.close()
   browser.close()
finally:
 server.shutdown()
 server.server_close()
(OUT/f"visual-performance-{LABEL}.json").write_text(json.dumps(results,indent=2))
(OUT/f"interaction-performance-{LABEL}.json").write_text(json.dumps(interactions,indent=2))
print(json.dumps({"hero":results,"interactions":interactions},indent=2))
