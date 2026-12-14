"""Reuse approved native frames. Optimize WebP at identical quality; no size waiver."""
import os,json,hashlib,io
from pathlib import Path
from PIL import Image
target=os.environ['TARGET'];p=Path('frames');out=Path('service-candidate');out.mkdir()
def sha(b):return hashlib.sha256(b).hexdigest()
chunks=[json.loads(n.read_text()) for n in sorted(p.glob('chunk-*.json'))]
assert len(chunks)==(6 if target=='hr' else 4)
ranges=[c['frame_range'] for c in chunks];assert [f for a,b in ranges for f in range(a,b+1)]==list(range(1,37))
for key in ('source_sha256','material_script_sha256','changes','bounds'):
 assert all(c[key]==chunks[0][key] for c in chunks),key
review=json.loads(Path('native-review.json').read_text())
assert len(review['frames'])==36
ims=[];records=[]
for r in review['frames']:
 f=r['frame'];raw=(p/f'frame-{f:03d}.png').read_bytes();assert sha(raw)==r['sha256']
 im=Image.open(io.BytesIO(raw));im.load();assert im.mode=='RGBA' and im.size==(896,896);ims.append(im)
 assert im.getchannel('A').getextrema()==(0,255)
 records.append({'frame':f,'sha256':sha(raw)})
dur=[round((f+1)*1000/24)-round(f*1000/24) for f in range(36)]
transports=[]
for width in (384,640,896):
 seq=[im.resize((width,width),Image.Resampling.LANCZOS) for im in ims]
 for q,minimize in [(92,False),(92,True)]:
  name=f'{target}-{width}-q{q}'+('-min' if minimize else '')+'.webp'
  path=out/name;seq[0].save(path,save_all=True,append_images=seq[1:],duration=dur,loop=1,quality=q,method=6,alpha_quality=100,minimize_size=minimize)
  with Image.open(path) as dec:
   total=0
   for i in range(dec.n_frames):dec.seek(i);dec.load();total+=dec.info.get('duration',0)
   assert total==1500 and dec.n_frames>=18 and dec.size==(width,width)
  transports.append({'file':name,'width':width,'quality':q,'minimize_size':minimize,'bytes':path.stat().st_size,'sha256':sha(path.read_bytes()),'budget_met':path.stat().st_size<=240000,'decoded_rgba_per_frame':width*width*4})
 seq[-1].save(out/f'{target}-{width}-poster.webp',quality=92,method=6,alpha_quality=100)
(out/'report.json').write_text(json.dumps({'target':target,'frames':records,'chunks':chunks,'transports':transports,'status':'candidate only, high quality preserved, budget exceptions not approved'},indent=2))
