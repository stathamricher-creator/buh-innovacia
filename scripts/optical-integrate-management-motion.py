"""Materialize exact reviewed management motion and preserve all native inputs."""
import hashlib,json,zipfile,io,os,re
from pathlib import Path
from PIL import Image
root=Path.cwd()
def sha(b):return hashlib.sha256(b).hexdigest()
def patch(path,old,new):
 p=Path(path);s=p.read_text();assert s.count(old)==1,(path,old);p.write_text(s.replace(old,new,1))
archive=Path(os.environ['MOTION_ARCHIVE'])
assert sha(archive.read_bytes())=='7fecfa5c917695f285ed07169167e87df9ce2e8a90bb91f793dfac03e87d311d'
vault=Path('docs/optical-native/archives')
source=Path(os.environ['MOTION_FRAMES'])
with zipfile.ZipFile(archive) as z:
 v=json.loads(z.read('validation.json'));assert v['target']=='management' and len(v['frames'])==36
 ims=[]
 for r in v['frames']:
  f=source/f"frame-{r['frame']:03d}.png";raw=f.read_bytes();assert sha(raw)==r['sha256']
  im=Image.open(io.BytesIO(raw));im.load();assert im.mode=='RGBA' and im.size==(896,896);ims.append(im)
 assert len(ims)==36
 blend=source/'management-physical-motion.blend';assert blend.is_file()
 out=vault/'management-motion-full.zip'
 with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as nz:
  for f in [blend,*sorted(source.glob('frame-*.png')),*sorted(source.glob('chunk-*.json'))]:
   nz.write(f,arcname=f.name)
  nz.writestr('validation.json',z.read('validation.json'))
 assert out.stat().st_size<95_000_000
 av=vault/'manifest.json';m=json.loads(av.read_text())
 assert not any(a['key']=='management-motion-full' for a in m['archives'])
 with zipfile.ZipFile(out) as nz:members=[{'name':i.filename,'bytes':i.file_size} for i in nz.infolist()]
 m['archives'].append({'key':'management-motion-full','id':16738975391,'name':'authenticated native frames from four render chunks; review 16738975391','digest':sha(out.read_bytes()),'run':49258475441,'head':'3f937b97a68298d3701fe0e904ec1187fee4e97d','file':out.name,'bytes':out.stat().st_size,'files':members,'review_digest':sha(archive.read_bytes())})
 av.write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n')
 ma=Path('docs/optical-lab/release-candidate-assets.json');m=json.loads(ma.read_text())
 for a in m['assets']:
  if a['file'] in ('oi3-management-384.webp','oi3-management-896.webp'):a['retained_only']=True
 names=[];dur=[round((f+1)*1000/24)-round(f*1000/24) for f in range(36)]
 for width,q in ((384,92),(640,92),(896,86)):
  seq=[im.resize((width,width),Image.Resampling.LANCZOS) for im in ims]
  for kind in (f'q{q}','poster'):
   # 640 poster not used by current picture; only retain actual deployed tiers.
   if width==640 and kind=='poster':continue
   name=f'management-{width}-{kind}.webp';raw=z.read(name)
   output=io.BytesIO()
   if kind=='poster':seq[-1].save(output,format='WEBP',quality=92,method=6,alpha_quality=100)
   else:seq[0].save(output,format='WEBP',save_all=True,append_images=seq[1:],duration=dur,loop=1,quality=q,method=6,alpha_quality=100)
   assert output.getvalue()==raw,(name,'native reproduction')
   dest='oi3-'+name;Path('media',dest).write_bytes(raw);names.append(dest)
   m['assets'].append({'file':dest,'bytes':len(raw),'dimensions':[width,width],'sha256':sha(raw),'source':'management-motion-full','motion':kind!='poster','quality':92 if kind=='poster' else q})
 ma.write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n')
# Use the exact reviewed controller, scoped to only markup with motion sources.
js=Path('test/optical-service-motion-controller.js').read_text()
assert js.count("if(!picture)return;")==1
js=js.replace("if(!picture)return;","if(!picture?.dataset.motion384)return;")
p=Path('site.js');p.write_text(p.read_text().rstrip()+'\n\n'+js+'\n')
css=Path('test/optical-service-motion-controller.css').read_text()
p=Path('styles/service-page.css');p.write_text(p.read_text().rstrip()+'\n\n@media screen{\n'+css+'\n}\n')
old="  if (role==='page' && ['acc','hr','management','restore','reg'].includes(key)) {"
new="""  if (role==='page' && key==='management') {
    return `<div class="oi-motion-wrap"><picture class="oi-native-art" data-motion384="./media/oi3-management-384-q92.webp" data-motion640="./media/oi3-management-640-q92.webp" data-motion896="./media/oi3-management-896-q86.webp"><source media="(max-width:480px) and (max-resolution:1.5dppx)" srcset="./media/oi3-management-384-poster.webp"><img class="oi-motion-art" src="./media/oi3-management-896-poster.webp" width="896" height="896" alt="" decoding="async" fetchpriority="high"></picture></div>`;
  }
"""+old
patch('scripts/marks.mjs',old,new)
patch('scripts/refresh-assets.mjs',"  'media/oi3-management-384.webp',","".join("  'media/"+n+"',\n" for n in names)+"  'media/oi3-management-384.webp',")
patch('scripts/refresh-assets.mjs','(?:webm|mp4|frames|plates|seal|spin)','(?:webm|mp4|frames|plates|seal|spin|motion384|motion640|motion896)')
patch('server.mjs',"  ['/media/oi3-management-384.webp', 'image/webp'],","".join("  ['/media/"+n+"', 'image/webp'],\n" for n in names)+"  ['/media/oi3-management-384.webp', 'image/webp'],")
# Expand the existing byte-for-byte native lineage guard for this new archive type.
p=Path('test/optical-native-lineage.py');s=p.read_text()
old="    source=source_by_name[prefix[a['source']]]"
assert s.count(old)==1
s=s.replace(old,"""    if a['source']=='management-motion-full':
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
    source=source_by_name[prefix[a['source']]]""")
s=s.replace("    if a['source']!='refined-hero':assert refs,a['file']","    if a.get('retained_only'):assert a['file'] in ('oi3-management-384.webp','oi3-management-896.webp') and not refs,a['file']\n    elif a['source']!='refined-hero':assert refs,a['file']")
p.write_text(s)
