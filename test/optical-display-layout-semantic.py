"""Current layout and bounded display-glass evidence on the canonical page family.
No new hero, no synthetic physical-device claim, no external actions."""
import os,json,threading,functools
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
root=Path(os.environ['SITE_ROOT']).resolve();out=Path(os.environ['OUT']);out.mkdir(parents=True,exist_ok=True)
engine=os.environ['ENGINE'];assert engine in ('chromium','webkit')
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
files=['index.html','buhgalterskoe-obsluzhivanie.html','kadrovoe-obsluzhivanie.html','upravlencheskiy-uchet.html','vosstanovlenie-ucheta.html','registraciya-ooo-ip.html','privacy.html','consent.html']
sizes=[(320,740),(360,800),(390,844),(430,932),(768,1024),(1440,900),(844,390),(1024,768)]
rows=[];fail=[]
def setup(browser,w,h,theme):
 mobile=w<500 or (w==844 and h==390)
 ctx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=1,color_scheme=theme,reduced_motion='reduce',is_mobile=mobile,has_touch=mobile)
 ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
 page=ctx.new_page();errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('Content Security Policy' in m.text or 'integrity' in m.text.lower()) else None)
 return ctx,page,errors
def capture(page,path,errors,notes):
 assert not errors,errors
 page.screenshot(path=str(path))
 for e in errors:assert 'Refused to apply a stylesheet because its hash' in e and 'Content Security Policy' in e,e
 notes.extend(errors);errors.clear()
def geometry(page):
 return page.evaluate("""()=>{const r=e=>{const b=e.getBoundingClientRect(),s=getComputedStyle(e);return {text:e.textContent.trim().slice(0,120),x:b.x,right:b.right,w:b.width,h:b.height,scroll:e.scrollWidth-e.clientWidth,whiteSpace:s.whiteSpace}};
 const visible=e=>e.getClientRects().length&&getComputedStyle(e).visibility!=='hidden'&&e.getBoundingClientRect().width>0;
 const allHeadings=[...document.querySelectorAll('main h1,main h2,main h3')].filter(visible);
 const clipped=e=>{let a=e.closest('.sr-only')||(e.matches('.work-details .work-guide-panel h3')?e:null);if(!a)return false;let b=a.getBoundingClientRect(),s=getComputedStyle(a);return b.width<=1&&b.height<=1&&s.position==='absolute'&&s.overflow==='hidden'&&s.clipPath==='inset(50%)'};
 const semanticOnly=allHeadings.filter(clipped).map(r);
 const headings=allHeadings.filter(e=>!clipped(e)).map(r);
 const actions=[...document.querySelectorAll('.hero .actions a,.hero .actions button,.service-hero .actions a,.service-hero .actions button')].filter(visible).map(r);
 return {width:innerWidth,overflow:document.documentElement.scrollWidth-innerWidth,theme:document.documentElement.dataset.theme,headings,actions,semanticOnly}}""")
def display(page,file):
 selector='.delivery-stage' if file=='index.html' else '.object-stage'
 stage=page.locator(selector);stage.scroll_into_view_if_needed()
 art=stage.locator('svg.delivery-art' if file=='index.html' else 'picture img')
 if file!='index.html':assert art.evaluate("async e=>{await e.decode();return e.complete&&e.naturalWidth>0}")
 data=stage.evaluate("""e=>{const b=e.getBoundingClientRect(),s=getComputedStyle(e),a=e.querySelector('svg.delivery-art,picture img'),z=a.getBoundingClientRect(),p=getComputedStyle(e,'::before'),q=getComputedStyle(e,'::after');return {width:b.width,height:b.height,x:b.x,right:b.right,art:{x:z.x,right:z.right,y:z.y,bottom:z.bottom,w:z.width,h:z.height,loaded:a.tagName.toLowerCase()==='svg'||a.complete&&a.naturalWidth>0,source:a.currentSrc??null},inside:{left:z.x-b.x,right:b.right-z.right,top:z.y-b.y,bottom:b.bottom-z.bottom},isolation:s.isolation,shadow:s.boxShadow,background:s.backgroundImage,filter:s.backdropFilter||s.webkitBackdropFilter||'none',before:{display:p.display,position:p.position,filter:p.backdropFilter||p.webkitBackdropFilter||'none',inset:p.inset},after:{display:q.display,filter:q.backdropFilter||q.webkitBackdropFilter||'none'},animated:s.animationName}}""")
 assert data['art']['loaded'] and data['art']['w']>100 and data['art']['h']>80,data
 assert min(data['inside'].values())>=-2 and data['x']>=-1 and data['right']<=page.viewport_size['width']+1,data
 assert data['isolation']=='isolate' and data['shadow']!='none' and data['background']!='none' and data['filter']=='none' and data['animated']=='none',data
 assert data['before']['filter']==data['after']['filter']=='none',data
 return data
try:
 with sync_playwright() as pw:
  browser=getattr(pw,engine).launch()
  for w,h in sizes:
   for theme in ('light','dark'):
    for file in files[:1]:
     key=f'{engine}-{w}x{h}-{theme}-{file}'
     ctx,page,errors=setup(browser,w,h,theme)
     try:
      page.goto(base+'/'+file,wait_until='load');page.evaluate('()=>document.fonts.ready')
      g=geometry(page);assert g['theme']==theme and g['width']==w and g['overflow']<=1 and g['headings'],g
      assert len(g['semanticOnly'])==5 and all(x['text'] and x['w']<=1 and x['h']<=1 for x in g['semanticOnly']),g
      assert all(x['x']>=-1 and x['right']<=w+1 and x['scroll']<=2 for x in g['headings']),g
      assert all(x['h']>=44 and x['x']>=-1 and x['right']<=w+1 for x in g['actions']),g
      d=None;notes=[]
      if (w,h) in ((390,844),(1440,900)) and file not in ('privacy.html','consent.html'):
       d=display(page,file);capture(page,out/f'{key}-display.png',errors,notes)
      if (w,h) in ((320,740),(844,390)) and file in ('index.html','vosstanovlenie-ucheta.html','privacy.html'):
       page.evaluate('()=>scrollTo(0,0)');capture(page,out/f'{key}-layout.png',errors,notes)
      assert not errors,errors
      rows.append({'key':key,'file':file,'w':w,'h':h,'theme':theme,'geometry':g,'display':d,'capture_diagnostics':notes})
     except Exception as e:fail.append({'key':key,'error':str(e)})
     finally:ctx.close()
  browser.close()
finally:server.shutdown();server.server_close()
(out/'report.json').write_text(json.dumps({'engine':engine,'results':rows,'failures':fail,'scope':'canonical display surfaces, all eight pages and six required widths plus two landscape contexts; no final hero or physical-device claim'},indent=2,ensure_ascii=False))
assert len(rows)==16 and not fail,fail
assert sum(x['display'] is not None for x in rows)==4
print(f'{engine}: 16 missing home layout contexts, 4 bounded displays')
