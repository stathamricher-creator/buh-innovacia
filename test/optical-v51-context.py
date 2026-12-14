"""Compare exact existing home hero with a non-production candidate using native Cycles v5.1 static render.
Run via CI; source files are not changed. The HTTP server only binds localhost.
"""
from pathlib import Path
import os,json,threading,io,zipfile,hashlib
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from PIL import Image

root=Path(__file__).resolve().parents[1]
out=root/'.optical-v51-context';out.mkdir(exist_ok=True)
archives={'desktop':('V51_DESKTOP','0b96d06f9c859cdcfbbea4b001b1f996d7749bab3539fba27ef545557a586404'),'mobile':('V51_MOBILE','81d753adc850950fbdd58a0ea3bd2a9ade1ad3421db9f63f894835ed797f50d3')}
for target,(env,digest) in archives.items():
    archive=Path(os.environ[env])
    assert hashlib.sha256(archive.read_bytes()).hexdigest()==digest
    with zipfile.ZipFile(archive) as z:
        manifest=json.loads(z.read('manifest.json'))
        assert manifest['target']==target and manifest['origin']['head']=='59d08eafe322468f8f83e378022fe7eab43a0db1'
        for n,v in manifest['outputs'].items():
            b=z.read(n);assert len(b)==v['bytes'] and hashlib.sha256(b).hexdigest()==v['sha256']
        im=Image.open(io.BytesIO(z.read('scene.png')));im.load()
        assert im.size==(1600,1600) and im.mode=='RGBA'
        for size in (384,768,1200):
            im.resize((size,size),Image.Resampling.LANCZOS).save(out/f'{target}-{size}.webp',quality=94,method=6,alpha_quality=100)
html=(root/'index.html').read_text(encoding='utf-8')
assert html.count('<figure class="hero-scene"')==1
start=html.index('<figure class="hero-scene"')
end=html.index('</figure>',start)+len('</figure>')
candidate=html[:start]+'''<figure class="hero-scene" id="scene" aria-label="Документы объединяются в финансовый отчёт">
<div class="studio oi-preview" aria-hidden="true"><picture><source media="(max-width: 760px)" srcset=".optical-v51-context/mobile-384.webp 384w, .optical-v51-context/mobile-768.webp 768w, .optical-v51-context/mobile-1200.webp 1200w" sizes="90vw"><img src=".optical-v51-context/desktop-768.webp" srcset=".optical-v51-context/desktop-384.webp 384w, .optical-v51-context/desktop-768.webp 768w, .optical-v51-context/desktop-1200.webp 1200w" sizes="48vw" width="1200" height="1200" alt="" fetchpriority="high"></picture></div></figure>'''+html[end:]
candidate=candidate.replace('</head>','<link rel="stylesheet" href=".optical-v51-context/preview.css"></head>',1)
(out/'preview.css').write_text('.hero-scene .oi-preview{display:grid;place-items:center;overflow:visible}.hero-scene .oi-preview picture{display:grid;place-items:center;width:100%;height:100%;min-width:0}.hero-scene .oi-preview img{display:block;width:100%;height:100%;object-fit:contain;position:static;transform:none}.hero-scene .oi-preview{background:none;box-shadow:none}')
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
            for width,height in ((1920,1080),(1440,900),(768,1024),(390,844),(320,740)):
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
                            if variant=='candidate':assert ('mobile-' if width<=760 else 'desktop-') in data['image']['src'],data
                            assert not errors,errors
                            page.screenshot(path=str(out/f'{key}.png'),animations='disabled')
                            results.append({'key':key,**data})
                        except Exception as e:failures.append(f'{key}: {e}')
                        finally:page.close()
            browser.close()
finally:server.shutdown();server.server_close()
(out/'report.json').write_text(json.dumps({'results':results,'failures':failures,'limitations':['static no-JS comparison with corrected native desktop/mobile v5.1; not motion acceptance','no production asset or HTML changes','physical iPhone and motion evaluation pending']},indent=2))
if failures:raise SystemExit('\n'.join(failures))
assert len(results)==40
print('40 v5.1 static contextual hero comparisons verified; visual approval still required.')
