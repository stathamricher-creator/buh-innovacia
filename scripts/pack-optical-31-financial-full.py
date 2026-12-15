"""Encode original Cycles PNG sequences as finite transparent WebP alternatives."""
from PIL import Image,ImageChops,ImageStat
from pathlib import Path
import sys,json,hashlib
root,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
specs={'documents':(1280,640),'cashflow':(840,540),'finale':(880,670)}
manifest={}
for target,dims in specs.items():
    folder=root/target
    files=sorted(folder.rglob('frame-*.png'))
    assert [p.name for p in files]==[f'frame-{i:03}.png' for i in range(1,49)],(target,len(files))
    chunks=[json.loads(p.read_text()) for p in folder.rglob('chunk-*.json')]
    assert len(chunks)==4 and len({x['source_sha256'] for x in chunks})==1
    assert all(x['fps']==24 and x['samples']==96 and tuple(x['dimensions'])==dims for x in chunks)
    frames=[]
    for p in files:
        with Image.open(p) as im:
            im.load()
            assert im.mode=='RGBA' and im.size==dims and im.getchannel('A').getbbox()
            frames.append(im.copy())
    delta=sum(ImageStat.Stat(ImageChops.difference(frames[0].convert('RGB'),frames[-1].convert('RGB'))).mean)/3
    assert delta>.2,(target,delta)
    assets=[]
    # 42/41ms durations alternate for approximately 24 fps. Six final frames
    # retain the real final pose. WebP may coalesce visually identical frames.
    duration=[42 if i%3!=2 else 41 for i in range(48)]
    for width in sorted({min(dims[0],640),dims[0]}):
        height=round(dims[1]*width/dims[0])
        scaled=[f if f.size==(width,height) else f.resize((width,height),Image.Resampling.LANCZOS) for f in frames]
        name=f'oi31-finance-{target}-{width}-motion.webp';dest=out/name
        scaled[0].save(dest,save_all=True,append_images=scaled[1:],duration=duration,loop=1,quality=92,method=6,alpha_quality=100,minimize_size=True)
        with Image.open(dest) as dec:
            assert dec.is_animated and dec.n_frames>=24 and dec.size==(width,height),(target,width,dec.n_frames)
            n=dec.n_frames;dec.seek(n-1);assert dec.convert('RGBA').getchannel('A').getbbox()
        still=out/f'oi31-finance-{target}-{width}-final.webp'
        scaled[-1].save(still,quality=94,method=6,alpha_quality=100)
        assets.append({'motion':name,'poster':still.name,'dimensions':[width,height],'bytes':dest.stat().st_size,'encoded_frames':n,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest()})
    manifest[target]={'source_sha256':chunks[0]['source_sha256'],'native_dimensions':dims,'native_frames':48,'fps':24,'mean_pixel_delta':delta,'assets':assets}
(out/'manifest.json').write_text(json.dumps(manifest,indent=2))
print(json.dumps(manifest,indent=2))
# Artifact preview uses the actual encoded assets, never changes the production website.
html=['<!doctype html><meta charset="utf-8"><title>Optical 3.1 native cinema preview</title><style>body{background:#102745;color:#edf5ff;font:16px system-ui;margin:32px}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px;margin:32px 0}figure{margin:0;padding:16px;border:1px solid #7898bf;border-radius:20px;background:#1a3358}img{width:100%;height:auto}button{padding:10px 20px}</style><h1>Native financial cinema · 24 fps</h1><p>Actual Cycles frames, alpha-preserving finite WebP.</p>']
for target,entry in manifest.items():
    asset=entry['assets'][-1]
    html.append(f'<h2>{target}</h2><section><figure><img src="{asset["motion"]}"><figcaption>Native motion</figcaption></figure><figure><img src="{asset["poster"]}"><figcaption>Final still</figcaption></figure></section>')
(out/'preview.html').write_text(''.join(html))
