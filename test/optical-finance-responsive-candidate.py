"""Verify actual responsive selected pixels, transfer bytes and visual context without overriding DPR or loading."""
import os,json,threading,functools,urllib.parse,re
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
root=Path.cwd();out=Path(os.environ['OUT']);out.mkdir(parents=True,exist_ok=True)
engine=os.environ['ENGINE'];assets={a['file']:a for a in json.loads((root/'docs/optical-lab/release-candidate-assets.json').read_text())['assets']}
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
rows=[];fails=[]
try:
 with sync_playwright() as pw:
  browser=getattr(pw,engine).launch()
  for w,h in ((320,740),(390,844),(820,1180),(1440,900)):
   for dpr in (1,2,3):
    for theme in ('light','dark'):
     key=f'{engine}-{w}-{dpr}-{theme}'
     ctx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,color_scheme=theme,reduced_motion='reduce',is_mobile=w<500,has_touch=w<500)
     ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
     page=ctx.new_page();page.bring_to_front();errors=[]
     page.on('pageerror',lambda e:errors.append(str(e)))
     page.on('console',lambda m:errors.append(m.text) if m.type=='error' and ('Content Security Policy' in m.text or 'integrity' in m.text.lower()) else None)
     try:
      page.goto(base+'/index.html',wait_until='load');page.evaluate('()=>document.fonts.ready')
      result=[]
      for kind,selector in [('documents','.oi-finance-documents'),('cashflow','.finance-orbit-art.oi-finance-native'),('finale','.delivery-art.oi-finance-native')]:
       im=page.locator(selector);im.scroll_into_view_if_needed()
       im.evaluate("e=>e.scrollIntoView({block:'center',behavior:'instant'})")
       page.wait_for_function("e=>e.complete&&e.naturalWidth>0&&!!e.currentSrc",arg=im.element_handle(),timeout=10000)
       state=im.evaluate("""async e=>{await e.decode();let b=e.getBoundingClientRect(),r=performance.getEntriesByName(e.currentSrc)[0];return {source:e.currentSrc,w:b.width,h:b.height,left:b.left,right:b.right,bytes:r?.encodedBodySize??null,dpr:devicePixelRatio}}""")
       u=urllib.parse.urlparse(state['source']);name=Path(u.path).name;a=assets[name];original=assets[f'oi3-finance-{kind}.webp']
       assert name.startswith(f'oi3-finance-{kind}') and u.query=='v='+a['sha256'][:12],state
       assert state['bytes']==a['bytes'] and state['dpr']==dpr and state['left']>=-1 and state['right']<=w+1,state
       need=min(original['dimensions'][0],state['w']*dpr)
       assert a['dimensions'][0]>=need-2, (state,a,need)
       if dpr==1:assert a['bytes']<original['bytes'],(state,a)
       result.append({'kind':kind,'state':state,'chosen':a,'original_bytes':original['bytes'],'saved_bytes':original['bytes']-a['bytes']})
       if w in (390,1440) and dpr in (1,3):
        assert not errors,errors
        im.screenshot(path=str(out/f'{key}-{kind}.png'))
        assert all('Refused to apply a stylesheet because its hash' in e and 'Content Security Policy' in e for e in errors),errors
        errors.clear()
      assert not errors,errors
      rows.append({'key':key,'images':result})
     except Exception as e:fails.append({'key':key,'error':str(e)})
     finally:ctx.close()
  browser.close()
finally:server.shutdown();server.server_close()
(out/'report.json').write_text(json.dumps({'engine':engine,'results':rows,'failures':fails,'limits':['actual selected width and transfer only; physical phone and field performance not measured','legacy SVG art still separate']},indent=2))
assert len(rows)==24 and not fails,fails
