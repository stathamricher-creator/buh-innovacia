"""D08: reproduce each current Optical 3 web image from its retained native original.
No application files are changed; fail on unknown assets, mismatched source, bytes or dimensions.
"""
import json,hashlib,zipfile,io,os,re
from pathlib import Path
from PIL import Image,features
ROOT=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
vault=ROOT/'docs/optical-native/archives'
archive_manifest=json.loads((vault/'manifest.json').read_text())['archives']
source_by_name={a['key']:a for a in archive_manifest}
for a in archive_manifest:
    b=(vault/a['file']).read_bytes()
    assert len(b)==a['bytes'] and sha(b)==a['digest'],a['key']
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        assert z.testzip() is None and any(n.endswith('.blend') for n in z.namelist()),a['key']
assets=json.loads((ROOT/'docs/optical-lab/release-candidate-assets.json').read_text())['assets']
assert {p.name for p in (ROOT/'media').glob('oi3-*.webp')}=={a['file'] for a in assets},'unregistered OI3 asset'
prefix={'accounting':'optical-v3-accounting','hr':'optical-v3-hr','management':'optical-v3-management','restore':'optical-v3-restore','registration':'optical-v3-registration','refined-hero':'optical-hero-refined-assembly'}
prefix.update({f'financial-v4-{k}':f'optical-financial-v4-{k}' for k in ('documents','cashflow','finale')})
prefix['financial-v4-lens']='optical-financial-v4-lens'
prefix['financial-v4-route']='optical-financial-v4-route'
pages=[p for p in ROOT.glob('*.html')]
rows=[]
for a in assets:
    if a['source']=='hero-v8-full':
        source=source_by_name[a['source']]
        with zipfile.ZipFile(vault/source['file']) as z:
            v=json.loads(z.read('validation.json'));assert len(v['frames'])==48
            frames=[]
            for r in v['frames']:
                raw=z.read(f"frame-{r['frame']:03d}.png");assert sha(raw)==r['sha256']
                im=Image.open(io.BytesIO(raw));im.load();assert im.mode=='RGBA' and im.size==(1024,1024)
                frames.append(im.resize(tuple(a['dimensions']),Image.Resampling.LANCZOS))
            output=io.BytesIO()
            if a['motion']:
                durations=[round((f+1)*1000/24)-round(f*1000/24) for f in range(48)]
                frames[0].save(output,format='WEBP',save_all=True,append_images=frames[1:],duration=durations,loop=1,quality=92,method=6,alpha_quality=100)
            else:frames[-1].save(output,format='WEBP',quality=94,method=6,alpha_quality=100)
        actual=(ROOT/'media'/a['file']).read_bytes()
        assert output.getvalue()==actual and sha(actual)==a['sha256'] and len(actual)==a['bytes'],a
        # The existing 240 KB SERVICE budget is unchanged. Hero's existing
        # initial/transport caps remain in site.test.mjs; final J03/J07 pending.
        assert len(actual)<(1500000 if a['motion'] else 85000),a
        assert './media/'+a['file']+'?v='+a['sha256'][:12] in (ROOT/'index.html').read_text()
        assert "'media/"+a['file']+"'" in (ROOT/'scripts/refresh-assets.mjs').read_text()
        assert "'/media/"+a['file']+"'" in (ROOT/'server.mjs').read_text()
        rows.append({**a,'archive':source['file'],'archive_sha256':source['digest'],'byte_reproduced':True,'final_performance_pending':True})
        continue
    if a['source']=='management-motion-full':
        source=source_by_name[a['source']]
        with zipfile.ZipFile(vault/source['file']) as z:
            v=json.loads(z.read('validation.json'));assert len(v['frames'])==36
            frames=[]
            for r in v['frames']:
                raw=z.read(f"frame-{r['frame']:03d}.png");assert sha(raw)==r['sha256']
                im=Image.open(io.BytesIO(raw));im.load();assert im.mode=='RGBA' and im.size==(896,896)
                frames.append(im.resize(tuple(a['dimensions']),Image.Resampling.LANCZOS))
            output=io.BytesIO()
            if a['motion']:
                durations=[round((f+1)*1000/24)-round(f*1000/24) for f in range(36)]
                frames[0].save(output,format='WEBP',save_all=True,append_images=frames[1:],duration=durations,loop=1,quality=a['quality'],method=6,alpha_quality=100)
            else:frames[-1].save(output,format='WEBP',quality=a['quality'],method=6,alpha_quality=100)
        actual=(ROOT/'media'/a['file']).read_bytes()
        assert output.getvalue()==actual and sha(actual)==a['sha256'] and len(actual)==a['bytes']<=240000
        with Image.open(io.BytesIO(actual)) as im:
            assert list(im.size)==a['dimensions']
            if a['motion']:
                duration=0
                for i in range(im.n_frames):im.seek(i);im.load();duration+=im.info.get('duration',0)
                assert duration==1500
        assert './media/'+a['file']+'?v='+a['sha256'][:12] in (ROOT/'upravlencheskiy-uchet.html').read_text()
        assert "'media/"+a['file']+"'" in (ROOT/'scripts/refresh-assets.mjs').read_text()
        assert "'/media/"+a['file']+"'" in (ROOT/'server.mjs').read_text()
        rows.append({**a,'archive':source['file'],'archive_sha256':source['digest'],'byte_reproduced':True})
        continue
    source=source_by_name[prefix[a['source']]]
    with zipfile.ZipFile(vault/source['file']) as z:
        settings=json.loads(z.read('settings.json'))
        financial=a['source'].startswith('financial-v4-')
        native_size=tuple(settings['native_dimensions']) if financial else (1600,1600)
        assert settings['engine']=='CYCLES' and tuple(settings['native_dimensions'] if financial else settings['resolution'])==native_size,settings
        if financial:assert settings['target']==a['source'].removeprefix('financial-v4-')
        native=z.read('scene.png');blend=z.read('scene.blend')
        with Image.open(io.BytesIO(native)) as im:
            im.load();assert im.mode=='RGBA' and im.size==native_size and im.getchannel('A').getextrema()==(0,255)
            assert a['dimensions'][0]<=im.width and a['dimensions'][1]<=im.height
            res=im if tuple(a['dimensions'])==im.size else im.resize(tuple(a['dimensions']),Image.Resampling.LANCZOS)
            output=io.BytesIO();res.save(output,format='WEBP',quality=94 if financial else 92,method=6,alpha_quality=100)
    actual=(ROOT/'media'/a['file']).read_bytes()
    assert len(actual)==a['bytes'] and sha(actual)==a['sha256'] and len(actual)<=240000,a
    assert output.getvalue()==actual,('not byte-identical',a['file'],sha(output.getvalue()),sha(actual))
    with Image.open(io.BytesIO(actual)) as im:assert im.mode=='RGBA' and list(im.size)==a['dimensions']
    ver=a['sha256'][:12];refs=[]
    for p in pages:
        text=p.read_text()
        found=re.findall(r'\./media/'+re.escape(a['file'])+r'(?:\?v=([0-9a-f]{12}))?',text)
        if found:assert all(v==ver for v in found),(p.name,a['file'],found);refs.append(p.name)
    if a.get('retained_only'):assert a['file'] in ('oi3-management-384.webp','oi3-management-896.webp') and not refs,a['file']
    elif a['source']!='refined-hero':assert refs,a['file']
    assert "'media/"+a['file']+"'" in (ROOT/'scripts/refresh-assets.mjs').read_text()
    assert "'/media/"+a['file']+"'" in (ROOT/'server.mjs').read_text()
    rows.append({**a,'archive':source['file'],'archive_sha256':source['digest'],'render_run':source['run'],'render_head':source['head'],'original_png_sha256':sha(native),'original_blend_sha256':sha(blend),'cache_version':ver,'active_page_refs':refs,'byte_reproduced':True})
report={'status':'all current OI3 web assets reproduced from authenticated native sources; future motion integration remains separate','archives_verified':len(archive_manifest),'archive_bytes':sum(a['bytes'] for a in archive_manifest),'encoder':features.version('webp'),'assets':rows}
output=Path(os.environ.get('OUT','native-lineage.json'));output.write_text(json.dumps(report,indent=2)+'\n')
print(f"{len(rows)} exact web assets, {len(archive_manifest)} original archives verified")
