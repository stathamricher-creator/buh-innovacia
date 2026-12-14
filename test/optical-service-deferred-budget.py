"""J03 targeted release gate: same native q92 motion, defer until real poster and load.
No runtime commits, budget waiver, physical FPS or field CWV claims.
Paired current canonical service vs exact candidate. 3 cold repeats per group,
plus separate early interaction. Per-response pacing is a lab proxy, not 4G.
"""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
from PIL import Image
import os,json,hashlib,base64,re,threading,statistics,math,time,io
root=Path.cwd();out=Path(os.environ['OUT']);out.mkdir(parents=True,exist_ok=True)
target=os.environ['TARGET'];engine=os.environ['ENGINE'];pack=Path(os.environ['PACK_DIR'])
pagefile={'accounting':'buhgalterskoe-obsluzhivanie.html','hr':'kadrovoe-obsluzhivanie.html','restore':'vosstanovlenie-ucheta.html','registration':'registraciya-ooo-ip.html'}[target]
budgets=json.loads((root/'docs/optical-lab/vitals-budgets.json').read_text())
manifest=json.loads((pack/'report.json').read_text());assert manifest['target']==target and len(manifest['frames'])==36
def sha(b):return hashlib.sha256(b).hexdigest()
dest=root/('.oi-deferred-'+target);dest.mkdir(exist_ok=True)
urls={};posters={};sizes={}
for w in (384,640,896):
 r=next(r for r in manifest['transports'] if r['width']==w and r['quality']==92 and r['minimize_size'])
 raw=(pack/r['file']).read_bytes();assert len(raw)==r['bytes'] and sha(raw)==r['sha256']
 (dest/r['file']).write_bytes(raw);urls[w]='./'+dest.name+'/'+r['file']+'?v='+sha(raw)[:12];sizes[w]=len(raw)
 n=f'{target}-{w}-poster.webp';raw=(pack/n).read_bytes()
 with Image.open(io.BytesIO(raw)) as im:assert im.size==(w,w)
 (dest/n).write_bytes(raw);posters[w]='./'+dest.name+'/'+n+'?v='+sha(raw)[:12]
base_js=(root/'site.js').read_text()
def replace(s,a,b):
 assert s.count(a)==1,a
 return s.replace(a,b,1)
candidate_js=replace(base_js,"let visible=false,started=false,token=0,active=null,observer=null,stopTimer=0;","let visible=false,started=false,token=0,active=null,observer=null,stopTimer=0;\n  let ready=picture.dataset.motionDeferred!=='true';")
candidate_js=replace(candidate_js,"if(started||!poster.complete||!poster.naturalWidth)return;","if(!ready||started||!poster.complete||!poster.naturalWidth)return;")
candidate_js=replace(candidate_js,"img.decoding='async';active=img;","img.decoding='async';if(picture.dataset.motionDeferred==='true')img.fetchPriority='low';active=img;")
candidate_js=replace(candidate_js,"  poster.addEventListener('load',update);","""  // Do not request optional animation before the static poster has decoded
  // and the initial document has finished loading and painted twice.
  if(!ready){
    const release=async()=>{
      try{await poster.decode()}catch{return}
      requestAnimationFrame(()=>requestAnimationFrame(()=>{ready=true;update()}));
    };
    if(document.readyState==='complete')release();
    else window.addEventListener('load',release,{once:true});
  }
  poster.addEventListener('load',update);""")
jsbytes=candidate_js.encode();(dest/'site-deferred.js').write_bytes(jsbytes)
script_sri='sha384-'+base64.b64encode(hashlib.sha384(jsbytes).digest()).decode()
html=(root/pagefile).read_text();pattern=r'<picture class="oi-native-art">.*?</picture>'
assert len(re.findall(pattern,html))==1
markup='<div class="oi-motion-wrap"><picture class="oi-native-art" data-motion-deferred="true" '+' '.join(f'data-motion{w}="{u}"' for w,u in urls.items())+'>'
markup+=f'<source media="(max-width:480px) and (max-resolution:1.5dppx)" srcset="{posters[384]}"><img class="oi-motion-art" src="{posters[896]}" width="896" height="896" alt="" decoding="async" fetchpriority="high"></picture></div>'
candidate=re.sub(pattern,lambda _:markup,html)
candidate,n=re.subn(r'<script\b[^>]*src="\./site\.js[^"]*"[^>]*></script>',lambda _:f'<script src="./{dest.name}/site-deferred.js?v={sha(jsbytes)[:12]}" defer crossorigin="anonymous" integrity="{script_sri}"></script>',candidate);assert n==1
(out/'candidate.html').write_text(candidate);(out/'site-deferred.js').write_bytes(jsbytes)
# Both versions served by the same server. Shape each large image/script/style/font
# response at 200000 B/s, 60ms latency; concurrent transfers are not aggregate-shaped.
rate=200000;chunk=8192
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(root),**kw)
 def log_message(self,*a):pass
 def do_GET(self):
  u=urlsplit(self.path)
  if u.path=='/'+pagefile and u.query=='oi-motion=1':
   b=candidate.encode();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(b);return
  return super().do_GET()
 def copyfile(self,source,output):
  suffix=Path(urlsplit(self.path).path).suffix
  if suffix not in ('.webp','.js','.css','.woff2','.png','.svg'):return super().copyfile(source,output)
  try:
   length=os.fstat(source.fileno()).st_size
   if length<16384:return super().copyfile(source,output)
   time.sleep(.06);start=time.monotonic();sent=0
   while True:
    block=source.read(chunk)
    if not block:break
    output.write(block);output.flush();sent+=len(block)
    delay=sent/rate-(time.monotonic()-start)
    if delay>0:time.sleep(delay)
  except (BrokenPipeError,ConnectionResetError):pass
