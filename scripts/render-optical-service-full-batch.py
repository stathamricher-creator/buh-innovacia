"""Render authenticated, previously reviewed native service motion geometry.
Run only after the visual keyframe review; retain full motion for inspection.
Physical crystal and aluminium replace only corresponding named material slots.
"""
import bpy,sys,os,json,hashlib,importlib.util,math
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
args=sys.argv[sys.argv.index('--')+1:]
target=args[0];assert target in ('accounting','management','restore','registration')
start,end=map(int,args[1:]);assert 1<=start<=end<=36
out=Path(os.environ['RENDER_DIR']);out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
assert s.render.engine=='CYCLES' and s.frame_start==1 and s.frame_end==36 and s.render.fps==24
assert s.render.resolution_x==s.render.resolution_y==896 and s.render.film_transparent
source=Path(bpy.data.filepath);source_digest=hashlib.sha256(source.read_bytes()).hexdigest()
libpath=Path(__file__).with_name('optical-physical-materials.py')
spec=importlib.util.spec_from_file_location('physical',libpath);lib=importlib.util.module_from_spec(spec);spec.loader.exec_module(lib)
changes={}
for oldname,role in [('OI3 crystal','crystal'),('OI3 metal','aluminium')]:
    old=bpy.data.materials.get(oldname);assert old is not None,oldname
    material=lib.improve(old,role);count=0
    for o in s.objects:
        for slot in o.material_slots:
            if slot.material==old:slot.material=material;count+=1
    assert count>0,(oldname,count);changes[oldname]={'replacement':material.name,'slots':count}
root=bpy.data.objects.get('OI3 service '+target);assert root
bounds=[]
for f in range(1,37):
    s.frame_set(f);bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();pts=[]
    for o in root.children_recursive:
        if o.type not in {'MESH','CURVE'}:continue
        ev=o.evaluated_get(deps);mesh=ev.to_mesh();pts.extend(world_to_camera_view(s,s.camera,ev.matrix_world@v.co) for v in mesh.vertices);ev.to_mesh_clear()
    assert pts
    b=[min(p.x for p in pts),min(p.y for p in pts),max(p.x for p in pts),max(p.y for p in pts)]
    m=min(b[0],b[1],1-b[2],1-b[3]);assert m>=.075,(f,b)
    bounds.append({'frame':f,'bounds':b,'margin':m})
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='8'
s.cycles.samples=96;s.render.use_persistent_data=True
s.frame_set(36)
if start==1:bpy.ops.wm.save_as_mainfile(filepath=str(out/(target+'-physical-motion.blend')))
for f in range(start,end+1):
    s.frame_set(f);s.render.filepath=str(out/f'frame-{f:03}.png');bpy.ops.render.render(write_still=True)
(out/f'chunk-{start:03}.json').write_text(json.dumps({'source_sha256':source_digest,'material_script_sha256':hashlib.sha256(libpath.read_bytes()).hexdigest(),'changes':changes,'target':target,'frame_range':[start,end],'bounds':bounds,'fps':24,'resolution':[896,896],'samples':96},indent=2))
