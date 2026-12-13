"""Render transparent Cycles plates for the inline SVG compositions.
RENDER_DIR=/tmp/art blender -b -t 9 --python-exit-code 1 -P scripts/render-studio-layers.py
"""
from pathlib import Path
import os, sys
import bpy
from math import radians
out=Path(os.environ['RENDER_DIR']).resolve()
out.mkdir(parents=True,exist_ok=True)
sys.argv=['blender','--']
source=Path(__file__).with_name('render-optics.py')
studio={'__name__':'studio_helpers'}
exec(compile(source.read_text(),str(source),'exec'),studio)
sc=studio['sc']
plate,circle,stroke,mat=[studio[n] for n in ('plate','circle','stroke','mat')]
blue,clear,chrome,white,sapphire=[studio[n] for n in ('blue','clear','chrome','white','sapphire')]
ink=mat('Ink',(.006,.026,.084),.29,.08,0,.16)
lime=mat('Citron',[(0,(.22,.58,.012)),(.58,(.50,.97,.052)),(1,(.78,1,.28))],.23,.09,0,.32)
ice=mat('Ice blue',[(0,(.027,.20,.63)),(.75,(.22,.54,1)),(1,(.52,.83,1))],.21,.20,0,.3)
cloud=mat('Mist',(.38,.60,.84),.28,.13,0,.24)
sc.cycles.samples=112
sc.cycles.adaptive_threshold=.03
sc.render.resolution_percentage=100
def start(name):
    global root
    root=bpy.data.objects.new(name,None)
    sc.collection.objects.link(root)
    studio['pivot']=root
def save(size,scale,rotation):
    root.rotation_euler=tuple(map(radians,rotation))
    sc.camera.data.ortho_scale=scale
    sc.render.resolution_x,sc.render.resolution_y=size
    sc.render.filepath=str(out/(root.name+'.png'))
    bpy.ops.render.render(write_still=True)
    for obj in [*root.children,root]:
        bpy.data.objects.remove(obj,do_unlink=True)
start('studio-seal')
circle(0,0,0,1,.36,.10,blue)
circle(0,0,.15,.985,.18,.065,chrome)
circle(0,0,.235,.915,.15,.06,lime)
studio['ring'](.31,.79,.016,white)
stroke([(-.46,0,.34),(-.13,-.30,.34),(.45,.32,.34)],.088,ink)
for x,y in [(-.46,0),(.45,.32),(-.13,-.30)]:
    circle(x,y,.34,.088,.175,.08,ink)
if os.environ.get('TURN'):
    sc.cycles.samples=36
    sc.render.use_persistent_data=True
    sc.camera.data.ortho_scale=2.42
    sc.render.resolution_x=sc.render.resolution_y=256
    for frame in range(24):
        t=(1-frame/23)**3
        root.rotation_euler=tuple(map(radians,(11+14*t,18-92*t,-8+30*t)))
        sc.render.filepath=str(out/f'turn-{frame:02}.png')
        bpy.ops.render.render(write_still=True)
    sys.exit(0)
save((420,420),2.42,(11,18,-8))
start('studio-board')
plate(0,0,-.18,5.3,3.34,.40,.39,blue,.12)
plate(0,0,.09,5.26,3.3,.24,.36,clear,.10)
plate(0,0,.28,4.88,2.95,.16,.27,ink,.06)
for y in (-.96,-.43,.10,.63):
    stroke([(-2.11,y,.38),(2.11,y,.38)],.009,cloud)
for i,ht in enumerate((.58,.94,.76,1.38,1.12,1.75)):
    x=-1.85+i*.55
    plate(x,-.97+ht/2,.53,.36,ht,.29,.105,lime if i==5 else ice,.055)
for i,m in enumerate((cloud,ice,lime)):
    circle(1.48+i*.22,1.11,.40,.056,.055,.018,m)
save((1200,840),5.85,(13,-18,6))
start('studio-dates')
plate(0,0,-.17,4.4,3.55,.38,.35,blue,.11)
plate(0,0,.08,4.36,3.51,.21,.33,clear,.08)
plate(0,-.10,.24,4.08,3.14,.16,.28,white,.06)
plate(0,1.11,.40,4.08,.75,.22,.21,sapphire,.08)
for x in (-1.25,1.25):
    circle(x,1.25,.515,.20,.035,.015,ink)
    plate(x,1.51,.58,.24,.68,.26,.116,chrome,.08)
for j in range(3):
    for i in range(5):
        x,y=-1.48+i*.74,.15-j*.61
        chosen=(i,j)==(3,1)
        plate(x,y,.392,.57,.45,.115,.10,lime if chosen else cloud,.042)
        if chosen: stroke([(x-.14,y,.46),(x-.04,y-.095,.46),(x+.14,y+.11,.46)],.032,ink)
save((920,800),5.1,(16,-17,6))
