"""Pack native service layers, without upscaling."""
from pathlib import Path
from PIL import Image
import sys
key,folder=sys.argv[1:]
parts={'acc':'body key','hr':'back paper0 paper1 front','management':'base 0 1 2 3 arrow','restore':'body check','reg':'page imprint handle'}[key].split()
atlas=Image.new('RGBA',(960,960*len(parts)))
for i,part in enumerate(parts):
    with Image.open(Path(folder)/f'{key}-{part}.png') as original:
        im=original.convert('RGBA')
        assert im.size==(960,960),(key,part,im.size)
        l,t,r,b=im.getbbox()
        assert min(l,t,960-r,960-b)>=2,(key,part,'crop')
        atlas.paste(im,(0,i*960))
dest=Path('media')/f'retina-{key}.webp'
for quality in (88,86,84,82,80):
    atlas.save(dest,method=6,quality=quality,alpha_quality=100)
    if dest.stat().st_size<=240000:break
else:
    raise ValueError(f'{key}: exceeds 240KB at quality 80; review render/encoding')
print(dest,atlas.size,dest.stat().st_size,'quality',quality)
