"""Native financial motion pilot: reuse original authored financial scene source.
Three actual Cycles keyframes for each target; no flat-image fake animation.
"""
from pathlib import Path
import sys,os,math,json
source=Path(__file__).with_name('render-optical-financial-v4-pilots.py')
code=source.read_text()
boundary="s.render.filepath=str(out/'scene.png')"
assert code.count(boundary)==1
# Original static geometry, camera, materials, bounds. The original source
# remains unchanged and is the authoritative reference final pose.
exec(compile(code.split(boundary)[0],str(source),'exec'))
def move(name,delta,angle,begin,finish):
    obj=next(o for o in root.children if o.type=='EMPTY' and o.name==name)
    loc=obj.location.copy(); rot=obj.rotation_euler.copy()
    for frame,t in [(1,0),(begin,0),(finish,1),(24,1)]:
        obj.location=loc+Vector(delta)*(1-t)
        obj.rotation_euler=rot.copy();obj.rotation_euler.z+=math.radians(angle)*(1-t)
        obj.keyframe_insert(data_path='location',frame=frame);obj.keyframe_insert(data_path='rotation_euler',frame=frame)
if target=='documents':
    move('Source act',(-.22,.16,.12),-6,1,11)
    move('Source statement',(-.15,.22,.14),6,3,13)
    move('Source receipt',(-.10,-.18,.16),-5,5,15)
    move('Reconciliation prism',(0,.07,.35),-5,8,18)
    move('Structured report',(.27,-.12,.28),8,10,21)
    move('Verification',(.09,-.09,.45),-10,15,23)
elif target=='cashflow':
    move('Calendar plane',(-.18,.12,.19),-7,1,13)
    move('Flow aperture',(.22,-.13,.28),9,7,20)
    move('Verification',(.08,-.10,.42),-9,15,23)
elif target=='finale':
    move('Supporting register',(-.18,.19,.13),-8,1,13)
    move('Supporting evidence',(-.13,-.14,.20),7,4,16)
    move('Final report',(.14,.08,.28),-6,9,21)
    move('Verification',(.06,-.06,.40),9,15,23)
else:raise ValueError(target)
# Preserve exact final geometry. Adjust the camera only at the beginning
# to keep all separately moving groups safely inside the original frame.
scale=cam.data.ortho_scale
for frame,factor in [(1,1.22),(12,1.12),(24,1.0)]:
    cam.data.ortho_scale=scale*factor;cam.data.keyframe_insert(data_path='ortho_scale',frame=frame)
s.frame_start=1;s.frame_end=24;s.render.fps=12
s.cycles.samples=96;s.cycles.adaptive_threshold=.02;s.render.use_persistent_data=True
# Technical all-frame preflight. Small camera widening is allowed only on
# moving frames; never modify the approved final pose.
bounds=[]
for frame in range(1,25):
    s.frame_set(frame)
    for retry in range(5):
        projected=[world_to_camera_view(s,cam,v) for v in points()]
        b=[min(v.x for v in projected),min(v.y for v in projected),max(v.x for v in projected),max(v.y for v in projected)]
        if min(b[0],b[1],1-b[2],1-b[3])>=.06:break
        assert frame<24,(target,frame,b)
        cam.data.ortho_scale*=1.08;cam.data.keyframe_insert(data_path='ortho_scale',frame=frame)
    assert min(b[0],b[1],1-b[2],1-b[3])>=.06,(target,frame,b)
    bounds.append({'frame':frame,'bounds':b})
s.frame_set(24)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'financial-motion.blend'))
for frame in (1,12,24):
    s.frame_set(frame);s.render.filepath=str(out/f'frame-{frame:03}.png');bpy.ops.render.render(write_still=True)
(out/'motion-settings.json').write_text(json.dumps({'target':target,'native_dimensions':[w,h],'frames':[1,12,24],'timeline':[1,24],'fps':12,'samples':96,'bounds':bounds,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'status':'native motion keyframe pilot; not production integrated'},indent=2))
