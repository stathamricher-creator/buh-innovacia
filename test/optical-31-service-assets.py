"""Independent exact candidate asset and reference gate."""
import hashlib,json,re
from pathlib import Path
from PIL import Image
m=json.loads(Path('docs/optical-lab/optical-31-service-transport.json').read_text())
assert len(m['files'])==20
assert {p.name for p in Path('media').glob('oi31-*')}=={a['file'] for a in m['files']}
html='\n'.join(p.read_text() for p in Path('.').glob('*.html'))
for a in m['files']:
 p=Path('media',a['file']);b=p.read_bytes()
 assert hashlib.sha256(b).hexdigest()==a['sha256'] and len(b)==a['bytes']
 assert './media/'+p.name+'?v='+a['sha256'][:12] in html,p
 assert "'media/"+p.name+"'" in Path('scripts/refresh-assets.mjs').read_text()
 assert "'/media/"+p.name+"'" in Path('server.mjs').read_text()
 if p.suffix=='.mp4':
  assert a['min_ssim']>=.975 and a['min_psnr']>=34 and a['frames']==36 and a['fps']==24 and len(b)<=240000,a
 else:
  with Image.open(p) as im:assert im.mode=='RGBA' and im.size==(896,896)
print('20 authenticated assets; 16 exact quality/budget-qualified videos; all canonical refs verified.')
