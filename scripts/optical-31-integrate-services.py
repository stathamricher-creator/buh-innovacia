"""Materialize exactly the four previously measured H264 transports.
No new render, no lowered quality/size threshold. Published 3.0 remains untouched.
"""
from pathlib import Path
import hashlib,json,zipfile,os
def sha(b):return hashlib.sha256(b).hexdigest()
def patch(file,old,new):
 p=Path(file);s=p.read_text();assert s.count(old)==1,(file,old[:150]);p.write_text(s.replace(old,new,1))
def append(file,source):
 p=Path(file);p.write_text(p.read_text().rstrip()+'\n\n'+Path(source).read_text().rstrip()+'\n')
sources={
 'acc':('accounting',16753228324,'dfc16f037e6288000d017a1c4f52774bdd74f1d7b54c5b024d5c09517f218282'),
 'hr':('hr',16753174938,'56908baa422f8ef788e493699674b5fd006bc428ce61d25c64e91d5b2c390c58'),
 'restore':('restore',16753338365,'fb6cfe4cb115bc6d6e3ab64f05b016c788d0fe2b02aa495e849a6482208aaf9f'),
 'reg':('registration',16753458326,'29bc0e19958fdeabe31e94906f80d86e4165881389911fbab9a445e8686682b5')}
files=[];reports=[]
for key,(target,aid,digest) in sources.items():
 p=Path(os.environ['SERVICE_ZIPS'])/f'{aid}.zip';assert sha(p.read_bytes())==digest
 with zipfile.ZipFile(p) as z:
  report=json.loads(z.read('direct-review/report.json'));assert report['target']==target and len(report['packs'])==4
  reports.append({'target':target,'source_artifact':aid,'source_digest':digest,'previous_browser_failures':report['failures'],'previous_performance_violations':report['violations']})
  prefix=f'direct-assets-{target}/'
  for pack in report['packs']:
   c=pack['chosen'];assert c and c['pass'] and c['bytes']<=240000 and c['min_ssim']>=.975 and c['min_psnr']>=34
   _,w,theme=pack['key'].rsplit('-',2);assert w in ('390','1440') and theme in ('light','dark')
   raw=z.read(prefix+c['file']);assert sha(raw)==c['sha256'] and len(raw)==c['bytes']
   name=f'oi31-{key}-{w}-{theme}.mp4';Path('media',name).write_bytes(raw)
   files.append({'file':name,'target':target,'sha256':sha(raw),'bytes':len(raw),'frames':36,'fps':24,'dimensions':[896,896],'min_ssim':c['min_ssim'],'min_psnr':c['min_psnr'],'source_artifact':aid,'source_file':prefix+c['file']})
  raw=z.read(prefix+'poster.webp');name=f'oi31-{key}-poster.webp';Path('media',name).write_bytes(raw)
  files.append({'file':name,'target':target,'sha256':sha(raw),'bytes':len(raw),'source_artifact':aid,'source_file':prefix+'poster.webp'})
manifest={'status':'exact candidate encodes; canonical playback/seam/interaction gates pending; not production','source_run':49291365103,'files':files,'prior_reports':reports}
Path('docs/optical-lab/optical-31-service-transport.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
# Keep original static images and both responsive source tiers active.
patch('scripts/marks.mjs', 'return `<div class="oi-motion-wrap"><picture class="oi-native-art" data-motion384=', 'return `<div class="oi-motion-wrap" data-oi-service-motion><picture class="oi-native-art" aria-hidden="true" data-motion384=')
old='''  if (role==='page' && ['acc','hr','management','restore','reg'].includes(key)) {
    return `<picture class="oi-native-art"><source media="(max-width:480px) and (max-resolution:1.5dppx)" srcset="./media/oi3-${key}-384.webp"><img class="service-object" src="./media/oi3-${key}-896.webp" width="896" height="896" alt="" decoding="async" fetchpriority="high"></picture>`;
  }'''
new='''  if (role==='page' && ['acc','hr','restore','reg'].includes(key)) {
    return `<div class="oi-motion-wrap" data-oi-service-motion><picture class="oi-native-art" aria-hidden="true"><source media="(max-width:480px) and (max-resolution:1.5dppx)" srcset="./media/oi3-${key}-384.webp"><img class="oi-motion-art" src="./media/oi3-${key}-896.webp" width="896" height="896" alt="" decoding="async" fetchpriority="high"></picture><template><video class="oi-cinema-film" width="896" height="896" muted playsinline preload="none" disablepictureinpicture aria-hidden="true" tabindex="-1" data-mobile-mp4="./media/oi31-${key}-390-light.mp4" data-mobile-dark-mp4="./media/oi31-${key}-390-dark.mp4" data-mp4="./media/oi31-${key}-1440-light.mp4" data-dark-mp4="./media/oi31-${key}-1440-dark.mp4" data-motion-poster="./media/oi31-${key}-poster.webp"></video></template></div>`;
  }'''
patch('scripts/marks.mjs',old,new)
patch('scripts/service-page-template.html','''      <div class="object-stage" aria-hidden="true">
        {{art}}
      </div>''','''      <div class="object-stage">
        {{art}}
        <button type="button" class="oi-service-replay" data-service-replay hidden aria-label="Воспроизвести сцену"><svg viewBox="0 0 24 24" aria-hidden="true"><path class="oi-play" d="M7 4 20 12 7 20Z"/><path class="oi-stop" d="M6 6h12v12H6z"/></svg><span>Повторить сцену</span></button>
      </div>''')
patch('scripts/refresh-assets.mjs',"  'media/oi3-acc-384.webp',",''.join("  'media/"+a['file']+"',\n" for a in files)+"  'media/oi3-acc-384.webp',")
patch('scripts/refresh-assets.mjs','data-(?:dark-)?(?:webm|mp4|frames|plates|seal|spin|motion384|motion640|motion896|motion1024)','data-(?:mobile-)?(?:dark-)?(?:webm|mp4|frames|plates|seal|spin|motion384|motion640|motion896|motion1024|motion-poster)')
patch('server.mjs',"  ['/media/oi3-acc-384.webp', 'image/webp'],",''.join("  ['/media/"+a['file']+"', '"+('video/mp4' if a['file'].endswith('.mp4') else 'image/webp')+"'],\n" for a in files)+"  ['/media/oi3-acc-384.webp', 'image/webp'],")
p=Path('site.js');s=p.read_text();anchor='// Candidate one-shot native service motion.'
assert s.count(anchor)==1
p.write_text(s.split(anchor)[0].rstrip()+'\n\n'+Path('scripts/optical-31-service-controller.js').read_text().rstrip()+'\n')
append('styles/service-page.css','scripts/optical-31-service.css')
print('Materialized',len(files),'authenticated media files, 16 video encodes, 4 transparent native final stills.')
