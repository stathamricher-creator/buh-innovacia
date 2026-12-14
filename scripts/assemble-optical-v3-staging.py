"""Build the first complete, disposable Optical 3 staging checkout.
No production branch writes; canonical build/security checks run on the result.
New service artwork uses actual native Cycles stills; the published hero animation
remains intact until its matching replacement motion has been visually accepted.
"""
import json,os,zipfile,io,hashlib
from pathlib import Path
from PIL import Image
root=Path(os.environ['STAGE_ROOT']).resolve()
archives=Path(os.environ['NATIVE_ARCHIVES']).resolve()
sources={'acc':'accounting','hr':'hr','management':'management','restore':'restore','reg':'registration'}
records=[]
def make(name,source,sizes):
    archive=archives/f'{source}.zip'
    with zipfile.ZipFile(archive) as z:
        settings=json.loads(z.read('settings.json'))
        assert settings['engine']=='CYCLES' and settings['resolution']==[1600,1600],settings
        img=Image.open(io.BytesIO(z.read('scene.png')));img.load()
        assert img.mode=='RGBA' and img.size==(1600,1600) and img.getchannel('A').getextrema()==(0,255)
        for size in sizes:
            dst=root/'media'/f'oi3-{name}-{size}.webp'
            res=img.resize((size,size),Image.Resampling.LANCZOS)
            res.save(dst,format='WEBP',quality=92,method=6,alpha_quality=100)
            assert dst.stat().st_size<=240_000,(dst.name,dst.stat().st_size)
            with Image.open(dst) as check:assert check.size==(size,size) and check.mode=='RGBA'
            records.append({'file':dst.name,'bytes':dst.stat().st_size,'dimensions':[size,size],'sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'source':source})
for key,source in sources.items():make(key,source,(384,896))
make('hero','refined-hero',(640,1200))
def patch(path,old,new):
    p=root/path;s=p.read_text(encoding='utf-8')
    assert s.count(old)==1,(path,old,s.count(old))
    p.write_text(s.replace(old,new,1),encoding='utf-8')
# Stage canonical CSS using the exact reviewed candidate cascade.
candidate=(root/'styles/optical-v3.css').read_text(encoding='utf-8')
extra="""
@media screen{
 .service-page .object-stage .oi-native-art{display:grid;place-items:center;min-width:0;width:100%;height:100%}
 .service-page .object-stage .oi-native-art .service-object{display:block;width:min(94%,440px);height:auto;max-height:100%;object-fit:contain;transform:none}
}
@media screen and (max-width:480px){.service-page .object-stage .oi-native-art .service-object{width:min(90%,320px)}}
"""
for path in ('styles/main.css','styles/service-page.css'):
    with (root/path).open('a',encoding='utf-8') as f:f.write('\n'+candidate+extra+'\n')
# Page-role artwork only: tab and inline illustrations retain their addressable SVG.
patch('scripts/marks.mjs','  const id=role+\'-\'+key;',"""  if (role==='page' && ['acc','hr','management','restore','reg'].includes(key)) {
    return `<picture class="oi-native-art"><source media="(max-width:480px) and (max-resolution:1.5dppx)" srcset="./media/oi3-${key}-384.webp"><img class="service-object" src="./media/oi3-${key}-896.webp" width="896" height="896" alt="" decoding="async" fetchpriority="high"></picture>`;
  }
  const id=role+'-'+key;""")
paths=[f"media/{r['file']}" for r in records]
patch('scripts/refresh-assets.mjs','const assets = new Set([','const assets = new Set([\n'+''.join(f"  '{p}',\n" for p in paths))
patch('server.mjs',"  ['/media/retina-acc.webp', 'image/webp'],",''.join(f"  ['/{p}', 'image/webp'],\n" for p in paths)+"  ['/media/retina-acc.webp', 'image/webp'],")
(root/'optical-stage-manifest.json').write_text(json.dumps({'status':'STAGING ONLY; hero retains 2.0 animation pending matching refined motion; five service native stills and reviewed CSS integrated','assets':records},indent=2))
print('Staged canonical CSS and 5 responsive native service illustrations; preserved existing hero animation.')
