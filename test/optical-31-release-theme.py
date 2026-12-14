"""Release gate: paired page-wide theme feedback, same runner/viewport, no screenshots during timing.
The two-RAF latency is a laboratory proxy, not field INP or physical iPhone data.
Keep the existing absolute 200 ms ceiling and prior relative allowance.
"""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
import json,os,statistics,threading,re

target=os.environ['TARGET'];engine=os.environ['ENGINE']
filename={'acc':'buhgalterskoe-obsluzhivanie.html','hr':'kadrovoe-obsluzhivanie.html','management':'upravlencheskiy-uchet.html','restore':'vosstanovlenie-ucheta.html','reg':'registraciya-ooo-ip.html'}[target]
out=Path('release31-theme');out.mkdir(exist_ok=True)
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  path=urlsplit(self.path).path
  if path.startswith('/media/') and path.endswith('.mp4') and self.headers.get('Range'):
   p=Path(self.translate_path(path))
   if not p.is_file():self.send_error(404);return
   raw=p.read_bytes();n=len(raw)
   m=re.fullmatch(r'bytes=(\d+)-(\d*)',self.headers['Range'])
   if not m:self.send_error(416);return
   a=int(m[1]);z=min(n-1,int(m[2])) if m[2] else n-1
   if a>z:self.send_error(416);return
   self.send_response(206);self.send_header('Content-Type','video/mp4')
   self.send_header('Accept-Ranges','bytes');self.send_header('Content-Length',str(z-a+1));self.send_header('Content-Range',f'bytes {a}-{z}/{n}');self.end_headers()
   try:self.wfile.write(raw[a:z+1])
   except (BrokenPipeError,ConnectionResetError):pass
   return
  super().do_GET()
servers=[];urls={}
for name,folder in [('v2',os.environ['BASELINE2']),('v3',os.environ['BASELINE3']),('candidate',str(Path.cwd()))]:
 s=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=folder));threading.Thread(target=s.serve_forever,daemon=True).start();servers.append(s);urls[name]=f'http://127.0.0.1:{s.server_port}'
rows=[];fails=[];violations=[]
probe="""()=>{window.__themeMeasurement=null;const root=document.documentElement;const before=root.dataset.theme;document.addEventListener('click',function measure(e){if(!e.target.closest('#theme'))return;document.removeEventListener('click',measure,true);const start=performance.now();requestAnimationFrame(()=>{const first=performance.now()-start;const firstTheme=root.dataset.theme;requestAnimationFrame(()=>{window.__themeMeasurement={ms:performance.now()-start,first,firstTheme,before,atPaint:root.dataset.theme}})})},true)}"""
try:
 with sync_playwright() as pw:
  b=getattr(pw,engine).launch()
  for w,h,dpr in ((390,844,3),(1440,900,2)):
   for theme in ('light','dark'):
    for repeat in range(3):
     # Rotate order to avoid systematically giving the candidate a warm runner.
     order=['v2','v3','candidate'];order=order[repeat:]+order[:repeat]
     for version in order:
      key=f'{engine}-{target}-{w}-{theme}-{repeat}-{version}';base=urls[version]
      c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,color_scheme=theme,reduced_motion='no-preference',is_mobile=w<500,has_touch=w<500)
      p=c.new_page();errors=[]
      c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
      p.on('pageerror',lambda e:errors.append(str(e)))
      p.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('Content Security Policy' in m.text or 'integrity' in m.text.lower()) else None)
      try:
       p.goto(base+'/'+filename,wait_until='load');p.evaluate('()=>document.fonts.ready')
       assert p.locator('h1').is_visible()
       assert p.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1')
       # Same five-second interval as the original service timing gate.
       p.wait_for_timeout(5000)
       p.evaluate(probe);p.locator('#theme').click()
       p.wait_for_function('()=>window.__themeMeasurement!==null',timeout=15000)
       p.wait_for_function('()=>document.documentElement.dataset.theme!==window.__themeMeasurement.before',timeout=15000)
       result=p.evaluate('()=>({...window.__themeMeasurement,final:document.documentElement.dataset.theme})')
       assert result['before']==theme and result['final']!=theme,result
       if version=='candidate':assert result['atPaint']==result['final'],result
       assert not errors,errors
       rows.append({'key':key,'width':w,'theme':theme,'repeat':repeat,'version':version,**result})
       if version=='candidate' and repeat==2:
        # Separate from timed repetitions: verify actual below-fold navigation,
        # exact placeholder geometry and keyboard access. No CSS disabling
        # during the timing probe.
        sections=p.locator('.service-page-main>:is(.service-map,.service-page-section),.service-page>.footer')
        if p.evaluate("()=>CSS.supports('content-visibility','auto')&&CSS.supports('contain-intrinsic-block-size','auto 100px')"):
         assert sections.count()>0
         measured=sections.evaluate_all("""els=>els.map(e=>({id:e.id,top:e.getBoundingClientRect().top+scrollY,height:e.getBoundingClientRect().height,primed:e.hasAttribute('data-oi-deferred'),checked:e.dataset.oiLayoutChecked}))""")
         assert all(x['checked'] in ('native','deferred') and x['primed']==(x['checked']=='deferred') for x in measured) and any(x['primed'] for x in measured),measured
         # Compare real geometry after letting each section render.
         for i,x in enumerate(measured):
          sec=sections.nth(i);sec.scroll_into_view_if_needed()
          p.wait_for_timeout(100)
          actual=sec.evaluate("e=>({top:e.getBoundingClientRect().top+scrollY,height:e.getBoundingClientRect().height})")
          assert abs(actual['height']-x['height'])<=8 and abs(actual['top']-x['top'])<=20,(x,actual)
         links=p.locator('.service-jump a[href="#service-contact"]')
         if links.count():
          links.first.click()
          p.wait_for_function("()=>location.hash==='#service-contact'&&document.querySelector('#service-contact').getBoundingClientRect().bottom>0&&document.querySelector('#service-contact').getBoundingClientRect().top<innerHeight",timeout=6000)
         rows[-1]['deferred_geometry']=measured
      except Exception as e:fails.append({'key':key,'error':repr(e),'errors':errors})
      finally:c.close()
  b.close()
finally:
 for s in servers:s.shutdown();s.server_close()
groups=[]
for w in (390,1440):
 for theme in ('light','dark'):
  med={}
  for version in ('v2','v3','candidate'):
   values=[r['ms'] for r in rows if r['width']==w and r['theme']==theme and r['version']==version]
   if len(values)==3:med[version]=statistics.median(values)
  if len(med)==3:
   d=med['candidate']
   if d>200 or any(d>med[v]+max(50,med[v]*.15) for v in ('v2','v3')):
    violations.append({'width':w,'theme':theme,'medians':med,'limit_ms':200})
  groups.append({'width':w,'theme':theme,'medians':med})
(out/'report.json').write_text(json.dumps({'engine':engine,'target':target,'rows':rows,'groups':groups,'failures':fails,'violations':violations,'limit_ms':200,'metric':'capture click to second RAF, laboratory proxy only'},indent=2))
assert len(rows)==36 and not fails and not violations,(fails,violations)
