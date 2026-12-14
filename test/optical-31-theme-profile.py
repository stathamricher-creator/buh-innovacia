"""WebKit-only diagnostic: isolate costs without changing shipping CSS or acceptance."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
import threading,os,json,statistics
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=s.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{s.server_port}'
target=os.environ['TARGET'];file={'acc':'buhgalterskoe-obsluzhivanie.html','hr':'kadrovoe-obsluzhivanie.html','reg':'registraciya-ooo-ip.html','restore':'vosstanovlenie-ucheta.html','management':'upravlencheskiy-uchet.html'}[target]
variants={
 'actual':'',
 'normal-text-wrap':'.service-page :is(h1,h2,h3,p){text-wrap:wrap!important}',
 'no-optical-paint':'.service-page *, .service-page *::before,.service-page *::after{box-shadow:none!important;text-shadow:none!important;filter:none!important;backdrop-filter:none!important;-webkit-backdrop-filter:none!important}',
 'no-hero-image':'.service-page .oi-motion-wrap{visibility:hidden!important}',
 'no-transitions':'.service-page *, .service-page *::before,.service-page *::after{transition:none!important}',
 'art-filter-only':'.service-page .oi-motion-art{filter:none!important}',
 'box-shadows-only':'.service-page *, .service-page *::before,.service-page *::after{box-shadow:none!important}',
 'stage-shadow-only':'.service-page .object-stage{box-shadow:none!important}',
 'header-shadow-only':'.service-page .topbar,.service-page .topbar *,.service-page .topbar::before{box-shadow:none!important;filter:none!important}',
 'static-shadow-tokens':'.service-page{--oi-bevel:inset 0 2px 1px #ffffff66,inset 0 -3px 4px #203c6026;--oi-contact:0 6px 12px -8px #18396d69;--oi-stage-contact:0 18px 34px -25px #18396d80}',
}
rows=[]
probe="""()=>{window.__profile=null;document.addEventListener('click',function cb(e){if(!e.target.closest('#theme'))return;document.removeEventListener('click',cb,true);const start=performance.now(),before=document.documentElement.dataset.theme;requestAnimationFrame(()=>{const first=performance.now()-start;requestAnimationFrame(()=>{window.__profile={first,second:performance.now()-start,before,after:document.documentElement.dataset.theme}})})},true)}"""
try:
 with sync_playwright() as pw:
  b=pw.webkit.launch()
  for w,h,dpr in ((390,844,3),(1440,900,2)):
   for rep in range(3):
    order=list(variants);order=order[rep:]+order[:rep]
    for name in order:
     c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,color_scheme='light',reduced_motion='no-preference',is_mobile=w<500,has_touch=w<500,bypass_csp=True)
     p=c.new_page();c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
     try:
      p.goto(base+'/'+file,wait_until='load');p.evaluate('()=>document.fonts.ready')
      if variants[name]:p.add_style_tag(content=variants[name])
      p.wait_for_timeout(5000);p.evaluate(probe);p.locator('#theme').click()
      p.wait_for_function('()=>window.__profile!==null',timeout=15000)
      m=p.evaluate('()=>window.__profile')
      assert m['before']!=m['after'],m
      rows.append({'width':w,'repeat':rep,'variant':name,**m})
     finally:c.close()
  b.close()
finally:s.shutdown()
out=Path('optical31-theme-profile');out.mkdir(exist_ok=True)
groups=[{'width':w,'variant':v,'median_first':statistics.median(r['first'] for r in rows if r['width']==w and r['variant']==v),'median_second':statistics.median(r['second'] for r in rows if r['width']==w and r['variant']==v)} for w in (390,1440) for v in variants]
(out/'report.json').write_text(json.dumps({'diagnostic_only':True,'target':target,'groups':groups,'rows':rows},indent=2))
print(json.dumps(groups))
assert len(rows)==2*3*len(variants)
