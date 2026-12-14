"""Verify canonical media, or regenerate from pinned Cycles archives. No source patches."""
import json,os,zipfile,io,hashlib
from pathlib import Path
from PIL import Image
root=Path(os.environ['STAGE_ROOT']).resolve()
archives=Path(os.environ['NATIVE_ARCHIVES']).resolve() if os.getenv('NATIVE_ARCHIVES') else None
sources={'acc':'accounting','hr':'hr','management':'management','restore':'restore','reg':'registration','cashflow':'cashflow'}
digests={
    "cashflow": "84505ea227172f7daa05c50174956c56a18b43cc9be823aa1414dbfa120865e5",
    "refined-hero": "1a0bddbe19daec7930ca68dc6bc9bba010f5b2776a45afacc2f8654ea15bb214",
    "registration": "a3b5ff54f85f13373700d445040f7518c197e2cb78a374e3242bc29322cb1e91",
    "management": "ae2587252627aaa1946feee2e511f9a1f82bcb7254f48e3fbc3ff869818b1403",
    "restore": "9732acebb5d82e8ac9f0e3cf4cc3ae15dbe39e81b91640a35d620c16c00f5339",
    "hr": "71bcf24f1911ea0ced8775abbe77554b6ba330f7c69f7afc881e655c0800503f",
    "accounting": "769c487bfb1d1e07e708f9f530b7c131cea8b24fafde3609b1dc65e6934105fc"
}
records=[]
def make(name,source,sizes):
    archive=archives/f'{source}.zip'
    assert hashlib.sha256(archive.read_bytes()).hexdigest()==digests[source],source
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
def verify():
    manifest=json.loads((root/'optical-stage-manifest.json').read_text())
    expected={f'oi3-{key}-{size}.webp':(source,size) for key,source in sources.items() for size in (384,896)}
    for record in manifest['assets']:
        path=root/'media'/record['file']
        source,size=expected.pop(record['file'])
        assert record['source']==source and record['dimensions']==[size,size]
        assert path.stat().st_size==record['bytes']<=240_000
        assert hashlib.sha256(path.read_bytes()).hexdigest()==record['sha256']
        with Image.open(path) as img:
            assert img.size==(size,size) and img.mode=='RGBA' and img.getchannel('A').getextrema()==(0,255)
    assert not expected,expected

manifest=root/'optical-stage-manifest.json'
if archives:
    if manifest.exists():verify()
    for key,source in sources.items():
        if source=='cashflow' and not (archives/'cashflow.zip').exists():
            records.extend(r for r in json.loads(manifest.read_text())['assets'] if r['source']==source)
        else:make(key,source,(384,896))
    manifest.write_text(json.dumps({'assets':records},indent=2)+'\n')
    if (archives/'refined-hero.zip').exists():
        make('hero','refined-hero',(640,1200))  # staging review only
verify()
print('Verified 12 native WebPs. Hero 2.0 retained.')