server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
probe="""(()=>{
 const supported=PerformanceObserver.supportedEntryTypes||[];
 const state=window.__oiBudget={supported,lcp:[],cls:[],event:[],longtask:[],frames:[],clicks:[],done:false};
 for(const [type,key] of [['largest-contentful-paint','lcp'],['layout-shift','cls'],['event','event'],['longtask','longtask']]){
  if(!supported.includes(type))continue;
  try{new PerformanceObserver(list=>{for(const e of list.getEntries())state[key].push({start:e.startTime,duration:e.duration,value:e.value??null,hadRecentInput:e.hadRecentInput??null,name:e.name})}).observe({type,buffered:true,...(type==='event'?{durationThreshold:16}:{})})}catch{}
 }
 window.addEventListener('load',()=>{
  let t0=performance.now(),last=null;state.loadSample=t0;
  function tick(t){if(last!==null)state.frames.push(t-last);else state.firstDelay=t-t0;last=t;
   if(t-t0<8000)requestAnimationFrame(tick);else state.done=true;
  }
  requestAnimationFrame(tick);
 },{once:true});
 document.addEventListener('click',e=>{
  if(!e.target.closest('#theme'))return;
  const start=performance.now();
  requestAnimationFrame(()=>requestAnimationFrame(()=>state.clicks.push(performance.now()-start)));
 },true);
})()"""
def summary(raw):
 frames=raw['frames'];s=sorted(frames);assert len(s)>=10 and raw['done'],{'count':len(s),'done':raw['done']}
 lcp=max((v['start'] for v in raw['lcp']),default=None)
 cls=None if 'layout-shift' not in raw['supported'] else sum(v['value'] for v in raw['cls'] if not v['hadRecentInput'])
 return {'lcp_ms':lcp,'cls':cls,'interaction_ms':raw['clicks'][-1],'median_ms':statistics.median(s),'p95_ms':s[math.ceil(.95*len(s))-1],'long_frame_ratio':sum(x>25 for x in s)/len(s),'frame_count':len(s)}
rows=[];fail=[];groups=[]
def exercise(browser,w,h,dpr,theme,rep,variant,early=False):
 key=f'{engine}-{target}-{w}-{theme}-{rep}-{variant}'+('-early' if early else '')
 ctx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,color_scheme=theme,reduced_motion='no-preference',is_mobile=w<500,has_touch=w<500)
 page=ctx.new_page();page.bring_to_front();page.add_init_script(probe)
 errors=[];requests=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('Content Security Policy' in m.text or 'integrity' in m.text.lower()) else None)
 page.on('request',lambda r:requests.append(r.url) if re.search(r'q92-min\.webp',r.url) else None)
 ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
 url=base+'/'+pagefile+('?oi-motion=1' if variant=='candidate' else '')
 try:
  page.goto(url,wait_until='load',timeout=30000)
  page.evaluate('()=>document.fonts.ready')
  assert page.locator('.service-hero h1').is_visible()
  assert page.locator('.service-hero .actions .btn-primary').is_visible()
  assert page.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1')
  picture=page.locator('.object-stage picture')
  poster=picture.locator('img');poster.evaluate('e=>e.decode()')
  box=poster.bounding_box()
  assert box and box['width']>0 and box['height']>0
  if early:
   if variant=='candidate':
    page.wait_for_function("()=>['loading','playing','settled'].includes(document.querySelector('.oi-native-art').dataset.motionState)",timeout=10000)
   else:page.wait_for_timeout(350)
  else:
   if variant=='candidate':
    page.wait_for_function("()=>['playing','settled'].includes(document.querySelector('.oi-native-art').dataset.motionState)",timeout=16000)
    assert len(requests)==1,requests
    tier=int(picture.get_attribute('data-motion-tier'))
    moving=page.locator('.oi-motion-image')
    assert moving.count()==1 and moving.is_visible() and moving.evaluate('e=>e.naturalWidth')==tier
    b=moving.bounding_box();a=poster.bounding_box();assert all(abs(a[k]-b[k])<=2 for k in ('x','y','width','height')),(a,b)
    page.wait_for_function("()=>document.querySelector('.oi-native-art').dataset.motionState==='settled'",timeout=7000)
   page.wait_for_function("()=>window.__oiBudget.done",timeout=18000)
  before=page.evaluate("()=>document.documentElement.dataset.theme")
  page.locator('#theme').click()
  page.wait_for_function("()=>window.__oiBudget.clicks.length===1",timeout=5000)
  assert page.evaluate("()=>document.documentElement.dataset.theme")!=before
  raw=page.evaluate("""()=>({ ...window.__oiBudget, navigation:performance.getEntriesByType('navigation')[0].toJSON(),resources:performance.getEntriesByType('resource').map(e=>({name:e.name,start:e.startTime,end:e.responseEnd,transfer:e.transferSize,encoded:e.encodedBodySize,decoded:e.decodedBodySize})),visibility:document.visibilityState})""")
  assert raw['visibility']=='visible' and not errors,errors
  if variant=='candidate':
   assert len(requests)==1,requests
   if not early:
    m=[r for r in raw['resources'] if 'q92-min.webp' in r['name']]
    assert len(m)==1 and m[0]['start']>=raw['navigation']['loadEventEnd']-2,(m,raw['navigation']['loadEventEnd'])
    assert m[0]['encoded'] in (0,sizes[tier]),m
    # Zero size on an unsupported engine is not proof of transfer bytes;
    # exact authenticated payload sizes are recorded separately.
   else:tier=None
  else:
   assert not requests; tier=None
  result={'key':key,'variant':variant,'width':w,'theme':theme,'rep':rep,'early':early,'tier':tier,'asset_bytes':sizes.get(tier),'requests':requests,'raw':raw,'interaction_ms':raw['clicks'][-1]}
  if not early:result.update(summary(raw))
  return result
 finally:ctx.close()
