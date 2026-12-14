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
sizes=((1440,900,1),(390,844,3),(320,740,1),(360,800,2),(430,932,3),(768,1024,2),(844,390,3))
results=[];failures=[]
def exercise_home(page):
    menu=page.locator('#menu')
    if menu.is_visible():
        menu.tap()
        assert menu.get_attribute('aria-expanded')=='true'
        page.keyboard.press('Escape')
        assert menu.get_attribute('aria-expanded')=='false'
    for field in ('data-pick-workflow','data-clarity-pick','data-report-pick'):
        buttons=page.locator(f'[{field}]')
        for button in buttons.all():
            button.focus()
            page.keyboard.press('Enter')
            assert button.get_attribute('aria-pressed')=='true',field
    for _ in range(3):
        page.locator('#questions input[type=radio]').first.press('Space')
        page.locator('#quizNext').press('Enter')
    assert page.locator('#chooserResult').is_visible()
    assert page.locator('#message').input_value().strip()
    assert page.locator('#recommendationLink').get_attribute('href')
    pic=page.locator('.finance-native')
    pic.scroll_into_view_if_needed()
    page.wait_for_function("document.querySelector('.finance-native').naturalWidth>0",timeout=10000)
    assert 'oi3-cashflow-' in pic.evaluate('img=>img.currentSrc')

def degraded(browser,engine):
    for js in (False,True):
        ctx=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,
            device_scale_factor=2,has_touch=True,java_script_enabled=js,reduced_motion='reduce')
        try:
            filename='navigation'
            def route(r):
                if not r.request.url.startswith(base+'/') or (js and '/media/oi3-' in r.request.url):r.abort()
                else:r.continue_()
            ctx.route('**/*',route)
            page=ctx.new_page()
            for filename in (pages[:2] if js else pages+['privacy.html','consent.html']):
                page.goto(f'{base}/{filename}')
                assert page.locator('h1').first.is_visible(),filename
                assert page.evaluate('document.documentElement.scrollWidth<=391'),filename
                if filename in pages:
                    cta='a[href^="https://max.ru/"]' if filename==pages[0] else 'a[href^="./?consult="][href$="#max"]'
                    assert page.locator(cta+':visible').count(),filename
                    if js:
                        page.locator('.oi-native-art').evaluate('el=>el.parentElement.scrollIntoView()')
                        page.locator('.oi-native-art.is-missing + svg').wait_for(state='visible',timeout=8000)
                    elif filename!=pages[0]:
                        assert page.locator('.oi-native-art img').evaluate('img=>img.naturalWidth>0')
        except Exception as e:failures.append(f'{engine} JS={js} {filename}: {e}')
        finally:ctx.close()

try:
 with sync_playwright() as pw:
  for engine in ('chromium','webkit'):
   browser=getattr(pw,engine).launch(executable_path=os.getenv('OI_'+engine.upper()))
   for width,height,dpr in sizes:
    for theme in ('light','dark'):
     for filename in pages:
      key=f'{engine}-{width}-{theme}-{filename[:-5]}'
      context=browser.new_context(viewport={'width':width,'height':height},device_scale_factor=dpr,color_scheme=theme,reduced_motion='reduce',is_mobile=(width<1000),has_touch=(width<1000))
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
        assert not page.evaluate("performance.getEntriesByType('resource').some(r=>r.name.includes('/media/retina-'))")
        assert data['image'] and data['image']['loaded'] and '/media/oi3-' in data['image']['src'],data
        assert data['image']['geometry']['x']>=-1 and data['image']['geometry']['right']<=width+1,data
        expected='384.webp' if width<=480 and dpr<=1.5 else '896.webp'
        assert expected in data['image']['src'],(expected,data)
       if width in (1440,390) and engine=='chromium':
        page.screenshot(path=str(out/f'{key}.png'),full_page=True,animations='disabled')
       if filename=='index.html':
        if width==390:exercise_home(page)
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
   degraded(browser,engine)
   browser.close()
finally:server.shutdown();server.server_close()
(out/'report.json').write_text(json.dumps({'results':results,'failures':failures,'limitations':['synthetic browser tests only','new hero motion not integrated','physical iPhone and final manual visual acceptance pending']},indent=2))
if failures:raise SystemExit('\n'.join(failures))
assert len(results)==len(sizes)*len(pages)*4
print(f'{len(results)} integrated site contexts verified with actual files and scripts.')
