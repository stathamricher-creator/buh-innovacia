"""Shared parallel pilot: native H264 against an actual captured glass stage.
No new renders, no per-frame GPU upload, no deployment. Viewport-specific
backdrop candidates only: prove numerical quality, actual motion and budget first.
"""
import base64,hashlib,io,json,math,os,re,statistics,subprocess,threading,zipfile
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from PIL import Image,ImageFilter,ImageChops,ImageStat
import numpy as np
from skimage.metrics import structural_similarity as ssim
from playwright.sync_api import sync_playwright
target=os.environ['TARGET'];root=Path.cwd();out=Path('direct-review');out.mkdir()
assets=root/('direct-assets-'+target);assets.mkdir()
pagefile={'accounting':'buhgalterskoe-obsluzhivanie.html','hr':'kadrovoe-obsluzhivanie.html','restore':'vosstanovlenie-ucheta.html','registration':'registraciya-ooo-ip.html'}[target]
def sha(b):return hashlib.sha256(b).hexdigest()
previous=zipfile.ZipFile(os.environ['PREVIOUS_DIRECT_ZIP']);previous_report=json.loads(previous.read('direct-review/report.json'));assert previous_report['target']==target
review=json.loads(Path('native-review.json').read_text());assert len(review['frames'])==36
frames=[]
for r in review['frames']:
 raw=(Path('frames')/f"frame-{r['frame']:03d}.png").read_bytes();assert sha(raw)==r['sha256']
 im=Image.open(io.BytesIO(raw));im.load();assert im.mode=='RGBA' and im.size==(896,896);frames.append(im)
def store(n,b):
 (assets/n).write_bytes(b);return './'+assets.name+'/'+n+'?v='+sha(b)[:12]
def include(n,b,kind):
 u=store(n,b);s='sha384-'+base64.b64encode(hashlib.sha384(b).digest()).decode()
 return f'<script src="{u}" defer integrity="{s}" crossorigin="anonymous"></script>' if kind=='js' else f'<link rel="stylesheet" href="{u}" integrity="{s}" crossorigin="anonymous">'
p=io.BytesIO();frames[-1].save(p,format='WEBP',quality=92,method=6,alpha_quality=100)
poster=store('poster.webp',p.getvalue())
css=b'''html[data-oi-capture] .oi-motion-wrap picture img{visibility:hidden!important}
.service-page .oi-motion-wrap>video.oi-direct-video{filter:none;visibility:hidden;pointer-events:none}
.service-page .oi-motion-wrap>picture[data-motion-state=playing]+video.oi-direct-video{visibility:visible}
.service-page .oi-motion-wrap>picture[data-motion-state=playing]>img{visibility:hidden}
/* Isolate the persistent glass header from expensive live backdrop sampling.
   Keep the authored face, rim and shadow; the opaque optical token is already
   part of the design system. Compare actual screenshots before acceptance. */
.service-page .topbar{background:var(--glass-face),var(--glass-solid);backdrop-filter:none;-webkit-backdrop-filter:none}
html.oi-theme-commit .service-page :is(.nav a,.icon-btn,.share-service,.btn,.copy-btn,.options label,.checklists label){transition:none!important}
html.oi-cv-ready .service-page-main>section:not(.service-hero){content-visibility:auto;contain-intrinsic-block-size:auto var(--oi-height)}
'''
css_tag=include('direct.css',css,'css')
js_tag=include('direct.js',Path('test/optical-service-recovery-v2.js').read_bytes(),'js')
theme=(root/'theme.js').read_text();old='if(canAnimate() && document.startViewTransition){';assert theme.count(old)==1
theme=theme.replace(old,"""if(document.body.classList.contains('service-page')){
      root.classList.add('oi-theme-commit');apply();
      requestAnimationFrame(()=>requestAnimationFrame(()=>root.classList.remove('oi-theme-commit')));
      return;
    }
    if(canAnimate() && document.startViewTransition){""")
