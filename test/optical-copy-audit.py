"""S05: actual current copy, CTA routes and honest local consultation states.
No external contact or real lead is submitted."""
import os,json,threading,functools
from pathlib import Path
from urllib.parse import urlparse
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
root=Path(os.environ['SITE_ROOT']).resolve();out=Path(os.environ['OUT']);out.mkdir(parents=True,exist_ok=True)
engine=os.environ['ENGINE'];assert engine in ('chromium','webkit')
files=['index.html','buhgalterskoe-obsluzhivanie.html','kadrovoe-obsluzhivanie.html','upravlencheskiy-uchet.html','vosstanovlenie-ucheta.html','registraciya-ooo-ip.html','privacy.html','consent.html']
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
rows=[];fail=[]
def setup(browser,theme):
 ctx=browser.new_context(viewport={'width':1440,'height':900},color_scheme=theme,reduced_motion='reduce')
 requests=[];errors=[]
 def route(r):
  req=r.request
  if req.method!='GET' or not req.url.startswith(base+'/') or '/api/' in req.url:requests.append({'method':req.method,'url':req.url});r.abort()
  else:r.continue_()
 ctx.route('**/*',route);page=ctx.new_page()
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('Content Security Policy' in m.text or 'integrity' in m.text.lower()) else None)
 return ctx,page,requests,errors
try:
 with sync_playwright() as pw:
  browser=getattr(pw,engine).launch()
  for theme in ('light','dark'):
   for file in files:
    key=f'{engine}-{theme}-{file}';ctx,page,requests,errors=setup(browser,theme)
    try:
     page.goto(base+'/'+file,wait_until='load');page.evaluate('()=>document.fonts.ready')
     data=page.evaluate("""()=>{const clean=t=>t.trim().replace(/\s+/g,' ');const r=e=>{let s=getComputedStyle(e);return {text:clean(e.textContent),href:e.getAttribute('href'),font:s.fontFamily,radius:s.borderRadius,height:e.getBoundingClientRect().height,background:s.backgroundColor,color:s.color}};
      return {title:document.title,description:document.querySelector('meta[name=description]')?.content??'',h1:[...document.querySelectorAll('main h1')].map(e=>clean(e.innerText)),headings:[...document.querySelectorAll('main h2,main h3')].map(e=>clean(e.textContent)),lead:[...document.querySelectorAll('.hero .lead,.service-hero .lead')].map(e=>clean(e.innerText)),actions:[...document.querySelectorAll('.hero .actions a,.service-hero .actions a')].map(r),links:[...document.querySelectorAll('a[href]')].map(e=>({text:clean(e.textContent),href:e.getAttribute('href'),url:e.href})),text:clean(document.querySelector('main').innerText),formHidden:document.getElementById('leadForm')?.hidden??null,csp:document.querySelector('meta[http-equiv="Content-Security-Policy"]')?.content??''}}""")
     assert len(data['h1'])==1 and data['h1'][0] and data['title'] and data['description'],data['h1']
     for link in data['links']:
      url=urlparse(link['url'])
      if url.scheme in ('mailto','tel'):continue
      assert url.scheme in ('http','https'),link
      if url.netloc==urlparse(base).netloc:
       path=root/url.path.lstrip('/')
       if path.is_dir():path=path/'index.html'
       assert path.is_file(),link
       if url.fragment and path.name==file:assert page.evaluate('(id)=>!!document.getElementById(id)',url.fragment),link
     if file in files[:6]:
      assert len(data['actions'])==2 and all('Golos' in x['font'] and x['height']>=44 for x in data['actions']),data['actions']
      assert data['actions'][0]['text'].startswith('Написать в MAX'),data['actions']
      assert data['lead'] and data['lead'][0],data
     if file=='index.html':
      assert data['formHidden'] and "form-action 'none'" in data['csp'] and "connect-src 'none'" in data['csp'],data
      page.locator('.hero .btn-primary').click();assert page.locator('#consultDialog').is_visible()
      assert page.locator('#leadForm').is_hidden() and page.locator('.modal-channel').get_attribute('href')=='https://max.ru/id2311366770_biz'
      page.keyboard.press('Escape');assert page.locator('#consultDialog').is_hidden()
      for value in ('ooo','acc','0'):
       page.locator(f'#chooseOptions label:has(input[value="{value}"])').click()
       page.locator('#quizNext').click()
      assert page.locator('#chooserResult').is_visible()
      recommendation=page.locator('#recommendationTitle').inner_text();draft=page.locator('#message').input_value()
      assert recommendation=='Бухгалтерское обслуживание' and 'ООО' in draft and 'консультации' in draft,(recommendation,draft)
      assert page.locator('#recommendationLink').get_attribute('href')=='./buhgalterskoe-obsluzhivanie.html'
      page.locator('#message').fill('');page.locator('#copyRecommendation').click()
      assert page.locator('#copyRecommendationStatus').inner_text()=='Добавьте текст сообщения.'
      data['local_draft']={'title':recommendation,'text':draft,'empty_validation':True,'network':requests}
     assert not errors and not requests,(errors,requests)
     rows.append({'key':key,'file':file,**data})
    except Exception as e:fail.append({'key':key,'error':str(e)[:8000]})
    finally:ctx.close()
  browser.close()
finally:server.shutdown();server.server_close()
(out/'report.json').write_text(json.dumps({'engine':engine,'results':rows,'failures':fail,'scope':'canonical current copy, no external send or independent company-fact verification; server form tests separate'},indent=2,ensure_ascii=False))
assert len(rows)==16 and not fail,fail
for theme in ('light','dark'):
 rr=[x for x in rows if x['key'].startswith(f'{engine}-{theme}-')]
 for name in ('title','description'):
  assert len({x[name] for x in rr})==8,name
print(f'{engine}: 16 copy/CTA contexts')
