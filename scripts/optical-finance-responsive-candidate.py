"""Responsive native financial art: preserve original q94 full resolution, derive smaller tiers from exact Cycles PNG."""
import json,hashlib,zipfile,io,re
from pathlib import Path
from PIL import Image
def sha(b):return hashlib.sha256(b).hexdigest()
vault=Path('docs/optical-native/archives')
sources={a['key']:a for a in json.loads((vault/'manifest.json').read_text())['archives']}
mp=Path('docs/optical-lab/release-candidate-assets.json');manifest=json.loads(mp.read_text())
html=Path('index.html');s=html.read_text()
new=[]
specs={'documents':([384,640,960], '(max-width: 720px) min(360px, 90vw), 520px'),
       'cashflow':([320,480,640], '(max-width: 480px) 275px, (max-width: 900px) 330px, 420px'),
       'finale':([320,480,640], '(max-width: 720px) 300px, 440px')}
for key,(widths,sizes) in specs.items():
    source=sources['optical-financial-v4-'+key];raw=(vault/source['file']).read_bytes()
    assert sha(raw)==source['digest'] and len(raw)==source['bytes']
    original=next(a for a in manifest['assets'] if a['file']=='oi3-finance-'+key+'.webp')
    assert sha((Path('media')/original['file']).read_bytes())==original['sha256']
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        settings=json.loads(z.read('settings.json'));im=Image.open(io.BytesIO(z.read('scene.png')));im.load()
        assert settings['engine']=='CYCLES' and im.mode=='RGBA' and list(im.size)==original['dimensions']
        w,h=im.size
        src=[]
        for width in widths:
            size=(width,round(h*width/w));res=im.resize(size,Image.Resampling.LANCZOS)
            buf=io.BytesIO();res.save(buf,format='WEBP',quality=94,method=6,alpha_quality=100)
            b=buf.getvalue();dec=Image.open(io.BytesIO(b));assert dec.size==size and dec.getchannel('A').tobytes()==res.getchannel('A').tobytes()
            assert len(b)<original['bytes']
            name=f'oi3-finance-{key}-{width}.webp';p=Path('media')/name;assert not p.exists();p.write_bytes(b)
            record={'file':name,'bytes':len(b),'dimensions':list(size),'sha256':sha(b),'source':original['source']};new.append(record)
            src.append(f"./media/{name}?v={record['sha256'][:12]} {width}w")
        src.append(f"./media/{original['file']}?v={original['sha256'][:12]} {w}w")
        old=f'src="./media/{original["file"]}?v={original["sha256"][:12]}"'
        assert s.count(old)==1
        s=s.replace(old,old+' srcset="'+', '.join(src)+'" sizes="'+sizes+'"')
html.write_text(s)
manifest['assets'].extend(new);mp.write_text(json.dumps(manifest,indent=2)+'\n')
for path,anchor,line in [('scripts/refresh-assets.mjs',"  'media/oi3-finance-documents.webp',",lambda n:"  'media/"+n+"',"),('server.mjs',"  ['/media/oi3-finance-documents.webp', 'image/webp'],",lambda n:"  ['/media/"+n+"', 'image/webp'],")]:
    p=Path(path);s=p.read_text();assert s.count(anchor)==1
    p.write_text(s.replace(anchor,'\n'.join(line(a['file']) for a in new)+'\n'+anchor))
# Stamp every finance candidate in width-descriptor srcsets, while preserving all unrelated attributes.
p=Path('scripts/refresh-assets.mjs');s=p.read_text()
anchor='  return staticSecurity(versions).replace('
assert s.count(anchor)==1
s=s.replace(anchor,'''  const responsive = versions.replace(/srcset="([^"]+)"/g, (tag, list) => {
    const stamped = list.replace(/\\.\\/(media\\/oi3-finance-[\\w-]+\\.webp)(?:\\?v=[0-9a-f]{12})?(?=\\s+\\d+w)/g, (original, path) => {
      if (!assets.has(path)) throw new Error('Unlisted responsive asset ' + path);
      return './' + path + '?v=' + assetHash(path);
    });
    return 'srcset="' + stamped + '"';
  });
  return staticSecurity(responsive).replace(''')
p.write_text(s)
p=Path('test/optical-native-lineage.py');s=p.read_text()
old="native_size=tuple(a['dimensions']) if financial else (1600,1600)"
assert s.count(old)==1;s=s.replace(old,"native_size=tuple(settings['native_dimensions']) if financial else (1600,1600)")
old="res=im if financial else im.resize(tuple(a['dimensions']),Image.Resampling.LANCZOS)"
assert s.count(old)==1;s=s.replace(old,"assert a['dimensions'][0]<=im.width and a['dimensions'][1]<=im.height\n            res=im if tuple(a['dimensions'])==im.size else im.resize(tuple(a['dimensions']),Image.Resampling.LANCZOS)")
p.write_text(s)
