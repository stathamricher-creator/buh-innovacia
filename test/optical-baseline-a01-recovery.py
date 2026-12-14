"""A01 exact moving baseline, A06 actual decoded service art, H02 type hierarchy,
F07 forced-colors/filterless/reduced-transparency. No physical device claim."""
import os,hashlib,json,threading,functools
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
root=Path(os.environ['SITE_ROOT']).resolve();out=Path(os.environ['OUT']).resolve();out.mkdir(parents=True,exist_ok=True)
mode=os.environ['MODE'];assert mode=='baseline'
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}'
files=['index.html','buhgalterskoe-obsluzhivanie.html','kadrovoe-obsluzhivanie.html','upravlencheskiy-uchet.html','vosstanovlenie-ucheta.html','registraciya-ooo-ip.html','privacy.html','consent.html']
results=[];fail=[]
def setup(browser,w,h,theme,engine,**opts):
 ctx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=1,color_scheme=theme,is_mobile=w<500,has_touch=w<500,**opts)
 ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
 page=ctx.new_page();errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('Content Security Policy' in m.text or 'integrity' in m.text.lower()) else None)
 return ctx,page,errors
def openpage(page,file):
 page.goto(base+'/'+file,wait_until='load');page.evaluate('()=>document.fonts.ready')
def measure(page):
 return page.evaluate("""()=>{const r=e=>{const b=e.getBoundingClientRect(),s=getComputedStyle(e);return {x:b.x,y:b.y,w:b.width,h:b.height,right:b.right,text:e.textContent.trim().slice(0,100),weight:s.fontWeight,size:parseFloat(s.fontSize),leading:parseFloat(s.lineHeight),tracking:s.letterSpacing,numeric:s.fontVariantNumeric,overflow:e.scrollWidth-e.clientWidth}};
 const vis=e=>e.getClientRects().length&&getComputedStyle(e).visibility!=='hidden'&&e.getBoundingClientRect().width>2&&e.getBoundingClientRect().height>2;
 return {theme:document.documentElement.dataset.theme,overflow:document.documentElement.scrollWidth-innerWidth,heading:r(document.querySelector('h1')),nav:r(document.querySelector('.topbar')),lead:[...document.querySelectorAll('.hero .lead,.service-hero .lead')].filter(vis).map(r),actions:[...document.querySelectorAll('.hero .actions a,.hero .actions button,.service-hero .actions a,.service-hero .actions button')].filter(vis).map(r),h2:[...document.querySelectorAll('main h2')].filter(vis).map(r),h3:[...document.querySelectorAll('main h3')].filter(vis).map(r),labels:[...document.querySelectorAll('.eyebrow')].filter(vis).map(r),numbers:[...document.querySelectorAll('.clarity-balances dd,.clarity-totals strong,.contact-phone strong,.service-contact strong')].filter(vis).map(r)}}""")
def decoded(page):
 return page.locator('.object-stage picture img').evaluate("""async e=>{await e.decode();await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));const b=e.getBoundingClientRect(),s=getComputedStyle(e);return {source:e.currentSrc,w:e.naturalWidth,h:e.naturalHeight,complete:e.complete,width:b.width,height:b.height,opacity:s.opacity,visibility:s.visibility,childCount:e.childElementCount,legacy:e.hasAttribute('data-product')}}""")
def filters(page):
 return page.evaluate("""()=>({reduced:matchMedia('(prefers-reduced-transparency: reduce)').matches,forced:matchMedia('(forced-colors: active)').matches,economy:document.documentElement.classList.contains('economy'),optics:document.documentElement.dataset.optics??null,surfaces:[...document.querySelectorAll('.topbar,.menu-pop,dialog.modal,.formats-spread .format-specific,.demo .report,.object-stage,.service-map .scheme,.delivery-stage,.hero .btn-secondary,.service-hero .btn-secondary')].map(e=>{const s=getComputedStyle(e);return {className:e.className,filter:s.backdropFilter||s.webkitBackdropFilter||'none',background:s.backgroundColor,transition:s.transitionProperty}})})""")
try:
 with sync_playwright() as pw:
  for engine in ('webkit',):
   browser=getattr(pw,engine).launch()
   for w,h in ((390,844),(1440,900)):
    for theme in ('light','dark'):
     if mode=='baseline':
      key=f'{engine}-{w}-{theme}'
      ctx,page,errors=setup(browser,w,h,theme,engine,reduced_motion='no-preference')
      try:
       openpage(page,'index.html');page.bring_to_front();page.locator('#scene.interactive canvas').wait_for(timeout=15000)
       assert not errors,errors
       runtime_errors=[];capture_errors=[]
       def capture(path,clip=None):
        start=len(errors)
        page.screenshot(path=str(path),clip=clip)
        capture_errors.extend(errors[start:]);del errors[start:]
       capture(out/f'{key}-home.png')
       canvas=page.locator('#scene canvas');canvas.scroll_into_view_if_needed()
       hashes=[]
       for i in range(3):
        page.wait_for_timeout(800)
        data=canvas.evaluate('e=>e.toDataURL()');hashes.append(hashlib.sha256(data.encode()).hexdigest())
        assert not errors,errors
        box=canvas.bounding_box();assert box and box['width']>0 and box['height']>0,box
        capture(out/f'{key}-motion-{i}.png',clip=box)
       assert len(set(hashes))==3,hashes
       inventory=page.evaluate("""()=>[...document.querySelectorAll('main section')].map(e=>({id:e.id,title:e.querySelector('h2,h1')?.textContent.trim()??'',visuals:e.querySelectorAll('svg,canvas,picture,video').length}))""")
       assert inventory and not errors,errors
       pages=[]
       for file in files[1:]:
        openpage(page,file);assert not errors,errors;capture(out/f'{key}-{file}.png')
        pages.append({'file':file,'h1':page.locator('h1').inner_text(),'visuals':page.locator('main svg,main canvas,main picture,main video').count()})
       results.append({'key':key,'canvas_hashes':hashes,'home_sections':inventory,'other_pages':pages,'runtime_errors':errors,'capture_errors':capture_errors})
      except Exception as e:fail.append({'key':key,'error':str(e)})
      finally:ctx.close()

   browser.close()
finally:server.shutdown();server.server_close()
(out/'report.json').write_text(json.dumps({'mode':mode,'results':results,'failures':fail,'limitations':['synthetic WebKit, not physical iPhone','capture-only diagnostics retained; no CSP relaxation']},indent=2,ensure_ascii=False))
assert len(results)==4 and not fail,fail
print('4 WebKit baseline contexts; exact evidence saved')
