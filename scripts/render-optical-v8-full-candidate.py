"""Render exact V8 native scene, preserving the approved technical pilot and existing keyframes."""
import bpy,sys,os,json,hashlib
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
start,end=map(int,args);assert 1<=start<=end<=48
out=Path(os.environ['RENDER_DIR']);out.mkdir(parents=True,exist_ok=True)
source=Path(bpy.data.filepath);s=bpy.context.scene
assert s.render.engine=='CYCLES' and s.frame_start==1 and s.frame_end==48 and s.render.fps==24
assert s.render.resolution_x==s.render.resolution_y==1024 and s.cycles.samples==128 and s.render.film_transparent
assert s.render.image_settings.color_mode=='RGBA' and s.cycles.use_denoising
pilot=Path(os.environ['PILOT_DIR'])
for f in range(start,end+1):
    dest=out/f'frame-{f:03d}.png'
    if f in (1,24,48):
        original=pilot/dest.name;assert original.is_file()
        dest.write_bytes(original.read_bytes())
    else:
        s.frame_set(f);s.render.filepath=str(dest);bpy.ops.render.render(write_still=True)
(out/f'chunk-{start:03d}.json').write_text(json.dumps({'range':[start,end],'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'fps':24,'resolution':[1024,1024],'samples':128,'frames':[{'frame':f,'sha256':hashlib.sha256((out/f'frame-{f:03d}.png').read_bytes()).hexdigest()} for f in range(start,end+1)]},indent=2))
