"""C05 desktop visual decision gate: real native keyframes, identical copy, no production changes."""
from pathlib import Path
import os,json,threading,io,zipfile,hashlib
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
from PIL import Image
root=Path(__file__).resolve().parents[1]
out=root/'.optical-v8-context';out.mkdir(exist_ok=True)
archive=Path(os.environ['V8_ARCHIVE'])
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='89d9fb5a42773019b287acaaff4e6b1de32e76207a9967e1ab40570bc655ad44'
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    settings=json.loads(z.read('settings.json'));v=json.loads(z.read('validation.json'))
    assert settings['engine']=='CYCLES' and settings['rendered_frames']==[1,24,48] and len(settings['evaluated_bounds'])==48
    for f in (1,24,48):
        raw=z.read(f'frame-{f:03d}.png')
        assert hashlib.sha256(raw).hexdigest()==next(r['sha256'] for r in v['frames'] if r['frame']==f)
        im=Image.open(io.BytesIO(raw));im.load();assert im.mode=='RGBA' and im.size==(1024,1024)
        assert im.getchannel('A').getextrema()==(0,255)
        im.save(out/f'frame-{f:03d}.webp',quality=94,method=6,alpha_quality=100)
html=(root/'index.html').read_text(encoding='utf-8')
assert html.count('<figure class="hero-scene"')==1
start=html.index('<figure class="hero-scene"');end=html.index('</figure>',start)+len('</figure>')
(out/'preview.css').write_text('.hero-scene .oi-preview{display:grid;place-items:center;overflow:visible;background:none;box-shadow:none}.hero-scene .oi-preview img{display:block;width:100%;height:100%;object-fit:contain;position:static;transform:none}')
def document(variant,theme):
    doc=html
    if variant!='baseline':
        doc=html[:start]+f'<figure class="hero-scene" id="scene" aria-label="Документы объединяются в финансовый отчёт"><div class="studio oi-preview" aria-hidden="true"><img src=".optical-v8-context/{variant}.webp" width="1024" height="1024" alt="" fetchpriority="high"></div></figure>'+html[end:]
        doc=doc.replace('</head>','<link rel="stylesheet" href=".optical-v8-context/preview.css"></head>',1)
    return doc.replace('data-theme="light"',f'data-theme="{theme}"',1)
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw):super().__init__(*a,directory=str(root),**kw)
    def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/index.html'
results=[];failures=[]
try:
    with sync_playwright() as pw:
        for engine in ('chromium','webkit'):
            browser=getattr(pw,engine).launch()
            for width,height in ((1920,1080),(1440,900),(1280,800)):
                for theme in ('light','dark'):
                    for variant in ('baseline','frame-001','frame-024','frame-048'):
                        key=f'{engine}-{width}-{theme}-{variant}'
                        page=browser.new_page(viewport={'width':width,'height':height},color_scheme=theme,java_script_enabled=False)
                        errors=[]
                        page.on('pageerror',lambda e: errors.append(str(e)))
                        page.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('Content Security Policy' in m.text or 'integrity' in m.text.lower()) else None)
                        doc=document(variant,theme)
                        page.route('**/*',lambda route:route.fulfill(status=200,content_type='text/html; charset=utf-8',body=doc) if route.request.url==url else (route.continue_() if route.request.url.startswith(url.rsplit('/',1)[0]+'/') else route.abort()))
                        try:
                            page.goto(url,wait_until='load');page.evaluate('document.fonts.ready')
                            page.locator('.hero-scene .studio img').evaluate('e=>e.decode()')
                            data=page.evaluate("""()=>{const r=e=>{let b=e.getBoundingClientRect();return {x:b.x,y:b.y,w:b.width,h:b.height,right:b.right,bottom:b.bottom}};let im=document.querySelector('.hero-scene .studio img');return {scrollWidth:document.documentElement.scrollWidth,copy:r(document.querySelector('.hero-copy')),scene:r(document.querySelector('.hero-scene')),actions:[...document.querySelectorAll('.hero .actions a')].map(r),image:{loaded:im.complete&&im.naturalWidth>0,src:im.currentSrc},heading:document.querySelector('h1').textContent}}""")
                            assert data['scrollWidth']<=width+1 and data['image']['loaded'],data
                            assert all(b['w']>0 and b['h']>0 and b['x']>=-1 and b['right']<=width+1 for b in [data['copy'],data['scene'],*data['actions']]),data
                            assert all(b['h']>=44 for b in data['actions']),data
                            if variant!='baseline':assert data['image']['src'].endswith(variant+'.webp'),data
                            assert not errors,errors
                            page.screenshot(path=str(out/f'{key}.png'),animations='disabled')
                            assert all('Refused to apply a stylesheet because its hash' in e and 'Content Security Policy' in e for e in errors),errors
                            results.append({'key':key,**data,'capture_diagnostics':errors})
                        except Exception as e:failures.append({'key':key,'error':str(e)})
                        finally:page.close()
            browser.close()
finally:server.shutdown();server.server_close()
(out/'report.json').write_text(json.dumps({'results':results,'failures':failures,'limitations':['static keyframes only, not full motion or final acceptance','desktop-only pilot, no mobile claim','no production changes']},indent=2))
assert len(results)==48 and not failures,failures
print('48 native v8 desktop contextual comparisons; full motion depends on visual review.')
