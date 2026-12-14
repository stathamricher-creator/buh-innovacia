"""Verify true Cycles native outputs, alpha and local web review variants."""
from pathlib import Path
import sys,json,hashlib
from PIL import Image
target=sys.argv[1];out=Path(sys.argv[2])
settings=json.loads((out/'settings.json').read_text());assert settings['target']==target and settings['engine']=='CYCLES' and settings['blender'].startswith('4.3.2') and settings['samples']==192
materials=settings['materials']
assert len(materials)==4
assert any('ShaderNodeVolumeAbsorption' in x['nodes'] for x in materials.values())
assert any('ShaderNodeBump' in x['nodes'] for x in materials.values())
assert any('ShaderNodeTangent' in x['nodes'] for x in materials.values())
size=tuple(settings['resolution'])
native=out/('material-alpha.png' if target=='materials' else 'scene.png')
with Image.open(native) as im:
    im.load();assert im.mode=='RGBA' and im.size==size
    alpha=im.getchannel('A');bounds=alpha.getbbox();assert bounds and alpha.getextrema()==(0,255)
    w,h=size;assert min(bounds[0],bounds[1],w-bounds[2],h-bounds[3])>=12,bounds
    if target=='materials':
        assert {o['name'] for o in settings['text']}=={'Satin visible label','Paper title','Paper embossed title'}
        for theme in ('light','dark'):
            with Image.open(out/f'material-{theme}.png') as physical:
                physical.load();assert physical.size==size
                physical.convert('RGB').resize((1200,900),Image.Resampling.LANCZOS).save(out/f'{theme}-review.webp',quality=94,method=6)
        im.resize((1200,900),Image.Resampling.LANCZOS).save(out/'alpha-review.webp',quality=94,method=6,alpha_quality=100)
        for name in ('light','dark','alpha'):assert (out/f'material-{name}.blend').stat().st_size>10000
    else:
        assert settings['labels'].count('УЧЁТ')>=2 and 'ОТЧЁТ' in settings['labels']
        assert all(m['slots']>0 for m in materials.values())
        assert (out/'scene.blend').stat().st_size>10000
        for theme,bg in [('light','#edf3fa'),('dark','#081229')]:
            canvas=Image.new('RGBA',im.size,bg);canvas.alpha_composite(im)
            canvas.convert('RGB').resize((1000,1000),Image.Resampling.LANCZOS).save(out/f'{theme}-review.webp',quality=94,method=6)
        im.save(out/'candidate.webp',quality=94,method=6,alpha_quality=100)
        with Image.open(out/'candidate.webp') as dec:
            assert dec.size==size and dec.getchannel('A').tobytes()==alpha.tobytes()
    report={'target':target,'alpha_bounds':bounds,'native_sha256':hashlib.sha256(native.read_bytes()).hexdigest(),'size':size,'status':'technical verification only; actual visual review and acceptance separate'}
(out/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