theme+="""
;(()=>{
 const root=document.documentElement;
 if(!document.body.classList.contains('service-page')||!CSS.supports('content-visibility','auto'))return;
 const sections=[...document.querySelectorAll('.service-page-main>section:not(.service-hero)')];
 let pending=0;
 function prime(){
  root.classList.remove('oi-cv-ready');
  const before=document.documentElement.scrollHeight;
  for(const s of sections){
   const b=s.getBoundingClientRect(),c=getComputedStyle(s);
   const v=b.height-['paddingTop','paddingBottom','borderTopWidth','borderBottomWidth'].reduce((a,k)=>a+(parseFloat(c[k])||0),0);
   s.style.setProperty('--oi-height',Math.max(1,v)+'px');
  }
  root.classList.add('oi-cv-ready');
  const after=document.documentElement.scrollHeight;
  root.dataset.oiCvDelta=String(after-before);
  if(Math.abs(after-before)>2){root.classList.remove('oi-cv-ready');root.dataset.oiCv='rejected-layout'}
  else root.dataset.oiCv='accepted-layout';
 }
 const schedule=()=>{cancelAnimationFrame(pending);pending=requestAnimationFrame(prime)};
 if(document.readyState==='complete')schedule();else window.addEventListener('load',schedule,{once:true});
 window.addEventListener('resize',schedule);document.fonts.ready.then(schedule);
})();
"""
theme_tag=include('theme-local.js',theme.encode(),'js')
html=(root/pagefile).read_text()
assert html.count("img-src 'self' data:;")==1
doc=html.replace("img-src 'self' data:;","img-src 'self' data:; media-src 'self';",1)
doc,n=re.subn(r'<script\b[^>]*src="\./theme\.js[^"]*"[^>]*></script>',lambda _:theme_tag,doc);assert n==1
def document(video=''):
 attr=f' data-oi-direct="{video}"' if video else ''
 markup=f'<div class="oi-motion-wrap"><picture class="oi-native-art"{attr}><img class="oi-motion-art" src="{poster}" width="896" height="896" alt="" decoding="async" fetchpriority="high"></picture></div>'
 s,n=re.subn(r'<picture class="oi-native-art">.*?</picture>',lambda _:markup,doc);assert n==1
 return s.replace('</head>',css_tag+(js_tag if video else '')+'</head>',1)
docs={'capture':document()}
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(root),**kw)
 def log_message(self,*a):pass
 def do_GET(self):
  if self.path.startswith('/'+pagefile+'?') and self.path.split('?',1)[1] in docs:
   b=docs[self.path.split('?',1)[1]].encode();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b);return
  if self.path.startswith('/'+assets.name+'/') and self.path.split('?')[0].endswith('.mp4'):
   b=(assets/self.path.split('?')[0].rsplit('/',1)[1]).read_bytes();total=len(b);a=0;z=total-1;h=self.headers.get('Range')
   if h:
    m=re.fullmatch(r'bytes=(\d+)-(\d*)',h)
    if not m:self.send_error(416);return
    a=int(m[1]);z=min(z,int(m[2])) if m[2] else z
    if a>z:self.send_error(416);return
   self.send_response(206 if h else 200);self.send_header('Content-Type','video/mp4');self.send_header('Accept-Ranges','bytes');self.send_header('Content-Length',str(z-a+1))
   if h:self.send_header('Content-Range',f'bytes {a}-{z}/{total}')
   self.end_headers()
   try:self.wfile.write(b[a:z+1])
   except (BrokenPipeError,ConnectionResetError):pass
   return
  super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
url=base+'/'+pagefile
def ctx(browser,w,h,dpr,theme,mode='no-preference',js=True):
 c=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,color_scheme=theme,reduced_motion=mode,java_script_enabled=js,is_mobile=w<500,has_touch=w<500)
 c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
 return c
def encode(key,bg,csswidth):
 # Bake exactly the authored art and CSS drop shadow at this observed geometry.
 # Compare all encoded frames to their original composites at 896 pixels.
 seq=[];scale=896/csswidth
 for im in frames:
  shadow=Image.new('RGBA',(896,896),(0,58,177,0));mask=im.getchannel('A').filter(ImageFilter.GaussianBlur(8*scale)).point(lambda x:round(x*43/255))
  shifted=Image.new('L',(896,896));shifted.paste(mask,(0,round(10*scale)));shadow.putalpha(shifted)
  c=bg.copy();c.alpha_composite(shadow);c.alpha_composite(im);seq.append(np.asarray(c.convert('RGB')).copy())
 choice=None;reports=[]
 for crf in (17,16,15,14,18):
  n=f'{key}-crf{crf}.mp4';p=assets/n
  cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','896x896','-r','24','-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','slow','-crf',str(crf),'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-g','24','-movflags','+faststart',str(p)]
  proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
  for fr in seq:proc.stdin.write(fr.tobytes())
  proc.stdin.close();assert proc.wait()==0
  ff=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json',str(p)]))['streams'][0]
  assert ff['width']==ff['height']==896 and ff['nb_frames']=='36' and ff['avg_frame_rate']=='24/1'
  proc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-i',str(p),'-f','rawvideo','-pix_fmt','rgb24','pipe:1'],stdout=subprocess.PIPE)
  scores=[]
  for i,fr in enumerate(seq):
   b=proc.stdout.read(896*896*3);assert len(b)==896*896*3
   dec=np.frombuffer(b,dtype=np.uint8).reshape(896,896,3)
   x0,y0,x1,y1=frames[i].getchannel('A').getbbox();crop=(slice(y0,y1),slice(x0,x1))
   orig=fr[crop];decoded=dec[crop];mse=float(np.mean((orig.astype(np.float32)-decoded.astype(np.float32))**2))
   scores.append({'frame':i+1,'ssim':float(ssim(orig,decoded,data_range=255,channel_axis=2)),'psnr':float(10*math.log10(65025/max(mse,1e-12)))})
  assert proc.stdout.read(1)==b'' and proc.wait()==0
  r={'file':n,'bytes':p.stat().st_size,'sha256':sha(p.read_bytes()),'crf':crf,'min_ssim':min(s['ssim'] for s in scores),'min_psnr':min(s['psnr'] for s in scores),'frames':scores}
  r['pass']=r['bytes']<=240000 and r['min_ssim']>=.975 and r['min_psnr']>=34
  reports.append(r)
  if r['pass'] and (choice is None or r['bytes']<choice['bytes']):choice=r
  if r['pass']:break
 return choice,reports
