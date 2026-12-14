"""Optical Intelligence v3 hero motion experiment.
Uses a verified native .blend from the approved exploratory renderer.
Render independent ranges with the same deterministic timeline.
Not the final website animation. Transparent source frames retained.
"""
import bpy, os, math, json
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene
root=bpy.data.objects.get("OI3 assembly")
assert root is not None, "Unexpected assembly scene"
out=Path(os.environ["MOTION_OUT"])
out.mkdir(parents=True,exist_ok=True)
first=int(os.environ["FIRST_FRAME"]);last=int(os.environ["LAST_FRAME"])
assert 1<=first<=last<=32
ledger=bpy.data.objects.get('Ledger stack')
document=bpy.data.objects.get('Document')
report=bpy.data.objects.get('Report spine')
seal=bpy.data.objects.get('Verification seal')
assert all(o is not None and o.parent==root for o in (ledger,document,report,seal))
# Lift the seal away from the tallest graph column, then animate the groups
# independently rather than moving the whole object as a single slab.
seal.location.x+=.34
seal.location.y-=.40
seal.location.z+=.38
def motion(objects,offset,start,end,rotation=0):
    for o in objects:
        final=o.location.copy()
        rot=o.rotation_euler.copy()
        for f,t in [(1,0),(start,0),(end,1),(32,1)]:
            o.location=final+Vector(offset)*(1-t)
            o.rotation_euler=rot.copy()
            o.rotation_euler.z+=math.radians(rotation)*(1-t)
            o.keyframe_insert(data_path="location",frame=f)
            if rotation:o.keyframe_insert(data_path="rotation_euler",frame=f)
motion([ledger],(-.54,.18,.20),2,12,-7)
motion([document],(-.75,.48,.35),4,15,12)
motion([report],(.68,-.18,.27),10,23,-8)
motion([seal],(.32,-.28,.45),20,30,18)
final_rot=root.rotation_euler.copy()
for f,delta in [(1,(-4,7,-4)),(17,(1,-2,1)),(29,(0,0,0)),(32,(0,0,0))]:
    root.rotation_euler=tuple(final_rot[i]+math.radians(delta[i]) for i in range(3))
    root.keyframe_insert(data_path="rotation_euler",frame=f)
cam=s.camera; scale=cam.data.ortho_scale
for f,factor in [(1,1.20),(16,1.13),(29,1.0),(32,1.0)]:
    cam.data.ortho_scale=scale*factor*1.08
    cam.data.keyframe_insert(data_path="ortho_scale",frame=f)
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
s.render.fps=16
s.frame_start=1;s.frame_end=32
s.render.use_persistent_data=True
s.frame_set(32)
if first==1:
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"animated-assembly.blend"))
for f in range(first,last+1):
    s.frame_set(f)
    s.render.filepath=str(out/f"frame-{f:03d}.png")
    bpy.ops.render.render(write_still=True)
(out/"motion-settings.json").write_text(json.dumps({"range":[first,last],"timeline":[1,32],"fps":16,"resolution":[768,768],"samples_max":96,"engine":s.render.engine,"groups":[ledger.name,document.name,report.name,seal.name],"seal_clearance_revision":True,"status":"motion experiment only, not production quality acceptance"},indent=2))