try:
 with sync_playwright() as pw:
  browser=getattr(pw,engine).launch()
  for w,h,dpr in ((390,844,3),(1440,900,2)):
   for theme in ('light','dark'):
    for rep in (1,2,3,4):
     early=rep==4
     # Alternate order; retain every repeat and failed trace, no selection.
     order=('baseline','candidate') if rep%2 else ('candidate','baseline')
     for variant in order:
      try:rows.append(exercise(browser,w,h,dpr,theme,rep,variant,early))
      except Exception as e:fail.append({'width':w,'theme':theme,'rep':rep,'variant':variant,'error':str(e)})
  browser.close()
finally:server.shutdown();server.server_close()
violations=[]
for w in (390,1440):
 for theme in ('light','dark'):
  group=[r for r in rows if (r['width'],r['theme'])==(w,theme)]
  if len(group)!=8:continue
  record={'width':w,'theme':theme,'metrics':{}}
  for metric in ('lcp_ms','cls','interaction_ms','median_ms','p95_ms','long_frame_ratio'):
   values={v:[r[metric] for r in group if r['variant']==v and not r['early']] for v in ('baseline','candidate')}
   if any(x is None for val in values.values() for x in val):
    record['metrics'][metric]={'unavailable':True,'raw':values};continue
   b,c=(statistics.median(values[v]) for v in ('baseline','candidate'))
   record['metrics'][metric]={'baseline':b,'candidate':c}
   if metric in ('lcp_ms','interaction_ms'):
    cap=budgets['LCP_ms' if metric=='lcp_ms' else 'interaction_proxy_ms']
    allowance=max(b*budgets['relative_median_increase'],budgets['absolute_median_allowance_ms'])
   elif metric=='cls':cap=budgets['CLS'];allowance=budgets['absolute_cls_allowance']
   elif metric=='median_ms':cap=float('inf');allowance=max(2,b*.15)
   elif metric=='p95_ms':cap=float('inf');allowance=max(5,b*.15)
   else:cap=float('inf');allowance=.05
   if c>cap or c>b+allowance:violations.append({'width':w,'theme':theme,'metric':metric,'baseline':b,'candidate':c,'allowance':allowance,'absolute_cap':cap if math.isfinite(cap) else None})
  early={r['variant']:r['interaction_ms'] for r in group if r['early']}
  record['early_input_ms']=early
  if early['candidate']>budgets['interaction_proxy_ms'] or early['candidate']>early['baseline']+max(50,early['baseline']*.15):violations.append({'width':w,'theme':theme,'metric':'early_input','values':early})
  groups.append(record)
report={'target':target,'engine':engine,'source':manifest['frames'],'asset_sizes':sizes,'candidate_js_sha256':sha(jsbytes),'conditions':{'pace_per_response_Bps':rate,'large_asset_delay_ms':60,'cache':'cold per repeat','CPU':'CI runner unthrottled','sampling':'8s after load; 3 paired repeats and separate early real theme click','baseline':'same canonical current service, no new motion'},'rows':rows,'groups':groups,'failures':fail,'violations':violations,'limitations':['synthetic per-response pacing, not an aggregate mobile network','LCP and CLS only where supported, click-to-two-RAF is not INP, RAF not physical FPS','no physical iPhone, no final cross-site budget acceptance','no resource budget waiver or production change']}
(out/'report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
assert len(rows)==32 and len(groups)==4 and not fail,fail
assert not violations,violations
