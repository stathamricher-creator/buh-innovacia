"""Two real 3D look-development clips. Blender 4.3.2, Cycles CPU.
Artifact-only: does not modify production media or HTML.
blender -b -t 8 -P scripts/render-studio-preview.py -- calendar
"""
import sys, os, math
from pathlib import Path
import bpy
from mathutils import Vector
from math import radians
scene_name=sys.argv[sys.argv.index('--')+1]
if scene_name not in ('calendar','dashboard'):
    raise ValueError(scene_name)
# Load the existing, established studio lighting/material helpers without
# invoking its production render entry point.
original_args=sys.argv[:]
sys.argv=['blender','--']
namespace={'__name__':'studio_helpers'}
source=Path(__file__).with_name('render-optics.py')
exec(compile(source.read_text(),str(source),'exec'),namespace)
sys.argv=original_args
sc=namespace['sc']
camera=namespace['camera']
plate=namespace['plate'];circle=namespace['circle'];stroke=namespace['stroke']
mat=namespace['mat'];shape=namespace['shape']
clear=namespace['clear'];blue=namespace['blue'];chrome=namespace['chrome']
white=namespace['white'];sapphire=namespace['sapphire'];edge=namespace['edge']
lime=mat('Lime enamel',(.49,.94,.06),.19,.12,0,.4)
navy=mat('Deep ink',(.012,.036,.10),.28,.05,0,.18)
opal=mat('Pale ceramic',(.72,.86,1),.2,.10,0,.35)
powder=mat('Blue ceramic',(.16,.42,.85),.19,.20,0,.4)
root=bpy.data.objects.new('Object root',None)
sc.collection.objects.link(root)
def group(name):
    g=bpy.data.objects.new(name,None)
    sc.collection.objects.link(g)
    g.parent=root
    namespace['pivot']=g
    return g
def pose(g,frame,loc,rot=(0,0,0),scale=1):
    g.location=loc
    g.rotation_euler=tuple(radians(v) for v in rot)
    g.scale=(scale,)*3
    for prop in ('location','rotation_euler','scale'):
        g.keyframe_insert(data_path=prop,frame=frame)
def build_calendar():
    body=group('Calendar optical body')
    plate(0,0,-.17,4.4,3.55,.38,.35,blue,.11)
    plate(0,0,.08,4.36,3.51,.21,.33,clear,.08)
    plate(0,-.10,.24,4.08,3.14,.16,.28,white,.06)
    plate(0,1.11,.40,4.08,.75,.22,.21,sapphire,.08)
    for x in (-1.25,1.25):
        plate(x,1.55,.54,.27,.68,.26,.13,chrome,.08)
    days=group('Date markers')
    for j in range(3):
        for i in range(5):
            plate(-1.48+i*.74,.47-j*.73,.43,.58,.51,.10,.10,lime if (i,j)==(3,1) else opal,.035)
    seal=group('Confirmation seal')
    circle(0,0,0,.72,.24,.08,blue)
    circle(0,0,.14,.68,.18,.07,lime)
    stroke([(-.30,0,.27),(-.08,-.21,.27),(.34,.26,.27)],.065,navy)
    pose(body,1,(-.35,.17,-.28),(0,-5,0))
    pose(body,12,(0,0,0))
    pose(days,1,(0,.15,.55),(4,0,0),.95)
    pose(days,12,(0,0,0))
    pose(seal,1,(1.8,-1.2,1.3),(0,22,-12),.86)
    pose(seal,12,(1.64,-1.03,.53),(0,0,0),1)
    pose(root,1,(0,0,0),(24,-28,9))
    pose(root,12,(0,0,0),(19,-21,5))
def build_dashboard():
    shell=group('Dashboard shell')
    plate(0,0,-.18,5.3,3.34,.40,.39,blue,.12)
    plate(0,0,.09,5.26,3.3,.24,.36,clear,.10)
    plate(0,0,.28,4.88,2.95,.16,.27,navy,.06)
    for y in (-.70,-.06,.58):
        stroke([(-2.11,y,.38),(2.11,y,.38)],.012,opal)
    bars=group('Separate extruded bars')
    for i,ht in enumerate((.58,.94,.76,1.38,1.12,1.70)):
        x=-1.87+i*.68
        plate(x,-.97+ht/2,.53,.44,ht,.29,.12,lime if i==5 else powder,.06)
    result=group('Floating outcome module')
    plate(0,0,-.08,2.20,1.50,.24,.24,blue,.09)
    plate(0,0,.12,2.18,1.48,.20,.23,white,.08)
    plate(-.36,.40,.26,.91,.14,.07,.07,navy,.022)
    plate(-.07,.04,.27,1.49,.20,.08,.08,powder,.03)
    plate(0,-.45,.29,1.73,.28,.09,.13,lime,.035)
    stroke([(-.68,-.46,.36),(-.60,-.54,.36),(-.45,-.37,.36)],.035,navy)
    pose(shell,1,(-.30,0,-.25),(0,-7,0))
    pose(shell,12,(0,0,0))
    pose(bars,1,(0,-.13,.50),(6,0,0),.96)
    pose(bars,12,(0,0,0))
    pose(result,1,(2.06,-.88,1.32),(0,15,12),.93)
    pose(result,12,(1.98,-.84,.85),(0,0,5),1)
    pose(root,1,(0,0,0),(20,-24,-8))
    pose(root,12,(0,0,0),(16,-18,-4))
(build_calendar if scene_name=='calendar' else build_dashboard)()
# Preview quality only; use the full production pipeline after visual approval.
camera.data.ortho_scale=7.6 if scene_name=='calendar' else 8.6
sc.render.resolution_x=720
sc.render.resolution_y=540
sc.render.resolution_percentage=100
sc.render.fps=12
sc.frame_start=1;sc.frame_end=12
sc.cycles.samples=24
sc.cycles.use_denoising=True
sc.cycles.adaptive_threshold=.055
sc.render.use_persistent_data=True
out=Path(os.environ['RENDER_DIR']).resolve()
out.mkdir(parents=True,exist_ok=True)
sc.render.filepath=str(out/(scene_name+'-'))
bpy.ops.render.render(animation=True)
