"""Static source and authenticated bytes gate; not browser playback proof."""
import hashlib,json,re
from pathlib import Path
from html.parser import HTMLParser
class Markup(HTMLParser):
    def __init__(self):
        super().__init__();self.scenes=[];self.refs=[];self.templates=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'data-home-cinema' in a:self.scenes.append(a['data-home-cinema'])
        if tag=='template':self.templates+=1
        if tag=='img' and 'data-motion-full' in a:
            assert self.templates>0 and 'src' not in a and a['data-duration-ms']=='2000'
            self.refs.append(a)
    def handle_endtag(self,tag):
        if tag=='template':self.templates-=1
html=Path('index.html').read_text();p=Markup();p.feed(html)
assert len(p.scenes)==8 and len(set(p.scenes))==8,p.scenes
assert set(p.scenes)=={'acc','hr','restore','reg','management','finance-documents','finance-cashflow','finance-finale'}
assert len(p.refs)==3
proof=json.loads(Path('docs/optical-lab/optical-31-financial-cinema-import.json').read_text())
used=set()
for a in p.refs:
    for key in ('data-motion640','data-motion-full','data-poster640','data-poster-full'):
        match=re.fullmatch(r'\./(media/oi31-finance-[\w-]+\.webp)\?v=([a-f0-9]{12})',a[key])
        assert match,a[key]
        path,version=match.groups();used.add(path)
        raw=Path(path).read_bytes();digest=hashlib.sha256(raw).hexdigest()
        assert proof['files'][path]=={'sha256':digest,'bytes':len(raw)}
        assert version==digest[:12]
        assert f"'{path}'" in Path('scripts/refresh-assets.mjs').read_text()
        assert f"'/{path}', 'image/webp'" in Path('server.mjs').read_text()
assert used==set(proof['files'])
for target in ('documents','cashflow','finale'):
    assert f'media/oi3-finance-{target}.webp?' in html
print('Eight distinct home scenes; all twelve original files fingerprinted and registered.')

# Check the actual RIFF timeline rather than trusting a hard-coded UI timeout.
# No image decoder or browser dependency is required for this structural gate.
def webp_chunks(raw):
    assert raw[:4]==b'RIFF' and raw[8:12]==b'WEBP'
    assert int.from_bytes(raw[4:8],'little')+8==len(raw)
    offset=12
    while offset<len(raw):
        assert offset+8<=len(raw)
        kind=raw[offset:offset+4]
        size=int.from_bytes(raw[offset+4:offset+8],'little')
        end=offset+8+size
        assert end+(size%2)<=len(raw)
        yield kind,raw[offset+8:end]
        offset=end+(size%2)
    assert offset==len(raw)

for target,scene in proof['manifest'].items():
    assert scene['fps']==24 and scene['native_frames']==48
    for asset in scene['assets']:
        motion=Path('media',asset['motion']).read_bytes()
        poster=Path('media',asset['poster']).read_bytes()
        chunks=list(webp_chunks(motion))
        frames=[payload for kind,payload in chunks if kind==b'ANMF']
        headers=[payload for kind,payload in chunks if kind==b'ANIM']
        assert len(headers)==1 and len(headers[0])==6
        assert int.from_bytes(headers[0][4:6],'little')==1,asset['motion']
        assert len(frames)==asset['encoded_frames']==42
        assert all(len(frame)>=16 for frame in frames)
        durations=[int.from_bytes(frame[12:15],'little') for frame in frames]
        assert all(duration>0 for duration in durations)
        assert sum(durations)==2000,(asset['motion'],durations)
        assert not any(kind in (b'ANIM',b'ANMF') for kind,_ in webp_chunks(poster))
print('Six finite WebP timelines match the two-second handoff; six posters are static.')
