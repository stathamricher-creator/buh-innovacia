"""Review Claude's patch on the authenticated static staging artifact only.
Do not write source files or main. Original apply.py was audited and run locally.
This reproduces its CSS transform in disposable copies for browser comparison.
"""
import base64,hashlib,json,os,re,shutil,threading,statistics
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
base=Path(os.environ['STAGE_ROOT']).resolve()
out=Path(os.environ['AUDIT_OUT']).resolve();out.mkdir(parents=True,exist_ok=True)
original_css="""/* Optical polish: дополнительный слой, подключается последним */
html{-webkit-text-size-adjust:100%;text-size-adjust:100%}
h1,h2,h3{text-wrap:balance}
p,li{text-wrap:pretty}
a,button,summary,label{-webkit-tap-highlight-color:transparent;touch-action:manipulation}

/* «подготовить» не разрывается на узких экранах */
@media (max-width:560px){#prepare.prep h2{font-size:clamp(1.3rem,7vw,2rem)!important;overflow-wrap:normal}}

/* двойная стрелка: остаётся только SVG */
.text-link.clarity-service::after{display:none}

/* Liquid Glass: преломляющая кромка шапки (без blur и анимации) */
.topbar::after{content:"";position:absolute;inset:0;border-radius:inherit;padding:1px;pointer-events:none;
 background:linear-gradient(112deg,#fff,#fff0 24%,#4d9dff73 49%,#fff0 70%,#c9f45fb3);
 -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;
 mask:linear-gradient(#000 0 0) content-box exclude,linear-gradient(#000 0 0)}
:root[data-theme=dark] .topbar::after{opacity:.5}
@media (forced-colors:active),(prefers-reduced-transparency:reduce){.topbar::after{display:none}}

/* отклик на нажатие; scale не конфликтует с transform-анимациями GSAP */
@media (prefers-reduced-motion:no-preference){:is(button,[class*="btn"]):not(:disabled):active{scale:.975}}
"""
# Original wide selectors tested separately. Narrow candidate retains original
# glass layer, touch feedback, font scaling and motion behavior.
selected_css="""/* Narrow polish; no global wrapping/tap/blur changes. */
@media (max-width:560px){#prepare.prep h2{max-width:none;overflow-wrap:normal;word-break:normal;font-size:clamp(1.65rem,7vw,2.1rem)}#prepare.prep h2 em{white-space:nowrap}}
.text-link.clarity-service::after{display:none}
"""
def patch(root,full):
    if full:
        def block(m):
            b=m[0]
            if '-webkit-backdrop-filter' in b:return b
            return re.sub(r'([{;]\s*)backdrop-filter:([^;}]+)',lambda x:f'{x[1]}-webkit-backdrop-filter:{x[2]};backdrop-filter:{x[2]}',b)
        for n in ('main.css','service-page.css','pages.css'):
            p=root/n;p.write_text(re.sub(r'\{[^{}]*\}',block,p.read_text()),encoding='utf-8')
    (root/'optical-polish.css').write_text(original_css if full else selected_css,encoding='utf-8')
    def tag(n):
        d=(root/n).read_bytes()
        return f'<link rel="stylesheet" href="./{n}?v={hashlib.sha256(d).hexdigest()[:12]}" crossorigin="anonymous" integrity="sha384-{base64.b64encode(hashlib.sha384(d).digest()).decode()}">'
    for p in root.glob('*.html'):
        s=p.read_text()
        for n in ('main.css','service-page.css','pages.css','optical-polish.css'):
            s=re.sub(r'<link rel="stylesheet" href="\./'+re.escape(n)+r'[^>]*>',lambda m:tag(n),s)
        if 'optical-polish.css' not in s:
            last=list(re.finditer(r'<link rel="stylesheet"[^>]*>',s))[-1]
            s=s[:last.end()]+'\n'+tag('optical-polish.css')+s[last.end():]
        if not full and p.name in ('index.html','upravlencheskiy-uchet.html'):
            # Preserve the data/path/ARIA description; only expand the date lane.
            pattern=r'(<svg\b[^>]*aria-label="Остаток на 10 июня[^"]*"[^>]*>)(.*?)(</svg>)'
            def chart(m):
                a=m[1].replace('0 0 420 154','0 0 420 176')
                b=m[2].replace('y="146"','y="166"')
                assert a!=m[1] and b!=m[2]
                return a+b+m[3]
            s,n=re.subn(pattern,chart,s,flags=re.S);assert n==1,(p,n)
        p.write_text(s,encoding='utf-8')
roots={'baseline':base}
for variant in ('claude','selected'):
    dst=out.parent/variant;shutil.copytree(base,dst);patch(dst,variant=='claude');roots[variant]=dst
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw):super().__init__(*a,directory=str(out.parent),**kw)
    def log_message(self,*a):pass
servers={}
for variant,root in roots.items():
    def handler(*args,root=root,**kwargs):return SimpleHTTPRequestHandler(*args,directory=str(root),**kwargs)
    server=ThreadingHTTPServer(('127.0.0.1',0),handler)
    threading.Thread(target=server.serve_forever,daemon=True).start();servers[variant]=server
