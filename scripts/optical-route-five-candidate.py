"""E04 native route candidate: five real stages, one native anchor rail, one scroll owner."""
import json,hashlib,zipfile,io,re
from pathlib import Path
from PIL import Image
def sha(b):return hashlib.sha256(b).hexdigest()
vault=Path('docs/optical-native/archives')
source=next(a for a in json.loads((vault/'manifest.json').read_text())['archives'] if a['key']=='optical-financial-v4-route')
raw=(vault/source['file']).read_bytes()
assert sha(raw)==source['digest']=='9747617a8ab6b2f42f329c1350d1570a8fe73a55d95db0bed825c698aae1a255' and len(raw)==source['bytes']
digest='6e965e3c9320a4603e76ceaf39605d8b590d519ee8207d0c4e2868b06ae9b8a4'
with zipfile.ZipFile(io.BytesIO(raw)) as z:
    assert z.testzip() is None
    settings=json.loads(z.read('settings.json'));v=json.loads(z.read('validation.json'))
    png=z.read('scene.png');webp=z.read('candidate-q94.webp')
    assert settings['engine']=='CYCLES' and settings['target']=='route' and settings['native_dimensions']==[640,320]
    assert sha(png)==v['native_sha256'] and sha(webp)==digest and len(webp)==17780
    im=Image.open(io.BytesIO(png));im.load();assert im.mode=='RGBA' and im.size==(640,320)
    out=io.BytesIO();im.save(out,format='WEBP',quality=94,method=6,alpha_quality=100)
    assert out.getvalue()==webp
    assert Image.open(io.BytesIO(webp)).getchannel('A').tobytes()==im.getchannel('A').tobytes()
name='oi3-finance-route.webp';p=Path('media')/name;assert not p.exists();p.write_bytes(webp)
p=Path('docs/optical-lab/release-candidate-assets.json');m=json.loads(p.read_text())
assert not any(a['file']==name for a in m['assets'])
m['assets'].append({'file':name,'bytes':len(webp),'dimensions':[640,320],'sha256':digest,'source':'financial-v4-route'})
m['status']='STAGING ONLY; native route candidate; final motion and release acceptance pending'
p.write_text(json.dumps(m,indent=2)+'\n')
def edit(path,old,new):
    p=Path(path);s=p.read_text();assert s.count(old)==1,(path,old[:100],s.count(old));p.write_text(s.replace(old,new))
for path,anchor,line in [('scripts/refresh-assets.mjs',"  'media/oi3-acc-384.webp',","  'media/"+name+"',"),('server.mjs',"  ['/media/oi3-acc-384.webp', 'image/webp'],","  ['/media/"+name+"', 'image/webp'],")]:
    edit(path,anchor,line+'\n'+anchor)
stages=[
 ('request','Запрос','Вы рассказываете о компании, задаче и ближайших сроках.'),
 ('documents','Документы','Уточняем, какие документы понадобятся, кто их передаст и как организовать обмен.'),
 ('analysis','Анализ','Разбираем полученные сведения и определяем, какие участки учёта требуют внимания.'),
 ('decision','Решение','Согласуем объём работ, сроки, ответственных и ожидаемый результат.'),
 ('support','Сопровождение','Выполняем согласованные работы, сообщаем о результатах и решаем текущие вопросы.')]
links=''.join(f'<a href="#route-{key}" aria-label="{i}. {label}"><span>{i:02}</span><small>{label}</small></a>' for i,(key,label,desc) in enumerate(stages,1))
items=''.join(f'<li id="route-{key}" tabindex="-1"><span class="route-number" aria-hidden="true">{i:02}</span><div><h3>{label}</h3><p>{desc}</p></div></li>' for i,(key,label,desc) in enumerate(stages,1))
html=f'''<div class="oi-route-shell">
    <div class="oi-route-aside">
      <figure class="oi-route-figure" aria-hidden="true"><img src="./media/{name}" width="640" height="320" alt="" loading="lazy" decoding="async"></figure>
      <nav class="oi-route-nav" aria-label="Этапы работы">{links}</nav>
    </div>
    <ol class="oi-route-stages" role="list">{items}</ol>
  </div>'''
