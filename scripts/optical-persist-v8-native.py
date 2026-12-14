"""Persist exact accepted V8 canonical staging and authenticated native lineage."""
from pathlib import Path
import os,json,hashlib,zipfile,io
from PIL import Image
def sha(b):return hashlib.sha256(b).hexdigest()
src=Path(os.environ['V8_SOURCES']);vault=Path('docs/optical-native/archives')
review=Path(os.environ['V8_ARCHIVE']);assert sha(review.read_bytes())=='5b490fcb401aeac05d7d6b33243c70e4f0af45942a1daee36b3aa0258e54501e'
evidence=Path(os.environ['V8_EVIDENCE'])
with zipfile.ZipFile(evidence/'16751093117.zip') as c,zipfile.ZipFile(evidence/'16750663177.zip') as w:
 for z,engine in [(c,'chromium'),(w,'webkit')]:
  r=json.loads(z.read('hero-browser-evidence/report.json'));assert r['engine']==engine and len(r['results'])==24 and not r['failures']
  assert len([x for x in r['results'] if (x.get('replay_pixel_delta') or 0)>.04])==6
  assert len([x for x in r['results'] if x.get('state')=='legacy'])==6
 assert c.read('hero-integration-evidence/canonical.patch')==w.read('hero-integration-evidence/canonical.patch')
 m=json.loads(c.read('hero-integration-evidence/source-manifest.json'))
 assert m==json.loads(w.read('hero-integration-evidence/source-manifest.json'))
 for a in m['assets']:
  b=Path('media',a['file']).read_bytes()
  assert sha(b)==a['sha256'] and len(b)==a['bytes']
  assert b==c.read('media/'+a['file'])==w.read('media/'+a['file'])
with zipfile.ZipFile(review) as z:
 v=json.loads(z.read('validation.json'));assert len(v['frames'])==48
 assert sha((src/'hero-v8-pilot.blend').read_bytes())==v['chunks'][0]['source_sha256']
 for r in v['frames']:assert sha((src/f"frame-{r['frame']:03d}.png").read_bytes())==r['sha256']
 dest=vault/'hero-v8-full.zip'
 with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as out:
  for f in [src/'hero-v8-pilot.blend',*sorted(src.glob('frame-*.png')),*sorted(src.glob('chunk-*.json'))]:out.write(f,arcname=f.name)
  out.writestr('validation.json',z.read('validation.json'))
 assert dest.stat().st_size<95_000_000
 av=vault/'manifest.json';data=json.loads(av.read_text());assert not any(x['key']=='hero-v8-full' for x in data['archives'])
 with zipfile.ZipFile(dest) as q:members=[{'name':i.filename,'bytes':i.file_size} for i in q.infolist()]
 data['archives'].append({'key':'hero-v8-full','id':16740345140,'name':'authenticated original V8 Blender scene and 48 native frames','digest':sha(dest.read_bytes()),'run':49258721691,'head':os.environ['NATIVE_HEAD'],'file':dest.name,'bytes':dest.stat().st_size,'files':members,'review_digest':sha(review.read_bytes())})
 av.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
 ma=Path('docs/optical-lab/release-candidate-assets.json');data=json.loads(ma.read_text())
 for a in m['assets']:
  data['assets'].append({**a,'source':'hero-v8-full','quality':92 if a['motion'] else 94,'final_performance_pending':True})
 ma.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
