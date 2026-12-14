"""Exact-source service motion transport optimization; no quality/budget waiver."""
import hashlib,json,math,io
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
from skimage.metrics import structural_similarity
p=Path('frames');out=Path('review');out.mkdir(exist_ok=True)
chunks=[json.loads(n.read_text()) for n in sorted(p.glob('chunk-*.json'))]
assert len(chunks)==6 and [x['frame_range'] for x in chunks]==[[1,6],[7,12],[13,18],[19,24],[25,30],[31,36]]
for key in ('source_sha256','material_script_sha256','changes','bounds'):
 assert all(x[key]==chunks[0][key] for x in chunks),key
ims=[];source=[]
for f in range(1,37):
 n=p/f'frame-{f:03}.png';im=Image.open(n);im.load();assert im.mode=='RGBA' and im.size==(896,896)
 assert im.getchannel('A').getextrema()==(0,255)
 ims.append(im);source.append({'frame':f,'sha256':hashlib.sha256(n.read_bytes()).hexdigest()})
assert len({r['sha256'] for r in source})==36
dur=[round((f+1)*1000/24)-round(f*1000/24) for f in range(36)]
mid=[sum(dur[:i])+dur[i]/2 for i in range(36)]
def decode_at_times(path,times):
 result=[];elapsed=0;j=0
 with Image.open(path) as dec:
  count=dec.n_frames
  for i in range(count):
   dec.seek(i);dec.load();d=dec.info.get('duration',0)
   while j<len(times) and times[j]<elapsed+d:
    result.append(dec.convert('RGBA'));j+=1
   elapsed+=d
 assert elapsed==1500 and len(result)==36 and count>=18,(path,elapsed,len(result),count)
 return result,count
def composed(im,bg):
 c=Image.new('RGBA',im.size,bg);c.alpha_composite(im);return np.asarray(c.convert('RGB'))
records=[]
for width in (384,640,896):
 seq=[im.resize((width,width),Image.Resampling.LANCZOS) for im in ims]
 # q92 baseline and same quality with optimized keyframe placement.
 # Lower q variants are only measured; not accepted or substituted automatically.
 for quality,minimize in ((92,False),(92,True),(88,True),(84,True)):
  tag=f'{width}-q{quality}-'+('min' if minimize else 'ref')
  dest=out/f'hr-{tag}.webp'
  seq[0].save(dest,save_all=True,append_images=seq[1:],duration=dur,loop=1,quality=quality,method=6,alpha_quality=100,minimize_size=minimize)
  decoded,count=decode_at_times(dest,mid)
  values=[]
  for i,(ref,got) in enumerate(zip(seq,decoded)):
   alpha=np.array_equal(np.asarray(ref.getchannel('A')),np.asarray(got.getchannel('A')))
   # Compare visible pixels only, in both authored themes; retain per-frame alpha evidence.
   box=ref.getchannel('A').getbbox()
   for theme,bg in (('light','#edf3fa'),('dark','#081229')):
    r=composed(ref.crop(box),bg);g=composed(got.crop(box),bg)
    s=float(structural_similarity(r,g,channel_axis=2,data_range=255))
    mse=float(np.mean((r.astype(np.float32)-g.astype(np.float32))**2))
    values.append({'frame':i+1,'theme':theme,'ssim':s,'psnr_db':None if mse==0 else 10*math.log10(255**2/mse),'alpha_exact':bool(alpha)})
  records.append({'file':dest.name,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'width':width,'quality':quality,'minimize_size':minimize,'bytes':dest.stat().st_size,'frames_encoded':count,'duration_ms':1500,'decoded_rgba_per_frame':width*width*4,'budget_met':dest.stat().st_size<=240000,'min_ssim':min(r['ssim'] for r in values),'mean_ssim':sum(r['ssim'] for r in values)/len(values),'alpha_exact_all':all(r['alpha_exact'] for r in values),'metrics':values})
  # Native comparison sheet for final visual inspection (not a metric-only pass).
  for theme,bg in (('light','#edf3fa'),('dark','#081229')):
   sheet=Image.new('RGB',(3*256,2*276),bg);draw=ImageDraw.Draw(sheet)
   for col,i in enumerate((0,17,35)):
    for row,im in enumerate((seq[i],decoded[i])):
     c=Image.new('RGBA',(256,256),bg);c.alpha_composite(im.resize((256,256),Image.Resampling.LANCZOS))
     sheet.paste(c.convert('RGB'),(col*256,row*276));draw.text((col*256+4,row*276+258),f'{i+1} '+('native' if row==0 else tag),fill='#777777')
   sheet.save(out/f'{theme}-{tag}.jpg',quality=95)
(out/'report.json').write_text(json.dumps({'source':source,'transports':records,'status':'candidate only; no approved quality reduction or budget change, real browser motion and visual acceptance required'},indent=2))
assert len(records)==12
