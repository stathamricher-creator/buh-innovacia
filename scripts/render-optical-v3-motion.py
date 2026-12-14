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
docs=sorted([o for o in root.children if o.type=="EMPTY" and o.name.startswith("Document")],key=lambda o:o.location.z)
assert len(docs)==2
direct=[o for o in root.children if o not in docs]
system=[o for o in direct if .20<o.location.z<.40]
report=[o for o in direct if .70<o.location.z<1.40]
seal=[o for o in direct if o.location.z>=1.40 or (o.type=="CURVE" and o.name.startswith("OI3 Ivory"))]
assert len(system)==1 and len(report)>=8 and len(seal)>=3,(len(system),len(report),len(seal))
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
motion([docs[0]],(-.42,.34,.12),2,11,-8)
motion([docs[1]],(-.20,.49,.20),5,14,7)
motion(system,(.04,.38,.35),9,19)
motion(report,(.48,-.30,.38),13,24)
motion(seal,(.18,.18,.60),21,29)
final_rot=root.rotation_euler.copy()
for f,delta in [(1,(-4,7,-4)),(17,(1,-2,1)),(29,(0,0,0)),(32,(0,0,0))]:
    root.rotation_euler=tuple(final_rot[i]+math.radians(delta[i]) for i in range(3))
    root.keyframe_insert(data_path="rotation_euler",frame=f)
cam=s.camera; scale=cam.data.ortho_scale
for f,factor in [(1,1.20),(16,1.13),(29,1.0),(32,1.0)]:
    cam.data.ortho_scale=scale*factor
    cam.data.keyframe_insert(data_path="ortho_scale",frame=f)
s.render.engine="CYCLES"
s.cycles.samples=64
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
(out/"motion-settings.json").write_text(json.dumps({"range":[first,last],"timeline":[1,32],"fps":16,"resolution":[768,768],"samples_max":64,"engine":s.render.engine,"document_groups":len(docs),"system_objects":len(system),"report_objects":len(report),"seal_objects":len(seal),"status":"motion experiment only, not production quality acceptance"},indent=2))
