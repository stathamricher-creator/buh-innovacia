"""Optical surface lab: isolated, no production modifications.
Screenshot latency is an end-to-end laboratory proxy, NOT frame pacing or GPU cost.
"""
import json, statistics, time
from pathlib import Path
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
url=(root/'docs/optical-lab/glass-surfaces.html').as_uri()
out=root/'.optical-glass-review'
out.mkdir(exist_ok=True)
results=[]; failures=[]
modes=('edge','backdrop','solid')
def inspect(page,width):
    return page.evaluate("""width=>{
      const el=s=>document.querySelector(s), css=e=>getComputedStyle(e);
      const rgb=s=>s.match(/[\\d.]+/g).slice(0,3).map(Number);
      const l=c=>rgb(c).map(n=>n/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4).reduce((a,v,i)=>a+v*[.2126,.7152,.0722][i],0);
      const ratio=(a,b)=>{let x=l(a),y=l(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
      const check=(a,b)=>ratio(css(el(a)).color,css(el(b)).backgroundColor);
      const rect=e=>{let b=e.getBoundingClientRect();return {w:b.width,h:b.height,x:b.x,right:b.right}};
      return {scrollWidth:document.documentElement.scrollWidth,
        controls:[...document.querySelectorAll('button,.switches label')].map(rect),
        surfaces:document.querySelectorAll('.surface').length,
        documentContrast:check('.document','.document'),
        mutedContrast:check('.document .muted','.document'),
        primaryContrast:check('button.primary','button.primary'),
        backdrop:css(el('.display-read')).backdropFilter||css(el('.display-read')).webkitBackdropFilter||'none',
        refraction:css(el('.distorted')).filter,
        selected:el('input:checked').id,
        transition:css(el('button')).transitionDuration};
    }""",width)
with sync_playwright() as pw:
    for engine in ('chromium','webkit'):
        browser=getattr(pw,engine).launch()
        try:
            for width,height in ((1440,900),(1024,768),(820,1180),(768,1024),(390,844),(320,740)):
                for theme in ('light','dark'):
                    key=f'{engine}-{width}-{theme}'
                    page=browser.new_page(viewport={'width':width,'height':height},color_scheme=theme,device_scale_factor=1,java_script_enabled=False)
                    errors=[]
                    page.on('pageerror',lambda e: errors.append(str(e)))
                    try:
                        page.goto(url,wait_until='load')
                        page.keyboard.press('Tab')
                        assert page.locator('#mode-edge').evaluate('(e)=>e===document.activeElement')
                        page.keyboard.press('ArrowRight')
                        assert page.locator('#mode-backdrop').is_checked()
                        for mode in modes:
                            page.locator(f'#mode-{mode}').check()
                            info=inspect(page,width)
                            assert info['scrollWidth']<=width+1 and info['surfaces']==4,(key,mode,info)
                            assert all(b['h']>=44 and b['w']>=44 and b['x']>=-1 and b['right']<=width+1 for b in info['controls']),(key,mode,info['controls'])
                            assert min(info['documentContrast'],info['mutedContrast'],info['primaryContrast'])>=4.5,(key,mode,info)
                            assert info['selected']==f'mode-{mode}'
                            if mode=='edge':assert info['refraction']!='none' and info['backdrop']=='none'
                            elif mode=='solid':assert info['refraction']=='none' and info['backdrop']=='none'
                            else:assert info['refraction']=='none' and info['backdrop']!='none'
                            row={'key':key,'mode':mode,**info}
                            if width in (1440,390):
                                samples=[]
                                for _ in range(3):
                                    t=time.perf_counter();page.locator('.display').screenshot(animations='disabled');samples.append((time.perf_counter()-t)*1000)
                                row['screenshot_ms']=samples
                                row['screenshot_median_ms']=statistics.median(samples)
                                page.screenshot(path=str(out/f'{key}-{mode}.png'),full_page=True,animations='disabled')
                            results.append(row)
                        page.emulate_media(reduced_motion='reduce')
                        assert inspect(page,width)['transition']=='0s'
                        if engine=='chromium' and width==390:
                            page.emulate_media(forced_colors='active')
                            assert page.locator('.optics').evaluate('(e)=>getComputedStyle(e).display')=='none'
                            page.screenshot(path=str(out/f'{key}-forced-colors.png'),full_page=True,animations='disabled')
                        assert not errors,errors
                    except Exception as e:failures.append(f'{key}: {e}')
                    finally:page.close()
        finally:browser.close()
(out/'report.json').write_text(json.dumps({'results':results,'failures':failures,'limitations':['synthetic screenshot latency only, not GPU/frame pacing','reduced-transparency CSS declared; physical OS test not performed','no production integration','no physical iPhone or screen reader']},indent=2),encoding='utf-8')
if failures:raise SystemExit('\n'.join(failures))
assert len(results)==72
print('72 browser/viewport/theme/mode combinations verified; visual review still required.')
