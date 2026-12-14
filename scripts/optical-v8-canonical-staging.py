"""Canonical V8 integration staging; no branch push or deployment.
Exact reviewed assets, original 19-layer Canvas fallback, native poster first.
"""
from pathlib import Path
import os,json,hashlib,zipfile,io,re
from PIL import Image
root=Path.cwd();out=Path('hero-integration-evidence');out.mkdir(exist_ok=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def patch(file,a,b):
 p=Path(file);s=p.read_text();assert s.count(a)==1,(file,a);p.write_text(s.replace(a,b,1))
archive=Path(os.environ['V8_ARCHIVE']);assert sha(archive.read_bytes())=='5b490fcb401aeac05d7d6b33243c70e4f0af45942a1daee36b3aa0258e54501e'
names=[];urls={};posters={};assets=[]
with zipfile.ZipFile(archive) as z:
 v=json.loads(z.read('validation.json'));assert len(v['frames'])==48
 for w in (640,896,1024):
  for suffix in ('','-poster'):
   name=f'hero-v8-{w}{suffix}.webp';raw=z.read(name)
   with Image.open(io.BytesIO(raw)) as im:
    assert im.size==(w,w)
    if not suffix:
     duration=0
     for i in range(im.n_frames):im.seek(i);im.load();duration+=im.info.get('duration',0)
     assert duration==2000 and im.n_frames>=24 and im.info.get('loop')==1
   dest='oi3-'+name;Path('media',dest).write_bytes(raw);names.append(dest)
   assets.append({'file':dest,'bytes':len(raw),'sha256':sha(raw),'dimensions':[w,w],'source_artifact':16740345140,'motion':not suffix})
   (posters if suffix else urls)[w]='./media/'+dest
html=Path('index.html').read_text();start=html.index('<figure class="hero-scene"');end=html.index('</figure>',start)+9
old=html[start:end];button=old[old.index('<button type="button" id="replay"'):old.index('</button>')+9]
legacy=old[old.index('<div class="studio"'):old.index('<button type="button" id="replay"')].strip()
ring='<svg class="oi-aperture-ring" viewBox="0 0 840 720" aria-hidden="true" fill="none"><g transform="rotate(-24 420 360)"><ellipse cx="420" cy="360" rx="370" ry="226" stroke="currentColor" stroke-opacity=".28"/><path d="M50 360a370 226 0 0 1 270-217M790 360a370 226 0 0 1-270 217" stroke="currentColor" stroke-opacity=".78" stroke-width="1.8" stroke-linecap="round"/><circle cx="50" cy="360" r="5" fill="currentColor" stroke="white" stroke-width="2"/><circle cx="790" cy="360" r="5" fill="currentColor" stroke="white" stroke-width="2"/></g></svg>'
markup='<figure class="hero-scene interactive oi-v8-candidate" id="scene" data-oi-native-hero="true" aria-label="Документы объединяются в финансовый отчёт"><div class="oi-native-hero" aria-hidden="true" '+ ' '.join(f'data-motion{w}="{u}"' for w,u in urls.items())+'>'
markup+=ring+f'<img class="oi-hero-art oi-hero-poster" src="{posters[640]}" srcset="{posters[640]} 640w, {posters[896]} 896w, {posters[1024]} 1024w" sizes="(max-width:900px) 445px, 640px" width="640" height="640" alt="" fetchpriority="high"></div><template id="oiLegacyHero">'+legacy+'</template>'+button+'</figure>'
Path('index.html').write_text(html[:start]+markup+html[end:])
# Keep original Canvas implementation available in the same original JS resource.
p=Path('folio.js');s=p.read_text();assert s.count('(() => {')>=1 and s.rstrip().endswith('})();')
s=s.replace('(() => {','function startLegacyHero() {',1)
s=s.rstrip()[:-5]+'}\n'
# Check original wrapper transformed exactly, not a minified rewrite of legacy code.
assert s.endswith('}\n') and 'function startLegacyHero() {' in s
controller=Path('test/optical-v8-motion-controller.js').read_text()
controller=controller.replace("if(!scene)return;","if(!scene){startLegacyHero();return;}",1)
controller=controller.replace("let visible=false,played=false,active=null,token=0,timer=0,failed=false;","let visible=false,played=false,active=null,token=0,timer=0,failed=false,ready=false,legacy=false;",1)
controller=controller.replace("const allowed=()=>visible","const allowed=()=>!legacy&&ready&&visible",1)
controller=controller.replace("function stop(){","function stop(){\n  if(legacy)return;",1)
controller=controller.replace("function sync(){if(!allowed())","function sync(){if(legacy)return;if(!allowed())",1)
old="timer=setTimeout(()=>{if(id===token){stage.dataset.motionState='settled';button.classList.remove('running');button.setAttribute('aria-label','Повторить анимацию');button.title='Повторить анимацию'}},2050);"
assert controller.count(old)==1
controller=controller.replace(old,"timer=setTimeout(()=>{if(id===token){stop();stage.dataset.motionState='settled';button.setAttribute('aria-label','Повторить анимацию');button.title='Повторить анимацию'}},2050);")
old="img.addEventListener('error',()=>{if(id===token){failed=true;stop();stage.dataset.motionState='fallback';button.hidden=true}},{once:true});"
assert controller.count(old)==1
controller=controller.replace(old,"""img.addEventListener('error',()=>{if(id===token){
    failed=true;stop();stage.dataset.motionState='fallback';
    // Restore legacy Canvas only after failure of the native motion, not at initial load.
    // The native poster stays visible if Canvas itself is unavailable.
    try{startLegacyHero()}catch{}
    if(scene.querySelector('canvas.folio')){legacy=true;stage.hidden=true;stage.dataset.motionState='legacy'}
    else button.hidden=true;
   }},{once:true});""")
# Defer optional heavy motion until the initial poster has decoded and page has painted.
controller=controller.replace(" poster.addEventListener('load',sync);",""" const release=async()=>{try{await poster.decode()}catch{return}requestAnimationFrame(()=>requestAnimationFrame(()=>{ready=true;sync()}))};
 if(document.readyState==='complete')release();else window.addEventListener('load',release,{once:true});
 poster.addEventListener('load',sync);""",1)
controller=controller.replace("img.decoding='async';","img.decoding='async';img.fetchPriority='low';",1)
p.write_text(s+'\n'+controller+'\n')
css=Path('test/optical-v8-motion-controller.css').read_text()
# After one-shot ends, restore its identical last-frame poster and release moving image.
css=css.replace(':is([data-motion-state=playing],[data-motion-state=settled])','[data-motion-state=playing]')
css+='\n.hero-scene .oi-native-hero[hidden]{display:none!important}\n'
p=Path('styles/main.css');p.write_text((p.read_text().rstrip()+'\n\n'+css).rstrip()+'\n')
patch('scripts/refresh-assets.mjs',"  'media/oi3-hero-640.webp',","".join("  'media/"+n+"',\n" for n in names)+"  'media/oi3-hero-640.webp',")
patch('scripts/refresh-assets.mjs','motion384|motion640|motion896','motion384|motion640|motion896|motion1024')
patch('scripts/refresh-assets.mjs','media\\/oi3-finance-[\\w-]+\\.webp','media\\/oi3-(?:finance|hero-v8)-[\\w-]+\\.webp')
patch('server.mjs',"  ['/media/oi3-hero-640.webp', 'image/webp'],","".join("  ['/media/"+n+"', 'image/webp'],\n" for n in names)+"  ['/media/oi3-hero-640.webp', 'image/webp'],")
# Extend existing tests without deleting original fallback/budget assertions.
p=Path('test/site.test.mjs');s=p.read_text()
old='  for (const [, path] of html.matchAll(/(?:href|src|srcset)="\\.\\/([^"]+)"/g)) {\n    assert.ok(existsSync(new URL(path, root)), path);\n  }'
assert s.count(old)==1
s=s.replace(old,'''  for (const [, key, value] of html.matchAll(/(href|src|srcset)="(\\.\\/[^"]+)"/g)) {
    const paths = key === 'srcset' ? value.split(',').map(s=>s.trim().split(/\\s+/)[0]) : [value];
    for (const path of paths) assert.ok(existsSync(new URL(path, root)), path);
  }''')
old='  const hero = html.match(/<figure class="hero-scene"[\\s\\S]*?<\\/figure>/)[0];'
assert s.count(old)==1
s=s.replace(old,'''  const fullHero = html.match(/<figure class="hero-scene(?: [^"]*)?"[\\s\\S]*?<\\/figure>/)[0];
  const hero = fullHero.match(/<template id="oiLegacyHero">([\\s\\S]*?)<\\/template>/)[1];
  assert.match(fullHero, /data-oi-native-hero="true"/);
  assert.match(fullHero, /class="oi-hero-art oi-hero-poster"/);
  assert.equal((fullHero.match(/data-motion(?:640|896|1024)=/g)||[]).length,3);''')
old="  const initial = bytes('media/report.webp') + Buffer.byteLength(hero);"
assert s.count(old)==1
s=s.replace(old,old+'''
  for (const w of [640,896,1024]) {
    const poster=bytes('media/oi3-hero-v8-'+w+'-poster.webp');
    const motion=bytes('media/oi3-hero-v8-'+w+'.webp');
    assert.ok(poster+Buffer.byteLength(fullHero)<85000,'native poster initial budget');
    assert.ok(motion+poster+Buffer.byteLength(fullHero)<1500000,'native motion and poster transport');
  }''')
p.write_text(s)
(out/'source-manifest.json').write_text(json.dumps({'status':'canonical staging only; not accepted, native vault persistence and final performance pending','archive_sha256':sha(archive.read_bytes()),'assets':assets},indent=2))
