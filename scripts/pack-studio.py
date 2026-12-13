"""Pack Blender plates and the 24-frame spin. Run from repository root.
python scripts/pack-studio.py /tmp/art /tmp/turn
"""
from pathlib import Path
import sys
from PIL import Image
art,turn=map(Path,sys.argv[1:])
def pack(image,name):
    dest=Path('media')/f'studio-{name}.webp'
    image.save(dest,method=4,quality=82)
    print(dest,dest.stat().st_size)
for name,width in [('board',1050),('dates',736)]:
    src=Image.open(art/f'studio-{name}.png').convert('RGBA')
    assert src.getbbox()[0]>0 and src.getbbox()[2]<src.width, name
    src.thumbnail((width,width),Image.Resampling.LANCZOS)
    pack(src,name)
strip=Image.new('RGBA',(24*224,224))
for i in range(24):
    src=Image.open(turn/f'turn-{i:02}.png').convert('RGBA')
    strip.paste(src.resize((224,224),Image.Resampling.LANCZOS),(i*224,0))
pack(strip,'turn')
