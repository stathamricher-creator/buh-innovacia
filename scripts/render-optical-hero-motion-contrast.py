"""Optical Intelligence v3 hero motion experiment.
Uses a verified native .blend from the approved exploratory renderer.
Render independent ranges with the same deterministic timeline.
Not the final website animation. Transparent source frames retained.
"""
import bpy, os, math, json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene
root=bpy.data.objects.get("OI3 assembly")
assert root is not None, "Unexpected assembly scene"
out=Path(os.environ["MOTION_OUT"])
out.mkdir(parents=True,exist_ok=True)
first=int(os.environ["FIRST_FRAME"]);last=int(os.environ["LAST_FRAME"])
N=48
assert 1<=first<=last<=N
def frame_at(f):return 1+round((f-1)*(N-1)/31)
ledger=bpy.data.objects.get('Ledger stack')
document=bpy.data.objects.get('Document')
report=bpy.data.objects.get('Report spine')
seal=bpy.data.objects.get('Verification seal')
assert all(o is not None and o.parent==root for o in (ledger,document,report,seal))
# Lift the seal away from the tallest graph column, then animate the groups
# independently rather than moving the whole object as a single slab.
seal.location.x+=.48
seal.location.y-=.64
seal.location.z+=.54
# Local material copies: preserve original scene materials on all graph columns.
def recolor_seal(prefix,name,color,roughness,metallic,coat):
    targets=[o for o in seal.children_recursive if o.type in {'MESH','CURVE'} and o.data.materials and o.data.materials[0].name.startswith(prefix)]
    assert len(targets)==1,(prefix,[o.name for o in targets])
    obj=targets[0]; material=obj.data.materials[0].copy();material.name=name
    obj.data.materials[0]=material
    p=material.node_tree.nodes.get('Principled BSDF');assert p is not None
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=roughness
    p.inputs['Metallic'].default_value=metallic
    p.inputs['Coat Weight'].default_value=coat
    p.inputs['Transmission Weight'].default_value=0
recolor_seal('OI3 Blue enamel','OI3 Seal deep cobalt',(.012,.065,.30),.23,.12,.27)
recolor_seal('OI3 Ivory','OI3 Seal porcelain',(.97,.98,1),.29,0,.12)
def motion(objects,offset,start,end,rotation=0):
    for o in objects:
        final=o.location.copy()
        rot=o.rotation_euler.copy()
        for f,t in [(1,0),(start,0),(end,1),(32,1)]:
            o.location=final+Vector(offset)*(1-t)
            o.rotation_euler=rot.copy()
            o.rotation_euler.z+=math.radians(rotation)*(1-t)
            o.keyframe_insert(data_path="location",frame=frame_at(f))
            if rotation:o.keyframe_insert(data_path="rotation_euler",frame=frame_at(f))
motion([ledger],(-.62,.20,.18),2,11,-7)
motion([document],(-.95,.58,.46),5,16,14)
motion([report],(.88,-.12,.35),12,25,-10)
motion([seal],(.34,-.32,.68),22,30,18)
final_rot=root.rotation_euler.copy()
for f,delta in [(1,(-3,4,-3)),(17,(1,-1,1)),(29,(0,0,0)),(32,(0,0,0))]:
    root.rotation_euler=tuple(final_rot[i]+math.radians(delta[i]) for i in range(3))
    root.keyframe_insert(data_path="rotation_euler",frame=frame_at(f))
# Fit a single stable camera to the complete evaluated moving geometry.
# Never try to repair clipped pixels by resizing already rendered frames.
cam=s.camera
assert cam.data.type=='ORTHO'
s.render.resolution_x=s.render.resolution_y=768
s.render.resolution_percentage=100
s.render.pixel_aspect_x=s.render.pixel_aspect_y=1
s.frame_start=1;s.frame_end=N
def mesh_points():
    dg=bpy.context.evaluated_depsgraph_get()
    for obj in root.children_recursive:
        if obj.type not in {'MESH','CURVE'}:continue
        ev=obj.evaluated_get(dg)
        mesh=ev.to_mesh()
        if mesh is None:continue
        try:
            for v in mesh.vertices:yield ev.matrix_world @ v.co
        finally:ev.to_mesh_clear()
xmin=ymin=float('inf');xmax=ymax=-float('inf')
for f in range(1,N+1):
    s.frame_set(f);bpy.context.view_layer.update()
    inv=cam.matrix_world.inverted()
    for p in mesh_points():
        q=inv@p
        xmin=min(xmin,q.x);xmax=max(xmax,q.x)
        ymin=min(ymin,q.y);ymax=max(ymax,q.y)
assert xmin<xmax and ymin<ymax
center=Vector(((xmin+xmax)/2,(ymin+ymax)/2,0))
cam.location+=cam.matrix_world.to_quaternion()@center
cam.data.ortho_scale=max(xmax-xmin,ymax-ymin)/.84
bpy.context.view_layer.update()
# Verify ALL frames, including intermediate interpolated transforms, before Cycles.
bounds=[]
for f in range(1,N+1):
    s.frame_set(f);bpy.context.view_layer.update()
    pts=[world_to_camera_view(s,cam,p) for p in mesh_points()]
    box=[min(p.x for p in pts),min(p.y for p in pts),max(p.x for p in pts),max(p.y for p in pts)]
    assert box[0]>=.075 and box[1]>=.075 and box[2]<=.925 and box[3]<=.925,(f,box)
    assert min(p.z for p in pts)>cam.data.clip_start,(f,'behind camera')
    bounds.append({'frame':f,'normalized_bounds':box})
(out/'camera-fit.json').write_text(json.dumps({'frame_count':N,'orthographic_scale':cam.data.ortho_scale,'bounds':bounds,'safe_margin':.075},indent=2))
s.render.engine="CYCLES"
s.cycles.samples=96
s.cycles.use_denoising=True
s.cycles.adaptive_threshold=.025
s.cycles.max_bounces=14
s.cycles.transmission_bounces=10
s.render.resolution_x=s.render.resolution_y=768
s.render.resolution_percentage=100
s.render.film_transparent=True
s.render.image_settings.file_format="PNG"
s.render.image_settings.color_mode="RGBA"
s.render.image_settings.color_depth="8"
s.render.fps=24
s.frame_start=1;s.frame_end=N
s.render.use_persistent_data=True
s.frame_set(N)
if first==1:
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"animated-assembly.blend"))
for f in range(first,last+1):
    s.frame_set(f)
    s.render.filepath=str(out/f"frame-{f:03d}.png")
    bpy.ops.render.render(write_still=True)
(out/"motion-settings.json").write_text(json.dumps({"range":[first,last],"timeline":[1,N],"fps":24,"resolution":[768,768],"samples_max":96,"engine":s.render.engine,"groups":[ledger.name,document.name,report.name,seal.name],"seal_clearance_revision":True,"seal_local_contrast_revision":True,"camera_fit_all_frames":True,"status":"sparse keyframe study only, not production quality acceptance"},indent=2))