results=[];failures=[]
def geom(page):
    return page.evaluate("""()=>{const r=e=>{const b=e.getBoundingClientRect();return {x:b.x,y:b.y,w:b.width,h:b.height,right:b.right,bottom:b.bottom}};let h=document.querySelector('.topbar,.bar'),m=document.querySelector('#menu'),p=document.querySelector('#prepare h2 em'),a=document.querySelector('.clarity-service');return {overflow:document.documentElement.scrollWidth-innerWidth,header:r(h),filter:getComputedStyle(h).backdropFilter,webkitFilter:getComputedStyle(h).webkitBackdropFilter??null,headerAfter:getComputedStyle(h,'::after').content,menu:m?r(m):null,prep:p?r(p):null,arrow:a?getComputedStyle(a,'::after').display:null,theme:document.documentElement.dataset.theme,css:[...document.styleSheets].map(x=>x.href).filter(Boolean)}}""")
try:
 with sync_playwright() as pw:
  for engine in ('chromium','webkit'):
   browser=getattr(pw,engine).launch()
   for variant in roots:
    origin=f'http://127.0.0.1:{servers[variant].server_port}'
    for width,height,dpr in ((320,740,1),(390,844,3),(1440,900,1)):
     for theme in ('light','dark'):
      for filename in sorted(p.name for p in base.glob('*.html')):
       key=f'{engine}-{variant}-{width}-{theme}-{filename}'
       ctx=browser.new_context(viewport={'width':width,'height':height},device_scale_factor=dpr,color_scheme=theme,reduced_motion='no-preference',is_mobile=width<500,has_touch=width<500)
       page=ctx.new_page();errors=[];security=[]
       page.on('pageerror',lambda e:errors.append(str(e)))
       page.on('console',lambda m:security.append(m.text) if m.type=='error' and ('Content Security Policy' in m.text or 'integrity' in m.text.lower()) else None)
       ctx.route('**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else route.abort())
       try:
        page.goto(origin+'/'+filename,wait_until='load');page.evaluate('()=>document.fonts.ready')
        data=geom(page);assert data['overflow']<=1,data
        if variant!='baseline':
         assert any('optical-polish.css' in u for u in data['css']),data
        if filename=='index.html':
         if width<500:
          menu=page.locator('#menu');menu.click()
          assert menu.get_attribute('aria-expanded')=='true' and page.locator('#menuPop').is_visible()
          page.screenshot(path=str(out/f'{key}-menu.png'))
          page.keyboard.press('Escape')
          assert menu.get_attribute('aria-expanded')=='false'
         for selector,val in [('data-pick-workflow','management'),('data-clarity-pick','early'),('data-report-pick','bank')]:
          el=page.locator(f'[{selector}="{val}"]');el.click();assert el.get_attribute('aria-pressed')=='true'
         page.locator('#theme').click();assert page.locator('html').get_attribute('data-theme')!=theme
         page.locator('#theme').click()
         if width in (390,1440):
          page.evaluate('()=>scrollTo(0,0)')
          page.screenshot(path=str(out/f'{key}-header.png'))
          page.evaluate("""()=>{window.__scrollProbe={a:[],done:false};let t0=performance.now(),last=null;function tick(t){if(last!==null)window.__scrollProbe.a.push(t-last);last=t;scrollTo(0,Math.min(document.documentElement.scrollHeight-innerHeight,(t-t0)*.7));if(t-t0<1800)requestAnimationFrame(tick);else window.__scrollProbe.done=true}requestAnimationFrame(tick)}""")
          for _ in range(120):
           if page.evaluate('()=>window.__scrollProbe.done'):break
           page.wait_for_timeout(50)
          assert page.evaluate('()=>window.__scrollProbe.done')
          vals=page.evaluate('()=>window.__scrollProbe.a');assert len(vals)>10
          data['scroll_raf']={'raw':vals,'median_ms':statistics.median(vals),'gt25':sum(x>25 for x in vals)/len(vals)}
        if filename in ('index.html','upravlencheskiy-uchet.html') and width<500:
         chart=page.locator('#work-management .scheme svg' if filename=='index.html' else '.scheme svg').first
         chart.scroll_into_view_if_needed()
         data['chart']=chart.evaluate("""e=>{const b=x=>{let r=x.getBoundingClientRect();return {top:r.top,bottom:r.bottom,left:r.left,right:r.right}};return {badge:b(e.querySelector('.diagram-pending')),label:b(e.querySelector('.diagram-pending-text')),dates:[...e.querySelectorAll('g[text-anchor=middle] text')].map(b),viewBox:e.getAttribute('viewBox')}}""")
         if variant=='selected':
          g=data['chart'];assert all(d['top']>=g['badge']['bottom']-1 for d in g['dates']),g
         chart.screenshot(path=str(out/f'{key}-chart.png'))
        assert not errors and not security,(errors,security)
        results.append({'key':key,**data})
       except Exception as e:failures.append({'key':key,'error':str(e)})
       finally:ctx.close()
   browser.close()
finally:
 for server in servers.values():server.shutdown();server.server_close()
(out/'report.json').write_text(json.dumps({'results':results,'failures':failures,'limitations':['synthetic scroll RAF, not physical iPhone FPS','no actual MAX submissions','all variants disposable; no canonical changes','not legacy iOS 17 WebKit']},ensure_ascii=False,indent=2))
if failures:raise SystemExit(str(failures))
print(len(results),'browser contexts passed')
