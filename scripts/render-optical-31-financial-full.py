"""Render full-speed, full-resolution native frames from authenticated pilot .blend.
No image interpolation or modification of the accepted source scene.
"""
import bpy,sys,os,json,math,hashlib
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
args=sys.argv[sys.argv.index('--')+1:]
target,start,end=args[0],int(args[1]),int(args[2])
assert target in ('documents','cashflow','finale') and 1<=start<=end<=48
s=bpy.context.scene
dims={'documents':(1280,640),'cashflow':(840,540),'finale':(880,670)}[target]
assert s.render.engine=='CYCLES' and s.frame_start==1 and s.frame_end==24
assert (s.render.resolution_x,s.render.resolution_y)==dims and s.render.film_transparent
assert s.cycles.samples==96
root=bpy.data.objects.get('OI3 financial '+target);assert root
out=Path(os.environ['RENDER_DIR']);out.mkdir(parents=True,exist_ok=True)
source=Path(bpy.data.filepath);sha=hashlib.sha256(source.read_bytes()).hexdigest()
bounds=[]
s.render.use_persistent_data=True
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='8'
# Freeze the last six frames to allow the final still handoff without a snap.
# Sample the original authored 24-frame animation at 24fps, not pixel interpolation.
for frame in range(start,end+1):
    sample=1+23*min(1,(frame-1)/41)
    whole=math.floor(sample)
    s.frame_set(whole,subframe=sample-whole)
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get();pts=[]
    for o in root.children_recursive:
        if o.type not in {'MESH','CURVE'}:continue
        ev=o.evaluated_get(deps);mesh=ev.to_mesh()
        pts.extend(world_to_camera_view(s,s.camera,ev.matrix_world@v.co) for v in mesh.vertices)
        ev.to_mesh_clear()
    assert pts
    b=[min(v.x for v in pts),min(v.y for v in pts),max(v.x for v in pts),max(v.y for v in pts)]
    assert min(b[0],b[1],1-b[2],1-b[3])>=.05,(target,frame,b)
    bounds.append({'frame':frame,'source_frame':sample,'bounds':b})
    s.render.filepath=str(out/f'frame-{frame:03}.png')
    bpy.ops.render.render(write_still=True)
(out/f'chunk-{start:03}.json').write_text(json.dumps({'target':target,'source_sha256':sha,'dimensions':dims,'range':[start,end],'fps':24,'samples':96,'bounds':bounds},indent=2))
