"""Optical v3 type/material contextual comparison. Baseline assets and CSP unchanged.
Test-only HTML responses add the candidate stylesheet after canonical styles.
"""
import json,threading
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
out=root/'.optical-editorial-review';out.mkdir(exist_ok=True)
pages=['index.html','buhgalterskoe-obsluzhivanie.html','kadrovoe-obsluzhivanie.html','upravlencheskiy-uchet.html','vosstanovlenie-ucheta.html','registraciya-ooo-ip.html']
docs={p:(root/p).read_text(encoding='utf-8') for p in pages}
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw):super().__init__(*a,directory=str(root),**kw)
server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}'
results=[];failures=[]
def metrics(page,width):
    return page.evaluate("""width=>{
      const r=e=>{let b=e.getBoundingClientRect();return {x:b.x,y:b.y,w:b.width,h:b.height,right:b.right}};
      const visible=e=>e.getClientRects().length&&getComputedStyle(e).visibility!=='hidden';
      const h=document.querySelector('h1'),allHeadings=[...document.querySelectorAll('main h1,main h2,main h3')].filter(visible);
      // Existing semantic headings duplicate the visible workflow summary; CSS intentionally clips them to 1px. Record, rather than misclassify, these exact elements.
      const semanticOnly=e=>e.matches('.work-guide-panel h3')&&getComputedStyle(e).position==='absolute'&&getComputedStyle(e).clipPath==='inset(50%)'&&r(e).w<=1&&r(e).h<=1;
      const headings=allHeadings.filter(e=>!semanticOnly(e));
      const hero=document.querySelector('.hero,.service-hero'),buttons=[...hero.querySelectorAll('.actions a,.actions button')].filter(visible);
      return {scrollWidth:document.documentElement.scrollWidth,heading:r(h),weight:getComputedStyle(h).fontWeight,
        font:getComputedStyle(h).fontFamily,leading:getComputedStyle(h).lineHeight,
        candidate:!!document.querySelector('link[href="styles/optical-v3.css"]')&&[...document.styleSheets].some(s=>s.href&&s.href.endsWith('/styles/optical-v3.css')),
        buttons:buttons.map(r),semanticHeadings:allHeadings.filter(semanticOnly).map(e=>e.id),headingOverflow:headings.filter(e=>e.scrollWidth>e.clientWidth+2||r(e).x< -1||r(e).right>width+1).map(e=>e.textContent.trim().slice(0,100))};
    }""",width)
try:
    with sync_playwright() as pw:
        for engine in ('chromium','webkit'):
            browser=getattr(pw,engine).launch()
            for filename in pages:
                for width,height in ((1440,900),(768,1024),(390,844),(320,740)):
                    for theme in ('light','dark'):
                        for variant in ('baseline','candidate'):
                            key=f'{engine}-{filename[:-5]}-{width}-{theme}-{variant}'
                            page=browser.new_page(viewport={'width':width,'height':height},color_scheme=theme,java_script_enabled=False,reduced_motion='reduce')
                            errors=[]
                            page.on('pageerror',lambda e: errors.append(str(e)))
                            doc=docs[filename].replace('data-theme="light"',f'data-theme="{theme}"',1)
                            if variant=='candidate':doc=doc.replace('</head>','<link rel="stylesheet" href="styles/optical-v3.css"></head>',1)
                            url=f'{base}/{filename}'
                            page.route(url,lambda route:route.fulfill(status=200,content_type='text/html; charset=utf-8',body=doc))
                            try:
                                page.goto(url,wait_until='load')
                                page.evaluate('document.fonts.ready')
                                m=metrics(page,width)
                                assert m['candidate']==(variant=='candidate'),m
                                assert m['scrollWidth']<=width+1,m
                                assert m['heading']['w']>0 and m['heading']['x']>=-1 and m['heading']['right']<=width+1,m
                                assert m['buttons'] and all(b['h']>=44 and b['x']>=-1 and b['right']<=width+1 for b in m['buttons']),m
                                if variant=='candidate':assert m['weight']=='670' and not m['headingOverflow'],m
                                assert not errors,errors
                                if width in (1440,390) and engine=='chromium':
                                    page.screenshot(path=str(out/f'{key}.png'),full_page=True,animations='disabled')
                                results.append({'key':key,**m})
                            except Exception as e:failures.append(f'{key}: {e}')
                            finally:page.close()
            browser.close()
finally:server.shutdown();server.server_close()
(out/'report.json').write_text(json.dumps({'results':results,'failures':failures,'limitations':['static no-JS test only','existing canonical styles unchanged','no physical iPhone or manual screen reader']},ensure_ascii=False,indent=2),encoding='utf-8')
if failures:raise SystemExit('\n'.join(failures))
assert len(results)==192
print('192 contextual editorial comparisons verified; visual approval and functional integration remain required.')
