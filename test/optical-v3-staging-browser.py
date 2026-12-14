"""Browser smoke test of the actual integrated staging files (not mocked HTML).
CSP is not bypassed. All third-party navigation is blocked in this test.
"""
import json,os,threading
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
root=Path(os.environ['STAGE_ROOT']).resolve()
out=Path(os.environ['STAGE_QA_OUT']).resolve();out.mkdir(parents=True,exist_ok=True)
pages=['index.html','buhgalterskoe-obsluzhivanie.html','kadrovoe-obsluzhivanie.html','upravlencheskiy-uchet.html','vosstanovlenie-ucheta.html','registraciya-ooo-ip.html']
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw):super().__init__(*a,directory=str(root),**kw)
    def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}'
results=[];failures=[]
try:
 with sync_playwright() as pw:
  for engine in ('chromium','webkit'):
   browser=getattr(pw,engine).launch(executable_path=os.getenv('OI_'+engine.upper()))
   for width,height,dpr in ((1440,900,1),(390,844,3),(320,740,1)):
    for theme in ('light','dark'):
     for filename in pages:
      key=f'{engine}-{width}-{theme}-{filename[:-5]}'
      context=browser.new_context(viewport={'width':width,'height':height},device_scale_factor=dpr,color_scheme=theme,reduced_motion='reduce',is_mobile=(width<500),has_touch=(width<500))
      page=context.new_page();errors=[];security=[]
      page.on('pageerror',lambda e:errors.append(str(e)))
      page.on('console',lambda msg:security.append(msg.text) if msg.type=='error' and ('Content Security Policy' in msg.text or 'integrity' in msg.text.lower()) else None)
      context.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base+'/') else route.abort())
      try:
       page.goto(f'{base}/{filename}',wait_until='load')
       page.evaluate('()=>document.fonts.ready')
       data=page.evaluate("""()=>{const r=e=>{const b=e.getBoundingClientRect();return {w:b.width,h:b.height,x:b.x,right:b.right}};const h=document.querySelector('h1'),hero=document.querySelector('.hero,.service-hero'),img=document.querySelector('.oi-native-art img');return {width:innerWidth,scrollWidth:document.documentElement.scrollWidth,theme:document.documentElement.dataset.theme,heading:r(h),weight:getComputedStyle(h).fontWeight,buttons:[...hero.querySelectorAll('.actions a,.actions button')].map(r),image:img?{loaded:img.complete&&img.naturalWidth>0,src:img.currentSrc,geometry:r(img)}:null}}""")
       assert data['theme']==theme and data['scrollWidth']<=width+1 and data['weight']=='670',data
       assert data['heading']['x']>=-1 and data['heading']['right']<=width+1,data
       assert data['buttons'] and all(b['h']>=44 and b['x']>=-1 and b['right']<=width+1 for b in data['buttons']),data
       if filename!='index.html':
        assert data['image'] and data['image']['loaded'] and '/media/oi3-' in data['image']['src'],data
        assert data['image']['geometry']['x']>=-1 and data['image']['geometry']['right']<=width+1,data
        expected='384.webp' if width<=480 and dpr<=1.5 else '896.webp'
        assert expected in data['image']['src'],(expected,data)
       if width in (1440,390) and engine=='chromium':
        page.screenshot(path=str(out/f'{key}.png'),full_page=True,animations='disabled')
       if filename=='index.html':
        # Interactions with real site scripts, not a visual mock-up.
        for selector,value in [('data-pick-workflow','hr'),('data-clarity-pick','early'),('data-report-pick','bank')]:
         el=page.locator(f'[{selector}="{value}"]')
         el.click(timeout=10000)
         assert el.get_attribute('aria-pressed')=='true',(selector,value)
        page.locator('#theme').click()
        assert page.locator('html').get_attribute('data-theme')!=theme
       assert not errors and not security,(errors,security)
       results.append({'key':key,**data,'errors':errors,'security':security})
      except Exception as e:failures.append(f'{key}: {e}')
      finally:context.close()
   browser.close()
finally:server.shutdown();server.server_close()
(out/'report.json').write_text(json.dumps({'results':results,'failures':failures,'limitations':['synthetic browser tests only','new hero motion not integrated','physical iPhone and final manual visual acceptance pending']},indent=2))
if failures:raise SystemExit('\n'.join(failures))
assert len(results)==72
print('72 integrated site contexts verified with actual files and scripts.')
