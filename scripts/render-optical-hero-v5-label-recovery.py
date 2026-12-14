"""Move the partially obscured report title onto the front reading plane.
Use authenticated v5 Blender sources; no geometry/material or camera substitution.
"""
import bpy,json,os,hashlib
from pathlib import Path
src=Path(bpy.data.filepath);out=Path(os.environ['RENDER_DIR']);out.mkdir(parents=True,exist_ok=True)
original=hashlib.sha256(src.read_bytes()).hexdigest()
settings=json.loads(Path(os.environ['SOURCE_SETTINGS']).read_text())
s=bpy.context.scene
assert s.render.engine=='CYCLES' and s.cycles.samples==192 and s.render.resolution_x==s.render.resolution_y==1600 and s.render.film_transparent
obj=bpy.data.objects.get('Raised report title')
assert obj and obj.type=='FONT' and obj.parent.name=='Report spine' and obj.data.body=='ОТЧЁТ',obj
old={'position':list(obj.location),'size':obj.data.size}
assert abs(obj.location.y-.80)<.001
obj.location.x=-.30;obj.location.y=-1.045;obj.location.z=.270;obj.data.size=.22
# On the near edge of the opaque report: chart bars start at y=-.48;
# the lowest rule is y=-.72. The title now has its own reading row.
bpy.context.view_layer.update()
assert obj.data.font and obj.data.font.packed_file
from bpy_extras.object_utils import world_to_camera_view
deps=bpy.context.evaluated_depsgraph_get();ev=obj.evaluated_get(deps);mesh=ev.to_mesh()
pts=[world_to_camera_view(s,s.camera,ev.matrix_world@v.co) for v in mesh.vertices];ev.to_mesh_clear()
assert pts and min(v.x for v in pts)>.08 and max(v.x for v in pts)<.92 and min(v.y for v in pts)>.08 and max(v.y for v in pts)<.92
settings['correction']={'source_blend_sha256':original,'old':old,'new':{'position':list(obj.location),'size':obj.data.size},'projected_bounds':[min(v.x for v in pts),min(v.y for v in pts),max(v.x for v in pts),max(v.y for v in pts)],'reason':'move partly occluded title to front opaque reading plane'}
settings['status']='v5.1 physical native still; visual review pending'
s.render.filepath=str(out/'scene.png')
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(out/'scene.blend'))
bpy.ops.render.render(write_still=True)
(out/'settings.json').write_text(json.dumps(settings,indent=2,ensure_ascii=False)+'\n')
