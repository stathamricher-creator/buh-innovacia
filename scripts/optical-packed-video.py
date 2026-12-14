"""Compare exact native packed colour+alpha H264 transport, without rerender.
Native resolution, 36 frames/24fps preserved. Record alpha and composite errors.
No approval solely from size. Actual browser decoder must also pass.
"""
from pathlib import Path
import os,json,hashlib,subprocess,math
from PIL import Image
import numpy as np
from skimage.metrics import structural_similarity as ssim
t=os.environ['TARGET'];out=Path('video-candidate');out.mkdir()
review=json.loads(Path('native-review.json').read_text())
assert len(review['frames'])==36
def sha(b):return hashlib.sha256(b).hexdigest()
original=[]
for r in review['frames']:
 p=Path('frames')/f"frame-{r['frame']:03d}.png";assert sha(p.read_bytes())==r['sha256']
 im=Image.open(p);im.load();assert im.mode=='RGBA' and im.size==(896,896);original.append(im)
rows=[]
for w in (384,640,896):
 seq=[np.asarray(im.resize((w,w),Image.Resampling.LANCZOS)).astype(np.float32)/255 for im in original]
 packed=[]
 for a in seq:
  alpha=a[:,:,3:4];color=a[:,:,:3]*alpha
  packed.append(np.rint(np.concatenate([color,np.repeat(alpha,3,axis=2)],axis=1)*255).astype(np.uint8))
 for crf in (14,18):
  n=f'{t}-{w}-alpha-crf{crf}.mp4';p=out/n
  cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{2*w}x{w}','-r','24','-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','slow','-crf',str(crf),'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-g','24','-movflags','+faststart',str(p)]
  proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
  for fr in packed:proc.stdin.write(fr.tobytes())
  proc.stdin.close();assert proc.wait()==0
  ff=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json',str(p)]))['streams'][0]
  assert ff['width']==2*w and ff['height']==w and ff['nb_frames']=='36' and ff['avg_frame_rate']=='24/1'
  proc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-i',str(p),'-f','rawvideo','-pix_fmt','rgb24','pipe:1'],stdout=subprocess.PIPE)
  metrics=[];worst=0
  for i,orig in enumerate(seq):
   b=proc.stdout.read(2*w*w*3);assert len(b)==2*w*w*3
   frame=np.frombuffer(b,dtype=np.uint8).reshape(w,2*w,3).astype(np.float32)/255
   a=frame[:,w:,:].mean(axis=2,keepdims=True);premult=np.minimum(frame[:,:w,:],a)
   alpha=orig[:,:,3:4];color=orig[:,:,:3]*alpha
   box=Image.fromarray(np.rint(alpha[:,:,0]*255).astype(np.uint8)).getbbox();assert box
   x0,y0,x1,y1=box;x0=max(0,x0-4);y0=max(0,y0-4);x1=min(w,x1+4);y1=min(w,y1+4)
   crop=(slice(y0,y1),slice(x0,x1))
   scores=[]
   for theme,bg in [('light',[237/255,243/255,250/255]),('dark',[8/255,18/255,41/255])]:
    native=(color+(1-alpha)*np.array(bg,dtype=np.float32))[crop]
    decoded=(premult+(1-a)*np.array(bg,dtype=np.float32))[crop]
    mse=float(np.mean((native-decoded)**2))
    scores.append({'theme':theme,'ssim':float(ssim(native,decoded,data_range=1.,channel_axis=2)),'psnr':float(-10*math.log10(max(mse,1e-12)))})
    if i in (0,17,35) and w==896:
     Image.fromarray(np.rint(np.clip(decoded,0,1)*255).astype(np.uint8)).save(out/f'{t}-crf{crf}-{theme}-{i+1:02}.png')
   ae=float(np.mean(np.abs(a-alpha)[crop])*255)
   metrics.append({'frame':i+1,'alpha_mae_255':ae,'composite':scores})
  assert proc.stdout.read(1)==b'' and proc.wait()==0
  row={'file':n,'width':w,'crf':crf,'bytes':p.stat().st_size,'sha256':sha(p.read_bytes()),'frames':36,'fps':24,'min_ssim':min(s['ssim'] for m in metrics for s in m['composite']),'min_psnr':min(s['psnr'] for m in metrics for s in m['composite']),'max_alpha_mae_255':max(m['alpha_mae_255'] for m in metrics),'metrics':metrics}
  # Conservative independent visual quality floor; failing versions remain diagnostic.
  row['quality_gate']=row['min_ssim']>=.975 and row['min_psnr']>=34 and row['max_alpha_mae_255']<=1.5
  rows.append(row)
 original[-1].resize((w,w),Image.Resampling.LANCZOS).save(out/f'{t}-{w}-poster.webp',quality=92,method=6,alpha_quality=100)
(out/'report.json').write_text(json.dumps({'target':t,'source':review['frames'],'transport':rows,'status':'candidate only, not a byte-identical alpha format; browser visual and performance gate required'},indent=2))
assert len(rows)==6
