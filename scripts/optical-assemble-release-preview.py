"""Assemble a single static release preview from exact already reviewed assets.
No release approval; no runtime changes to branch, no production deployment.
"""
import os,json,hashlib,base64,re,zipfile,shutil,io,subprocess
from pathlib import Path
from PIL import Image
root=Path.cwd();out=Path('release-preview');out.mkdir()
def sha(b):return hashlib.sha256(b).hexdigest()
# Public static file set only; do not export repo history, native vault or server secrets.
pages=['index.html','buhgalterskoe-obsluzhivanie.html','kadrovoe-obsluzhivanie.html','upravlencheskiy-uchet.html','vosstanovlenie-ucheta.html','registraciya-ooo-ip.html','privacy.html','consent.html']
for p in root.iterdir():
 if p.is_file() and (p.name in pages or p.suffix in ('.js','.css','.woff2','.woff','.ico') or p.name in ('robots.txt','sitemap.xml','.nojekyll')):shutil.copy2(p,out/p.name)
for folder in ('media','fonts'):
 if Path(folder).is_dir():shutil.copytree(folder,out/folder)
assets=out/'media'/'oi3-preview';assets.mkdir()
manifest=[]
def asset(n,b,source):
 path=assets/n;path.write_bytes(b);digest=sha(b);manifest.append({'file':str(path.relative_to(out)),'bytes':len(b),'sha256':digest,'source':source})
 return './media/oi3-preview/'+n+'?v='+digest[:12]
def include(n,b,kind):
 (out/n).write_bytes(b);digest=sha(b);s='sha384-'+base64.b64encode(hashlib.sha384(b).digest()).decode()
 return f'<script src="./{n}?v={digest[:12]}" defer crossorigin="anonymous" integrity="{s}"></script>' if kind=='js' else f'<link rel="stylesheet" href="./{n}?v={digest[:12]}" crossorigin="anonymous" integrity="{s}">'
def write_page(name,doc):
 # Preview must not be indexed, and never modifies a canonical public page.
 doc=doc.replace('</head>','<meta name="robots" content="noindex,nofollow"></head>',1)
 (out/name).write_text(doc)
packs=Path(os.environ['PACK_ROOT'])
with zipfile.ZipFile(packs/'hero.zip') as z:
 v=json.loads(z.read('validation.json'));assert len(v['frames'])==48
 urls={};posters={}
 for w in (640,896,1024):
  for suffix in ('','-poster'):
   name=f'hero-v8-{w}{suffix}.webp';raw=z.read(name)
   with Image.open(io.BytesIO(raw)) as im:
    assert im.size==(w,w)
    if not suffix:assert im.n_frames>=24 and im.info.get('loop')==1
   (posters if suffix else urls)[w]=asset(name,raw,16740345140)
html=(out/'index.html').read_text()
start=html.index('<figure class="hero-scene"');end=html.index('</figure>',start)+9;old=html[start:end]
button=old[old.index('<button type="button" id="replay"'):old.index('</button>')+9]
ring='<svg class="oi-aperture-ring" viewBox="0 0 840 720" aria-hidden="true" fill="none"><g transform="rotate(-24 420 360)"><ellipse cx="420" cy="360" rx="370" ry="226" stroke="currentColor" stroke-opacity=".28"/><path d="M50 360a370 226 0 0 1 270-217M790 360a370 226 0 0 1-270 217" stroke="currentColor" stroke-opacity=".78" stroke-width="1.8" stroke-linecap="round"/><circle cx="50" cy="360" r="5" fill="currentColor" stroke="white" stroke-width="2"/><circle cx="790" cy="360" r="5" fill="currentColor" stroke="white" stroke-width="2"/></g></svg>'
markup='<figure class="hero-scene interactive oi-v8-candidate" id="scene" data-oi-native-hero="true" aria-label="Документы объединяются в финансовый отчёт"><div class="oi-native-hero" aria-hidden="true" '+' '.join(f'data-motion{w}="{u}"' for w,u in urls.items())+'>'
markup+=ring+f'<img class="oi-hero-art oi-hero-poster" src="{posters[640]}" srcset="{posters[640]} 640w, {posters[896]} 896w, {posters[1024]} 1024w" sizes="(max-width:900px) 445px, 640px" width="640" height="640" alt="" fetchpriority="high"></div>'+button+'</figure>'
html=html[:start]+markup+html[end:]
html,n=re.subn(r'<script\b[^>]*src="\./folio\.js[^"]*"[^>]*></script>','',html);assert n==1
html=html.replace('</head>',include('oi3-preview-hero.js',(root/'test/optical-v8-motion-controller.js').read_bytes(),'js')+include('oi3-preview-hero.css',(root/'test/optical-v8-motion-controller.css').read_bytes(),'css')+'</head>',1)
write_page('index.html',html)
# All four reviewed WebP sequences are deliberately included in this preview.
# Known WebKit performance failures remain release blockers. D03 remains canonical.
targets={'accounting':(pages[1],16740293532),'hr':(pages[2],16742206379),'restore':(pages[4],16742300574),'registration':(pages[5],16741382399)}
for target,(name,source) in targets.items():
 with zipfile.ZipFile(packs/(target+'.zip')) as z:
  m=json.loads(z.read('report.json'));assert m['target']==target and len(m['frames'])==36
  urls={};posters={}
  for w in (384,640,896):
   r=next(r for r in m['transports'] if r['width']==w and r['quality']==92 and r['minimize_size'])
   raw=z.read(r['file']);assert sha(raw)==r['sha256'] and len(raw)==r['bytes'];urls[w]=asset(r['file'],raw,source)
   n=f'{target}-{w}-poster.webp';posters[w]=asset(n,z.read(n),source)
  markup='<div class="oi-motion-wrap"><picture class="oi-native-art" '+' '.join(f'data-motion{w}="{u}"' for w,u in urls.items())+'>'
  markup+=f'<source media="(max-width:480px) and (max-resolution:1.5dppx)" srcset="{posters[384]}"><img class="oi-motion-art" src="{posters[896]}" width="896" height="896" alt="" decoding="async" fetchpriority="high"></picture></div>'
  html,n=re.subn(r'<picture class="oi-native-art">.*?</picture>',lambda _:markup,(out/name).read_text());assert n==1
  write_page(name,html)
for name in (pages[3],*pages[-2:]):write_page(name,(out/name).read_text())
(out/'PREVIEW-README.txt').write_text('Optical Intelligence 3.0 — интегрированный предпросмотр, НЕ публикация.\nЗапустите в папке release-preview: python3 -m http.server 8000\nОткройте http://localhost:8000/index.html\nВсе восемь страниц; Hero V8, пять сцен услуг, финансовый интерфейс.\nИзвестные ограничения: четыре WebP сцены не прошли бюджет Safari; Hero V8 требует финальной интеграции и сравнения; реальные iPhone, формы сервера и итоговые метрики не подтверждены. Старый Canvas сохранён в исходной ветке, в этом предпросмотре используется статический fallback. 61/104, не релиз.\n')
(out/'preview-manifest.json').write_text(json.dumps({'status':'PRIVATE PREVIEW / NOT RELEASE ACCEPTED','base':os.environ['GITHUB_SHA'],'pages':pages,'assets':manifest,'known_blockers':['four WebKit WebP performance failures','accounting packed video WebKit 14–16 frames vs >=18','hero resource budget and runtime fallback integration','final full-site regression and physical iPhone unavailable']},indent=2))
assert all((out/p).exists() for p in pages)
print('Assembled eight actual static pages, all six motion scenes,',len(manifest),'new authenticated assets')
