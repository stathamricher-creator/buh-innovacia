"""E03: native optical lens, accessible analytical disclosure, exact source lineage."""
import hashlib,io,json,zipfile
from pathlib import Path
from PIL import Image
def sha(b):return hashlib.sha256(b).hexdigest()
vault=Path('docs/optical-native/archives')
a=next(a for a in json.loads((vault/'manifest.json').read_text())['archives'] if a['key']=='optical-financial-v4-lens')
raw=(vault/a['file']).read_bytes()
assert sha(raw)==a['digest']=='d8ec8bc8d7ae3fd9874ab73d4620039c582ff709c79dcd143ee23021dd9cd952' and len(raw)==a['bytes']
digest='aca84e4d3d758934704b7ccb60639f51e3edb4fa3e98102409c824676629ffe4'
with zipfile.ZipFile(io.BytesIO(raw)) as z:
    assert z.testzip() is None
    settings=json.loads(z.read('settings.json'));v=json.loads(z.read('validation.json'))
    png=z.read('scene.png');webp=z.read('candidate-q94.webp')
    assert settings['engine']=='CYCLES' and settings['target']=='lens' and settings['native_dimensions']==[480,480]
    assert sha(png)==v['native_sha256'] and sha(webp)==digest and len(webp)==20632
    im=Image.open(io.BytesIO(png));im.load();assert im.mode=='RGBA' and im.size==(480,480)
    alpha=im.getchannel('A');assert alpha.getextrema()==(0,255) and alpha.getpixel((240,240))==0
    out=io.BytesIO();im.save(out,format='WEBP',quality=94,method=6,alpha_quality=100)
    assert out.getvalue()==webp and Image.open(io.BytesIO(webp)).getchannel('A').tobytes()==alpha.tobytes()
name='oi3-finance-lens.webp';p=Path('media')/name;assert not p.exists();p.write_bytes(webp)
p=Path('docs/optical-lab/release-candidate-assets.json');m=json.loads(p.read_text())
assert not any(a['file']==name for a in m['assets'])
m['assets'].append({'file':name,'bytes':len(webp),'dimensions':[480,480],'sha256':digest,'source':'financial-v4-lens'})
p.write_text(json.dumps(m,indent=2)+'\n')
def edit(path,old,new):
    p=Path(path);s=p.read_text();assert s.count(old)==1,(path,old[:100],s.count(old));p.write_text(s.replace(old,new))
for path,anchor,line in [('scripts/refresh-assets.mjs',"  'media/oi3-finance-documents.webp',","  'media/"+name+"',"),('server.mjs',"  ['/media/oi3-finance-documents.webp', 'image/webp'],","  ['/media/"+name+"', 'image/webp'],")]:
    edit(path,anchor,line+'\n'+anchor)
# Native disclosure works with no scripting. The center is live DOM text,
# not a baked number or fake refracted duplicate of the accounting source.
anchor='      <noscript><p>В выписке одно поступление.'
markup=f'''      <details class="oi-analysis-lens" id="analysisLens">
        <summary><span>Почему поступление учитывается один раз?</span><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path d="M5 12h14M12 5v14" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg></summary>
        <div class="oi-analysis-layer">
          <div class="oi-analysis-optic" aria-hidden="true"><img src="./media/{name}" width="480" height="480" alt="" loading="lazy" decoding="async"><span>1×</span></div>
          <div><h4>Одна операция, два источника</h4><p>Акт подтверждает выполненную работу, а банковская выписка — движение денег. Это не два отдельных поступления. Чек подтверждает отдельный расход.</p><p>В учебном примере результат рассчитан по фактическому поступлению и расходу, а не по сумме документов.</p></div>
        </div>
      </details>
'''
edit('index.html',anchor,markup+anchor)
p=Path('styles/main.css');s=p.read_text();s+='''
/* A real optical aperture over live analytical text; native details owns state. */
.home-page .report .oi-analysis-lens{
 margin-top:14px;border:1px solid #7694be;border-radius:14px;
 background:#102745;color:#edf5ff;overflow:hidden
}
.home-page .report .oi-analysis-lens summary{
 display:flex;align-items:center;justify-content:space-between;gap:12px;
 min-height:48px;padding:12px 14px;cursor:pointer;list-style:none;color:#edf5ff;font-weight:600
}
.home-page .report .oi-analysis-lens summary::-webkit-details-marker{display:none}
.home-page .report .oi-analysis-lens summary::after{content:none;display:none}
.home-page .report .oi-analysis-lens summary svg{flex:none}
.home-page .report .oi-analysis-lens summary:focus-visible{outline:3px solid #baff52;outline-offset:-4px}
.home-page .report .oi-analysis-lens[open] summary svg{rotate:45deg}
.home-page .report .oi-analysis-layer{
 display:grid;grid-template-columns:minmax(0,112px) minmax(0,1fr);
 gap:14px;align-items:center;padding:4px 14px 16px
}
.home-page .report .oi-analysis-optic{
 display:grid;place-items:center;isolation:isolate;aspect-ratio:1;min-width:0;
 background:radial-gradient(circle,#244a7a,#102745 66%)
}
.home-page .report .oi-analysis-optic img,.home-page .report .oi-analysis-optic span{grid-area:1/1}
.home-page .report .oi-analysis-optic img{width:100%;height:auto;display:block;position:relative;z-index:1;pointer-events:none}
.home-page .report .oi-analysis-optic span{font-size:clamp(1.25rem,3vw,2rem);font-weight:650;color:#fff}
.home-page .report .oi-analysis-layer h4{margin:0 0 6px;font-size:1rem;color:#f1f7ff}
.home-page .report .oi-analysis-layer p{margin:8px 0 0;color:#dceaff;font-size:.95rem;line-height:1.55}
@media(max-width:480px){
 .home-page .report .oi-analysis-layer{grid-template-columns:minmax(0,1fr)}
 .home-page .report .oi-analysis-optic{width:112px;justify-self:center}
}
@media(forced-colors:active){
 .home-page .report .oi-analysis-lens{background:Canvas;color:CanvasText;border-color:CanvasText}
 .home-page .report .oi-analysis-optic{display:none}
 .home-page .report .oi-analysis-lens summary,.home-page .report .oi-analysis-layer h4,.home-page .report .oi-analysis-layer p{color:CanvasText}
}
'''
p.write_text(s)
p=Path('test/optical-native-lineage.py');s=p.read_text()
anchor="pages=[p for p in ROOT.glob('*.html')]"
assert s.count(anchor)==1;s=s.replace(anchor,"prefix['financial-v4-lens']='optical-financial-v4-lens'\n"+anchor)
p.write_text(s)