probe="""()=>{window.__p={intervals:[],clicks:[],done:false};let t0=performance.now(),last=null;function tick(t){if(last!==null)window.__p.intervals.push(t-last);last=t;if(t-t0<5000)requestAnimationFrame(tick);else window.__p.done=true}requestAnimationFrame(tick);document.addEventListener('click',e=>{if(!e.target.closest('#theme'))return;let start=performance.now();requestAnimationFrame(()=>requestAnimationFrame(()=>window.__p.clicks.push(performance.now()-start)))},true)}"""
rows=[];fails=[];packs=[];violations=[]
try:
 with sync_playwright() as pw:
  browser=pw.webkit.launch()
  for w,h,dpr in ((390,844,3),(1440,900,2)):
   for theme in ('light','dark'):
    key=f'{target}-{w}-{theme}'
    c=ctx(browser,w,h,dpr,theme,'reduce')
    try:
     page=c.new_page();page.goto(url+'?capture',wait_until='load')
     pic=page.locator('.object-stage picture img');pic.evaluate('e=>e.decode()');pic.scroll_into_view_if_needed();box=pic.bounding_box();assert box and abs(box['width']-box['height'])<=2,box
     page.evaluate("()=>document.documentElement.dataset.oiCapture='true'")
     raw=page.screenshot(clip=box);bg=Image.open(io.BytesIO(raw)).convert('RGBA').resize((896,896),Image.Resampling.LANCZOS)
     bg.save(out/(key+'-backdrop.png'))
     old=next(x for x in previous_report['packs'] if x['key']==key)
     with Image.open(io.BytesIO(previous.read('direct-review/'+key+'-backdrop.png'))) as prior:
      d=sum(ImageStat.Stat(ImageChops.difference(prior.convert('RGB'),bg.convert('RGB'))).mean)/3
     if old['chosen'] and d==0:
      choice=old['chosen'];rs=old['encodes'];raw=previous.read('direct-assets-'+target+'/'+choice['file'])
      assert sha(raw)==choice['sha256'] and len(raw)==choice['bytes']<=240000
      assert choice['min_ssim']>=.975 and choice['min_psnr']>=34
      (assets/choice['file']).write_bytes(raw);reused=True
     else:choice,rs=encode(key,bg,box['width']);reused=False
     packs.append({'key':key,'chosen':choice,'encodes':rs,'reused':reused,'background_mean_delta':d})
     assert choice,'no candidate passed exact quality and byte floor'
     docs[key]=document('./'+assets.name+'/'+choice['file']+'?v='+choice['sha256'][:12])
    except Exception as e:
     fails.append({'key':key,'phase':'encoding','error':repr(e)});continue
    finally:c.close()
    for variant,repeat,visual,mode,js in [('baseline',i,False,'no-preference',True) for i in (1,2,3)]+[('baseline',4,True,'no-preference',True)]+[('direct',i,False,'no-preference',True) for i in (1,2,3)]+[('direct',4,True,'no-preference',True),('direct',5,False,'reduce',True),('direct',6,False,'reduce',False)]:
     ident=f'{key}-{variant}-{repeat}';c=ctx(browser,w,h,dpr,theme,mode,js);page=c.new_page();errors=[];requests=[]
     page.on('pageerror',lambda e:errors.append(str(e)))
     page.on('request',lambda r:requests.append(r.url) if '.mp4?' in r.url else None)
     try:
      page.goto(url+('?'+key if variant=='direct' else ''),wait_until='load');stage=page.locator('.object-stage')
      stage.scroll_into_view_if_needed();pic=stage.locator('picture img');pic.evaluate('e=>e.decode()')
      assert page.locator('h1').is_visible() and page.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1')
      if mode=='reduce':
       page.wait_for_timeout(300);assert not requests and pic.is_visible();rows.append({'key':ident,'mode':'poster'});continue
      page.evaluate(probe)
      if variant=='direct':
       if visual:page.screenshot(path=str(out/(ident+'-viewport-before.png')))
       state=stage.locator('picture');page.wait_for_function("()=>['playing','complete','unsupported','error','timeout'].includes(document.querySelector('[data-oi-direct]').dataset.motionState)",timeout=12000)
       assert state.get_attribute('data-motion-state')=='playing',state.get_attribute('data-motion-state')
       if visual:
        a=out/(ident+'-early.png');b=out/(ident+'-late.png');stage.screenshot(path=str(a));page.wait_for_timeout(600);stage.screenshot(path=str(b))
        with Image.open(a) as x,Image.open(b) as y:assert sum(ImageStat.Stat(ImageChops.difference(x.convert('RGB'),y.convert('RGB'))).mean)/3>.04
       page.wait_for_function("()=>document.querySelector('[data-oi-direct]').dataset.motionState==='complete'",timeout=8000)
       trace=json.loads(state.get_attribute('data-trace'));count=len(trace)
       if not visual:assert count>=18,count
       assert pic.is_visible() and stage.locator('video').count()==0 and len(set(requests))==1
      else:
       count=None;trace=[]
       if visual:page.screenshot(path=str(out/(ident+'-baseline-viewport.png')))
      page.wait_for_function('()=>window.__p.done',timeout=20000)
      geometry=page.evaluate("()=>({height:document.documentElement.scrollHeight,heading:document.querySelector('h1').getBoundingClientRect().toJSON(),cv:document.documentElement.dataset.oiCv||'unsupported',delta:document.documentElement.dataset.oiCvDelta||null})")
      prev=page.evaluate('()=>document.documentElement.dataset.theme');page.locator('#theme').click();page.wait_for_function('()=>window.__p.clicks.length===1')
      page.wait_for_function("()=>!document.documentElement.classList.contains('oi-theme-commit')")
      after=page.evaluate("()=>({height:document.documentElement.scrollHeight,heading:document.querySelector('h1').getBoundingClientRect().toJSON()})")
      assert abs(geometry['height']-after['height'])<=2,(geometry,after)
      if variant=='baseline' and visual:page.screenshot(path=str(out/(ident+'-baseline-theme-after.png')))
      if variant=='direct':
       assert abs(geometry['heading']['width']-after['heading']['width'])<=2,(geometry,after)
       if visual:
        stage.screenshot(path=str(out/(ident+'-theme-after.png')))
        page.screenshot(path=str(out/(ident+'-viewport-theme-after.png')))
      assert prev!=page.evaluate('()=>document.documentElement.dataset.theme') and not errors,errors
      raw=page.evaluate('()=>window.__p');s=sorted(raw['intervals']);assert len(s)>=10
      rows.append({'key':ident,'width':w,'theme':theme,'mode':variant,'repeat':repeat,'visual':visual,'frames':count,'trace':trace,'p95_ms':s[math.ceil(.95*len(s))-1],'long_frame_ratio':sum(x>25 for x in s)/len(s),'interaction_ms':raw['clicks'][0],'requests':requests,'raw':raw,'geometry':geometry,'after_theme_geometry':after})
     except Exception as e:fails.append({'key':ident,'phase':'browser','error':repr(e)})
     finally:c.close()
  browser.close()