p=Path('index.html');s=p.read_text()
a=s.index('  <div class="conduit"',s.index('id="advantages"'));b=s.index('</section>',a)
assert s[a:b].count('<span class="step-index">')==3
s=s[:a]+'  '+html+'\n'+s[b:];p.write_text(s)
p=Path('theme.js');s=p.read_text()
a=s.index('  // Controls now use a static upper-left bevel.');b=s.index('  // Report state changes are interruptible;',a)
s=s[:a]+'''  // One route owner: native anchors and reading position; no scroll interception.
  const process=document.getElementById('advantages');
  const routeLinks=[...document.querySelectorAll('.oi-route-nav a')];
  const routeStages=routeLinks.map(a=>document.getElementById(a.hash.slice(1)));
  let routeFrame=0,routeVisible=false,routeIndex=-1;
  function setRouteIndex(next){
    if(next<0||next>=routeLinks.length||next===routeIndex)return;
    routeLinks[routeIndex]?.removeAttribute('aria-current');
    routeLinks[next].setAttribute('aria-current','step');routeIndex=next;
  }
  function syncRouteFragment(){
    const next=routeLinks.findIndex(a=>a.hash===location.hash);
    if(next>=0)setRouteIndex(next);
    scheduleRoute();
  }
  function drawRoute(){
    routeFrame=0;
    if(document.hidden||!routeVisible||routeStages.length!==5||routeStages.some(e=>!e))return;
    // Native fragment alignment includes both root scroll padding and target margin.
    const padding=parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop)||0;
    const margin=parseFloat(getComputedStyle(routeStages[0]).scrollMarginTop)||0;
    const line=padding+margin+3;
    let next=0;
    routeStages.forEach((stage,i)=>{if(stage.getBoundingClientRect().top<=line)next=i});
    setRouteIndex(next);
  }
  function scheduleRoute(){if(!routeFrame&&routeVisible&&!document.hidden)routeFrame=requestAnimationFrame(drawRoute)}
  function resetRoute(){if(routeFrame)cancelAnimationFrame(routeFrame);routeFrame=0}
  if(process&&routeLinks.length===5&&routeStages.every(Boolean)){
    if('IntersectionObserver' in window)new IntersectionObserver(([entry])=>{
      routeVisible=entry.isIntersecting;
      if(routeVisible)scheduleRoute();else resetRoute();
    }).observe(process);
    else{routeVisible=true;scheduleRoute()}
    window.addEventListener('scroll',scheduleRoute,{passive:true});
    window.addEventListener('resize',scheduleRoute,{passive:true});
    // Native fragment selection must work before the asynchronous intersection callback,
    // including restored deep links and reduced-motion navigation.
    window.addEventListener('hashchange',syncRouteFragment);
    window.addEventListener('pageshow',syncRouteFragment);
    syncRouteFragment();
    window.addEventListener('pagehide',resetRoute);
  }
''' +s[b:]
old="    if(!allowed()){stopMotion();resetRoute()}\n    else scheduleRoute();"
assert s.count(old)==1;s=s.replace(old,"    if(!allowed())stopMotion();\n    if(document.hidden)resetRoute();else scheduleRoute();")
p.write_text(s)
p=Path('styles/main.css');s=p.read_text();s+='''
/* One route rail, five actual anchor destinations, native optical still. */
.home-page .process .oi-route-shell{
 display:grid;grid-template-columns:minmax(0,.92fr) minmax(0,1.08fr);align-items:start;
 gap:clamp(24px,5vw,72px);margin:clamp(24px,4vw,48px) clamp(18px,4.2vw,68px) 0
}
.home-page .process .oi-route-aside{position:sticky;top:118px;min-width:0}
.home-page .process .oi-route-figure{margin:0 0 16px}
.home-page .process .oi-route-figure img{display:block;width:100%;height:auto;object-fit:contain}
.home-page .process .oi-route-nav{
 display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:5px;
 padding:8px;background:#142b50;border:1px solid #7694be;border-radius:16px
}
.home-page .process .oi-route-nav a{
 display:flex;flex-direction:column;justify-content:center;align-items:center;gap:3px;
 min-width:0;min-height:48px;color:#f1f7ff;border:1px solid transparent;
 border-radius:10px;text-decoration:none;padding:6px 2px;font-variant-numeric:tabular-nums
}
.home-page .process .oi-route-nav a span{font-size:1.04rem;font-weight:650}
.home-page .process .oi-route-nav a small{font-size:.72rem;line-height:1.2}
.home-page .process .oi-route-nav a[aria-current=step]{background:#dcecff;border-color:#94c8ff;color:#10294d}
.home-page .process .oi-route-nav a:focus-visible{outline:3px solid #baff52;outline-offset:2px}
.home-page .process .oi-route-stages{list-style:none;padding:0;margin:0;display:grid;gap:0;min-width:0}
.home-page .process .oi-route-stages li{
 display:grid;grid-template-columns:46px minmax(0,1fr);gap:clamp(12px,2vw,24px);
 border-top:1px solid #7694be;padding:clamp(18px,2.5vw,32px) 0;scroll-margin-top:16px
}
.home-page .process .oi-route-stages li:last-child{border-bottom:1px solid #7694be}
.home-page .process .oi-route-stages li:focus-visible{outline:3px solid #baff52;outline-offset:4px}
.home-page .process .route-number{font-variant-numeric:tabular-nums;color:#c9e2ff;font-size:1.08rem;font-weight:650}
.home-page .process .oi-route-stages h3{margin:0;font-size:clamp(1.25rem,2vw,1.75rem);line-height:1.2;color:#f1f7ff}
.home-page .process .oi-route-stages p{margin:9px 0 0;color:#dceaff;line-height:1.55}
@media(max-width:900px){
 .home-page .process .oi-route-shell{grid-template-columns:minmax(0,1fr);gap:16px}
 .home-page .process .oi-route-aside{display:contents}
 .home-page .process .oi-route-figure{width:min(100%,520px);margin:0 auto}
 .home-page .process .oi-route-nav{position:sticky;top:84px;z-index:2}
 .home-page .process .oi-route-stages li{scroll-margin-top:76px}
}
@media(max-width:540px){
 .home-page .process .oi-route-shell{margin-inline:12px}
 .home-page .process .oi-route-nav{padding:5px;gap:3px}
 .home-page .process .oi-route-nav a{min-height:44px;padding:3px 1px}
 .home-page .process .oi-route-nav a small{display:none}
 .home-page .process .oi-route-stages li{grid-template-columns:34px minmax(0,1fr);gap:10px}
}
@media(forced-colors:active){
 .home-page .process .oi-route-nav{background:Canvas;border-color:CanvasText}
 .home-page .process .oi-route-nav a{color:LinkText}
 .home-page .process .oi-route-nav a[aria-current=step]{background:Highlight;color:HighlightText;outline:2px solid Highlight;outline-offset:-2px}
 .home-page .process :is(.route-number,.oi-route-stages h3,.oi-route-stages p){color:CanvasText}
 .home-page .process .oi-route-stages li{border-color:CanvasText}
}
'''
p.write_text(s)
# Preserve prior lineage guards and support this exact native source, whether or not three other scenes are integrated.
p=Path('test/optical-native-lineage.py');s=p.read_text()
anchor="pages=[p for p in ROOT.glob('*.html')]"
assert s.count(anchor)==1
s=s.replace(anchor,"prefix['financial-v4-route']='optical-financial-v4-route'\n"+anchor)
if "financial=a['source'].startswith('financial-v4-')" not in s:
    old="""        assert settings['engine']=='CYCLES' and settings['resolution']==[1600,1600],settings
        native=z.read('scene.png');blend=z.read('scene.blend')
        with Image.open(io.BytesIO(native)) as im:
            im.load();assert im.mode=='RGBA' and im.size==(1600,1600) and im.getchannel('A').getextrema()==(0,255)
            res=im.resize(tuple(a['dimensions']),Image.Resampling.LANCZOS)
            output=io.BytesIO();res.save(output,format='WEBP',quality=92,method=6,alpha_quality=100)"""
    new="""        financial=a['source'].startswith('financial-v4-')
        native_size=tuple(a['dimensions']) if financial else (1600,1600)
        assert settings['engine']=='CYCLES' and tuple(settings['native_dimensions'] if financial else settings['resolution'])==native_size,settings
        if financial:assert settings['target']==a['source'].removeprefix('financial-v4-')
        native=z.read('scene.png');blend=z.read('scene.blend')
        with Image.open(io.BytesIO(native)) as im:
            im.load();assert im.mode=='RGBA' and im.size==native_size and im.getchannel('A').getextrema()==(0,255)
            res=im if financial else im.resize(tuple(a['dimensions']),Image.Resampling.LANCZOS)
            output=io.BytesIO();res.save(output,format='WEBP',quality=94 if financial else 92,method=6,alpha_quality=100)"""
    assert s.count(old)==1;s=s.replace(old,new)
p.write_text(s)
