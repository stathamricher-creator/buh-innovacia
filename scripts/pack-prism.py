"""Pack tiles into transparent WebP. python scripts/pack-prism.py /tmp/prism"""
from pathlib import Path
from PIL import Image
import sys
src=Path(sys.argv[1])
def pack(name,parts,side,cols=1,q=86):
    paths=[src/(p+'.png') for p in parts]
    if not all(p.is_file() for p in paths):
        raise FileNotFoundError(name)

    atlas=Image.new('RGBA',(side*cols,side*(len(parts)//cols)))
    for i,p in enumerate(paths):
        im=Image.open(p).convert('RGBA')
        l,t,r,b=im.getbbox()
        if min(l,t,im.width-r,im.height-b)<2:raise ValueError(f'Check crop: {p}')
        im=im.resize((side,side),Image.Resampling.LANCZOS)
        atlas.paste(im,(i%cols*side,i//cols*side))
    dest=Path('media')/f'prism-{name}.webp'
    atlas.save(dest,method=4,quality=q)
    print(dest,dest.stat().st_size)
pack('hero',['foundation','sheet','crystal','columns'],1120,2,88)
pack('seal',['coin'],448,1,86)
pack('motion',[f'turn-{i:02}' for i in range(32)],288,8,78)
mini=Image.new("RGBA",(176,880))
for key,parts in dict(acc='body key',hr='back paper0 paper1 front',management='base 0 1 2 3 arrow',restore='body check',reg='page imprint handle').items():
    pack(key,[key+'-'+part for part in parts.split()],512)
    ix=['acc','hr','management','restore','reg'].index(key)
    layers=Image.new('RGBA',(176,176))
    for part in parts.split():
        tile=Image.open(src/f'{key}-{part}.png').convert('RGBA').resize((176,176),Image.Resampling.LANCZOS)
        layers.alpha_composite(tile)
    mini.paste(layers,(0,176*ix))
mini.save('media/prism-tabs.webp',method=4,quality=88)