finally:server.shutdown();server.server_close()
groups=[]
for w in (390,1440):
 for theme in ('light','dark'):
  group={'width':w,'theme':theme,'metrics':{}}
  for v in ('baseline','direct'):
   rr=[r for r in rows if r.get('width')==w and r.get('theme')==theme and r['mode']==v and not r['visual']]
   if len(rr)!=3:continue
   group['metrics'][v]={k:statistics.median(r[k] for r in rr) for k in ('p95_ms','long_frame_ratio','interaction_ms')}
  b=group['metrics'].get('baseline');d=group['metrics'].get('direct')
  if b and d:
   for k in d:
    allowance=max(5,b[k]*.15) if k=='p95_ms' else .05 if k=='long_frame_ratio' else max(50,b[k]*.15)
    if d[k]>b[k]+allowance or (k=='interaction_ms' and d[k]>200):violations.append({'width':w,'theme':theme,'metric':k,'baseline':b[k],'candidate':d[k]})
  groups.append(group)
(out/'report.json').write_text(json.dumps({'target':target,'packs':packs,'results':rows,'failures':fails,'groups':groups,'violations':violations,'limits':['experimental viewport-specific background, seam and cross-viewport visual review required','no production change, original frames unchanged; solid optical topbar candidate requires comparative visual review','strict frame, quality and 240000 byte floors']},indent=2))
assert len(rows)==40 and not fails and not violations,(fails,violations)
