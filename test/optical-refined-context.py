"""Compare exact existing home hero with a non-production candidate using native Cycles final motion frame.
Run via CI; source files are not changed. The HTTP server only binds localhost.
"""
from pathlib import Path
import os,json,threading,io,zipfile,hashlib
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from PIL import Image

root=Path(__file__).resolve().parents[1]
out=root/'.optical-refined-context';out.mkdir(exist_ok=True)
archive=Path(os.environ['ASSEMBLY_ARCHIVE'])
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='9c0e0e2ab0775d3ce932e7303d2174476d4703ca58efc72ef9a3d12318363e96'
with zipfile.ZipFile(archive) as z:
    im=Image.open(io.BytesIO(z.read('frame-048.png')));im.load()
    assert im.size==(768,768) and im.mode=='RGBA'
    for size in (384,768):
        im.resize((size,size),Image.Resampling.LANCZOS).save(out/f'assembly-{size}.webp',quality=94)
html=(root/'index.html').read_text(encoding='utf-8')
assert html.count('<figure class="hero-scene"')==1
start=html.index('<figure class="hero-scene"')
end=html.index('</figure>',start)+len('</figure>')
candidate=html[:start]+'''<figure class="hero-scene" id="scene" aria-label="Документы объединяются в финансовый отчёт">
<div class="studio oi-preview" aria-hidden="true"><img src=".optical-refined-context/assembly-768.webp" srcset=".optical-refined-context/assembly-384.webp 384w, .optical-refined-context/assembly-768.webp 768w" sizes="(max-width: 760px) 90vw, 48vw" width="768" height="768" alt="" fetchpriority="high"></div></figure>'''+html[end:]
candidate=candidate.replace('</head>','<link rel="stylesheet" href=".optical-refined-context/preview.css"></head>',1)
(out/'preview.css').write_text('.hero-scene .oi-preview{display:grid;place-items:center;overflow:visible}.hero-scene .oi-preview img{display:block;width:100%;height:100%;object-fit:contain;position:static;transform:none}.hero-scene .oi-preview{background:none;box-shadow:none}')
# Do not relax CSP or edit original asset integrity. Theme override affects only
# test copies with JS off, preserving the existing no-JS landing baseline.
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw):super().__init__(*a,directory=str(root),**kw)
    def do_GET(self):
        if self.path.startswith('/comparison/'):
            _,_,variant,theme=self.path.split('/')
            assert variant in ('baseline','candidate') and theme in ('light','dark')
            doc=(html if variant=='baseline' else candidate).replace('data-theme="light"',f'data-theme="{theme}"',1)
            self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.end_headers();self.wfile.write(doc.encode());return
        super().do_GET()
# Use route.fulfill at root URL so relative asset paths and the existing CSP
# remain valid; baseline and candidate HTML are test responses only.
server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/index.html'
results=[];failures=[]
try:
    with sync_playwright() as pw:
        for engine in ('chromium','webkit'):
            browser=getattr(pw,engine).launch()
            for width,height in ((1440,900),(768,1024),(390,844),(320,740)):
                for theme in ('light','dark'):
                    for variant in ('baseline','candidate'):
                        key=f'{engine}-{width}-{theme}-{variant}'
                        page=browser.new_page(viewport={'width':width,'height':height},color_scheme=theme,java_script_enabled=False)
                        errors=[]
                        page.on('pageerror',lambda e: errors.append(str(e)))
                        doc=(html if variant=='baseline' else candidate).replace('data-theme="light"',f'data-theme="{theme}"',1)
                        page.route(url,lambda route:route.fulfill(status=200,content_type='text/html; charset=utf-8',body=doc))
                        try:
                            page.goto(url,wait_until='load')
                            page.evaluate('document.fonts.ready')
                            data=page.evaluate("""()=>{const r=e=>{let b=e.getBoundingClientRect();return {x:b.x,y:b.y,w:b.width,h:b.height,right:b.right}};
                              let im=document.querySelector('.hero-scene .studio img');
                              return {scrollWidth:document.documentElement.scrollWidth,hero:r(document.querySelector('.hero')),copy:r(document.querySelector('.hero-copy')),scene:r(document.querySelector('.hero-scene')),actions:[...document.querySelectorAll('.hero .actions a')].map(r),image:{loaded:im.complete&&im.naturalWidth>0,src:im.currentSrc},font: getComputedStyle(document.querySelector('h1')).fontFamily}}""")
                            assert data['scrollWidth']<=width+1 and data['image']['loaded'],data
                            assert all(b['w']>0 and b['h']>0 and b['x']>=-1 and b['right']<=width+1 for b in [data['copy'],data['scene'],*data['actions']]),data
                            assert all(b['h']>=44 for b in data['actions']),data
                            assert not errors,errors
                            page.screenshot(path=str(out/f'{key}.png'),animations='disabled')
                            results.append({'key':key,**data})
                        except Exception as e:failures.append(f'{key}: {e}')
                        finally:page.close()
            browser.close()
finally:server.shutdown();server.server_close()
(out/'report.json').write_text(json.dumps({'results':results,'failures':failures,'limitations':['static no-JS comparison of exact final native motion frame only; no upscaling','no production asset or HTML changes','physical iPhone and motion evaluation pending']},indent=2))
if failures:raise SystemExit('\n'.join(failures))
assert len(results)==32
print('32 refined final-frame contextual hero comparisons verified; visual approval still required.')
