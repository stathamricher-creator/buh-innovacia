"""Inventory real 2.0 and integrated candidate pages and compare native desktop/mobile hero.
Only isolated checkouts/test responses; no production edits or CSP relaxation.
"""
import base64,hashlib,io,json,os,threading,zipfile
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from PIL import Image
baseline=Path(os.environ['BASELINE_ROOT']).resolve()
candidate=Path(os.environ['CANDIDATE_ROOT']).resolve()
out=Path(os.environ['ART_REVIEW_OUT']).resolve();out.mkdir(parents=True,exist_ok=True)
preview=candidate/'.oi-instrument-review';preview.mkdir(exist_ok=True)
for target in ('desktop','mobile'):
    with zipfile.ZipFile(os.environ[target.upper()+'_ARCHIVE']) as z:
        native=z.read('scene.png');im=Image.open(io.BytesIO(native));im.load()
        assert im.size==(1600,1600) and im.mode=='RGBA'
        for width in (640,1200):
            im.resize((width,width),Image.Resampling.LANCZOS).save(preview/f'{target}-{width}.webp',quality=94,method=6,alpha_quality=100)
        assert hashlib.sha256(native).hexdigest()==json.loads(z.read('validation.json'))['sha256']
css=b'.hero-scene .oi-preview{display:grid;place-items:center;overflow:visible;background:none;box-shadow:none}.hero-scene .oi-preview picture{display:contents}.hero-scene .oi-preview img{display:block;width:100%;height:100%;object-fit:contain;position:static;transform:none}'
(preview/'preview.css').write_bytes(css)
digest=base64.b64encode(hashlib.sha384(css).digest()).decode()
html=(candidate/'index.html').read_text(encoding='utf-8')
start=html.index('<figure class="hero-scene"')
end=html.index('</figure>',start)+len('</figure>')
hero=html[:start]+'''<figure class="hero-scene" id="scene" aria-label="Документы объединяются в финансовый отчёт"><div class="studio oi-preview" aria-hidden="true"><picture><source media="(max-width:760px)" srcset="./.oi-instrument-review/mobile-640.webp 640w, ./.oi-instrument-review/mobile-1200.webp 1200w" sizes="90vw"><img src="./.oi-instrument-review/desktop-1200.webp" srcset="./.oi-instrument-review/desktop-640.webp 640w, ./.oi-instrument-review/desktop-1200.webp 1200w" sizes="48vw" width="1200" height="1200" alt="" fetchpriority="high"></picture></div></figure>'''+html[end:]
hero=hero.replace('</head>',f'<link rel="stylesheet" href="./.oi-instrument-review/preview.css" crossorigin="anonymous" integrity="sha384-{digest}"></head>',1)
def serve(root):
    def handler(*args,**kwargs):return SimpleHTTPRequestHandler(*args,directory=str(root),**kwargs)
    s=ThreadingHTTPServer(('127.0.0.1',0),handler)
    threading.Thread(target=s.serve_forever,daemon=True).start();return s
servers={'baseline':serve(baseline),'candidate':serve(candidate)}
pages=sorted(p.name for p in baseline.glob('*.html'));assert len(pages)==8,pages
assert pages==sorted(p.name for p in candidate.glob('*.html'))
widths=((320,740,1),(390,844,3),(768,1024,1),(820,1180,1),(1024,768,1),(1440,900,1))
results=[];failures=[]
try:
 with sync_playwright() as pw:
  for engine in ('chromium','webkit'):
   browser=getattr(pw,engine).launch()
   for width,height,dpr in widths:
    for theme in ('light','dark'):
     for variant in ('baseline','candidate','instrument'):
      root=baseline if variant=='baseline' else candidate
      origin=f'http://127.0.0.1:{servers["baseline" if variant=="baseline" else "candidate"].server_port}'
      for filename in (['index.html'] if variant=='instrument' else pages):
       key=f'{engine}-{width}-{theme}-{variant}-{filename}'
       ctx=browser.new_context(viewport={'width':width,'height':height},device_scale_factor=dpr,color_scheme=theme,java_script_enabled=False,reduced_motion='reduce')
       page=ctx.new_page();errors=[]
       page.on('pageerror',lambda e:errors.append(str(e)))
       url=origin+'/'+filename
       doc=(hero if variant=='instrument' else (root/filename).read_text(encoding='utf-8')).replace('data-theme="light"',f'data-theme="{theme}"',1)
       page.route(url,lambda route:route.fulfill(status=200,content_type='text/html; charset=utf-8',body=doc))
       try:
        page.goto(url,wait_until='load');page.evaluate('document.fonts.ready')
        data=page.evaluate("""()=>{const r=e=>{let b=e.getBoundingClientRect();return {x:b.x,y:b.y,w:b.width,h:b.height,right:b.right}};const im=document.querySelector('.hero-scene .studio img');return {overflow:document.documentElement.scrollWidth-innerWidth,theme:document.documentElement.dataset.theme,headings:[...document.querySelectorAll('h1,h2')].filter(e=>e.getBoundingClientRect().width>2).map(e=>({text:e.textContent.trim(),...r(e)})),sections:[...document.querySelectorAll('main section, main>article')].map(e=>({id:e.id,classes:e.className,...r(e)})),actions:[...document.querySelectorAll('.hero .actions a,.hero .actions button')].map(r),image:im?{loaded:im.complete&&im.naturalWidth>0,src:im.currentSrc,geometry:r(im)}:null,header:r(document.querySelector('header'))}}""")
        assert data['overflow']<=1 and not errors and data['theme']==theme,(data,errors)
        if filename=='index.html':
         assert data['image']['loaded'] and all(a['h']>=44 and a['x']>=-1 and a['right']<=width+1 for a in data['actions']),data
         if variant=='instrument':assert ('mobile-' if width<=760 else 'desktop-') in data['image']['src'],data
        if width in (390,1440):
         page.screenshot(path=str(out/f'{key}-viewport.png'),animations='disabled')
         if variant!='instrument':
          # WebKit's image encoder caps each physical dimension at 32767px.
          # Preserve the complete page at the original DPR, with contiguous
          # document clips when the full physical height exceeds the cap.
          scroll_height=page.evaluate('()=>document.documentElement.scrollHeight')
          if scroll_height*dpr<=32000:
           page.screenshot(path=str(out/f'{key}-full.png'),full_page=True,animations='disabled')
          else:
           step=min(8000,int(30000/dpr))
           captures=[]
           for y in range(0,scroll_height,step):
            h=min(step,scroll_height-y)
            name=f'{key}-slice-{y:06d}.png'
            page.screenshot(path=str(out/name),full_page=True,clip={'x':0,'y':y,'width':width,'height':h},animations='disabled')
            captures.append({'file':name,'document_y':y,'height_css_px':h,'dpr':dpr})
           data['full_page_slices']=captures
        results.append({'key':key,**data})
       except Exception as e:failures.append({'key':key,'error':str(e)})
       finally:ctx.close()
   browser.close()
finally:
 for s in servers.values():s.shutdown();s.server_close()
(out/'report.json').write_text(json.dumps({'results':results,'failures':failures,'limitations':['static no-JS inventory; visual acceptance and motion remain separate','browser geometry does not establish physical-device performance','candidate hero test only, not production']},ensure_ascii=False,indent=2))
if failures:raise SystemExit(str(failures))
assert len(results)==408,len(results)
print('408 static composition checks; visual inspection still required.')
