"""Disposable E01/E02/E05 candidate from authenticated native vault.
No new financial numbers. Existing HTML source data, controls and links stay canonical.
"""
import json,hashlib,zipfile,io,re
from pathlib import Path
from PIL import Image
root=Path.cwd()
def sha(b):return hashlib.sha256(b).hexdigest()
vault=root/'docs/optical-native/archives'
archive={a['key']:a for a in json.loads((vault/'manifest.json').read_text())['archives']}
manifest=root/'docs/optical-lab/release-candidate-assets.json'
data=json.loads(manifest.read_text())
specs={
 'documents':(1280,640,95000,'5666dc0198edc4071143d285df560b984b19cffe6a796aa137ba22f1c04ee595'),
 'cashflow':(840,540,90000,'02fcf812f1d418b7f6e772afd4217bf653a240701d97d408c8ba582172c4322e'),
 'finale':(880,670,130000,'a913d1b6875b02530487186bd2c6f2c55eb31af875f83dd8afaa15f5c52fccbd')}
assets={}
for key,(w,h,budget,digest) in specs.items():
    source=archive['optical-financial-v4-'+key];raw=(vault/source['file']).read_bytes()
    assert sha(raw)==source['digest'] and len(raw)==source['bytes'] and source['run']==49205525528
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None
        settings=json.loads(z.read('settings.json'));v=json.loads(z.read('validation.json'))
        png=z.read('scene.png');webp=z.read('candidate-q94.webp')
        assert settings['engine']=='CYCLES' and settings['native_dimensions']==[w,h] and settings['target']==key
        assert sha(png)==v['native_sha256'] and sha(webp)==digest and len(webp)<=budget
        im=Image.open(io.BytesIO(png));im.load();assert im.mode=='RGBA' and im.size==(w,h)
        out=io.BytesIO();im.save(out,format='WEBP',quality=94,method=6,alpha_quality=100)
        assert out.getvalue()==webp,('encoder mismatch',key,sha(out.getvalue()))
        dec=Image.open(io.BytesIO(webp));assert dec.size==(w,h) and dec.getchannel('A').tobytes()==im.getchannel('A').tobytes()
    name='oi3-finance-'+key+'.webp';p=root/'media'/name;assert not p.exists();p.write_bytes(webp)
    assert not any(a['file']==name for a in data['assets'])
    data['assets'].append({'file':name,'bytes':len(webp),'dimensions':[w,h],'sha256':digest,'source':'financial-v4-'+key})
    assets[key]=(name,w,h)
data['status']='STAGING ONLY; three native financial stills candidate; original hero remains; final review pending'
manifest.write_text(json.dumps(data,indent=2)+'\n')
def edit(path,old,new):
    p=root/path;s=p.read_text();assert s.count(old)==1,(path,old[:100],s.count(old));p.write_text(s.replace(old,new))
for path,anchor,fmt in [('scripts/refresh-assets.mjs',"  'media/oi3-acc-384.webp',",lambda n:"  'media/"+n+"',"),('server.mjs',"  ['/media/oi3-acc-384.webp', 'image/webp'],",lambda n:"  ['/media/"+n+"', 'image/webp'],")]:
    edit(path,anchor,'\n'.join(fmt(n) for n,_,_ in assets.values())+'\n'+anchor)
def img(key,cls):
    n,w,h=assets[key];return f'<img class="{cls}" src="./media/{n}" width="{w}" height="{h}" alt="" loading="lazy" decoding="async" aria-hidden="true">'
p=root/'index.html';s=p.read_text()
anchor='    </div>\n    <figure class="report pane"'
assert s.count(anchor)==1
s=s.replace(anchor,'      '+img('documents','oi-finance-documents')+'\n'+anchor)
s,n=re.subn(r'(<figure class="finance-object" aria-hidden="true">)\s*<svg class="finance-orbit-art"[\s\S]*?</svg>\s*(</figure>)',lambda m:m[1]+'\n '+img('cashflow','finance-orbit-art oi-finance-native')+'\n'+m[2],s);assert n==1
s,n=re.subn(r'<svg class="delivery-art"[\s\S]*?</svg>',lambda _:img('finale','delivery-art oi-finance-native'),s);assert n==1
p.write_text(s)
p=root/'styles/main.css';s=p.read_text()
s+='''
/* Native optical financial illustrations: no text or data baked into art. */
.home-page .oi-finance-documents{
 display:block;width:min(100%,520px);height:auto;margin:clamp(16px,2.4vw,30px) 0 0;
 object-fit:contain;pointer-events:none
}
.home-page .oi-finance-native{object-fit:contain;pointer-events:none}
.home-page .delivery-stage .oi-finance-native{width:min(100%,440px)}
@media(max-width:720px){
 .home-page .oi-finance-documents{width:min(100%,360px);margin:18px auto 0}
 .home-page .delivery-stage .oi-finance-native{width:min(100%,300px)}
}
@media(forced-colors:active){
 .home-page .oi-finance-documents,.home-page .oi-finance-native{display:none}
}
'''
p.write_text(s)
# Preserve the existing single finite-motion owner; native images have no SVG children.
edit('theme.js',"    }else if(target.matches('.studio-calendar,.finance-orbit-art')){","    }else if(target.matches('.oi-finance-native')){\n      lift(target,8,480);\n    }else if(target.matches('.studio-calendar,.finance-orbit-art')){")
# Extend, do not bypass, the original exact native lineage guard.
p=root/'test/optical-native-lineage.py';s=p.read_text()
anchor="pages=[p for p in ROOT.glob('*.html')]"
assert s.count(anchor)==1;s=s.replace(anchor,"prefix.update({f'financial-v4-{k}':f'optical-financial-v4-{k}' for k in ('documents','cashflow','finale')})\n"+anchor)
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
assert s.count(old)==1;s=s.replace(old,new);p.write_text(s)
