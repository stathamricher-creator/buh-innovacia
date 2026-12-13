"""Blender 4.3, Cycles CPU. Render four previews with -- draft, then -- final.
RENDER_DIR points to a temporary directory, never the public asset folder.
"""
import bpy
import os
import sys
from pathlib import Path
from math import sin, cos, pi, radians
from mathutils import Vector

mode = sys.argv[sys.argv.index('--')+1]
assert mode in ('draft', 'final')
draft = mode == 'draft'
path = Path(os.environ.get('RENDER_DIR', '/tmp/buh-report')) / mode
path.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.render.resolution_x, sc.render.resolution_y = 1260, 1080
sc.render.resolution_percentage = 25 if draft else 100
sc.render.use_persistent_data = True
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
sc.render.film_transparent = not draft
sc.render.image_settings.compression = 12
sc.render.fps = 24
sc.frame_start, sc.frame_end = 1, 144
sc.cycles.samples = 4 if draft else 48
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = .08 if draft else .025
sc.cycles.use_denoising = False
sc.cycles.max_bounces = sc.cycles.transmission_bounces = 5
sc.cycles.diffuse_bounces = sc.cycles.glossy_bounces = 0
sc.cycles.use_light_tree = False
sc.view_settings.view_transform = 'Standard'
sc.world = bpy.data.worlds.new("Sky")
sc.world.color = (.62,.79,1)
bpy.ops.object.camera_add()
cam = sc.camera = bpy.context.object
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 8.8
aim = Vector((0,0,.49))
eye = Vector((-6,-10,8.55))
cam.location = aim + eye
cam.rotation_euler = (-eye).to_track_quat('-Z','Y').to_euler()
right, up = [cam.rotation_euler.to_matrix() @ axis for axis in (Vector((1,0,0)),Vector((0,1,0)))]

def rgb(hexcode):
    def linear(x):
        return x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4
    return tuple(linear(int(hexcode[i:i+2],16)/255) for i in (0,2,4))+(1,)

def ramp(tree, source, stops):
    node=tree.nodes.new('ShaderNodeValToRGB')
    tree.links.new(source,node.inputs[0])
    band=node.color_ramp
    band.elements.remove(band.elements[1])
    for i,(k,color) in enumerate(stops):
        el=band.elements.new(k) if i else band.elements[0]
        el.position,el.color=k,rgb(color)
    return node.outputs[0]

def axis(tree, source, vec, offset):
    dot=tree.nodes.new('ShaderNodeVectorMath')
    dot.operation='DOT_PRODUCT'
    tree.links.new(source,dot.inputs[0])
    dot.inputs[1].default_value=vec
    return add(tree,dot.outputs['Value'],offset)

def add(tree,a,b):
    node=tree.nodes.new('ShaderNodeMath')
    node.operation='ADD'
    tree.links.new(a,node.inputs[0])
    if isinstance(b,(float,int)): node.inputs[1].default_value=b
    else: tree.links.new(b,node.inputs[1])
    return node.outputs[0]

# Procedural studio. Broad soft boxes and thin strip lights are evaluated in
# reflection space. Refracted rays pass through the actual bevelled geometry.
def surface(name,stops,shine=.65,transmission=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    t=m.node_tree
    t.nodes.clear()
    node=t.nodes.new
    link=t.links.new
    geo=node('ShaderNodeNewGeometry').outputs
    coord=node('ShaderNodeTexCoord').outputs
    normal=axis(t,geo['Normal'],(-.05,.26,.34),.425)
    height=axis(t,coord['Generated'],(.068,.015,.152),-.112)
    body=ramp(t,add(t,normal,height),stops)
    angle=axis(t,coord['Reflection'],(.295,-.19,.25),.5)
    sweep=axis(t,geo['Position'],(.024,.014,.025),-.017)
    reflection=ramp(t,add(t,angle,sweep),[
        (0,'345796'),(.09,'152444'),(.11,'c3ebff'),(.131,'ffffff'),(.15,'00031a'),
        (.201,'00215e'),(.23,'00020e'),(.252,'ffffff'),(.259,'ffffff'),(.273,'001838'),
        (.31,'000622'),(.446,'00020d'),(.454,'72b6ff'),(.46,'f8fcff'),(.474,'00001d'),
        (.50,'051139'),(.518,'b1d5ff'),(.55,'020725'),(.618,'001333'),(.695,'08215a'),
        (.712,'f5ffff'),(.724,'fcffff'),(.74,'000320'),(.768,'000320'),(.78,'b7ddff'),
        (.814,'ffffff'),(.85,'061648'),(.89,'134ca6'),(.94,'ffffff'),(1,'143260')])
    mix=node('ShaderNodeMixRGB')
    mix.blend_type='ADD'
    mix.inputs[0].default_value=shine
    link(body,mix.inputs[1]);link(reflection,mix.inputs[2])
    light=node('ShaderNodeEmission')
    link(mix.outputs[0],light.inputs[0])
    shader=light.outputs[0]
    if transmission:
        refract=node('ShaderNodeBsdfRefraction')
        refract.inputs['Roughness'].default_value=0
        refract.inputs['IOR'].default_value=1.38
        refract.inputs['Color'].default_value=rgb('c3e6ff')
        blend=node('ShaderNodeMixShader')
        blend.inputs[0].default_value=transmission
        link(shader,blend.inputs[1]); link(refract.outputs[0],blend.inputs[2])
        shader=blend.outputs[0]
    link(shader,node('ShaderNodeOutputMaterial').inputs[0])
    return m

clear=surface('Optical glass',[(0,'3971c4'),(.12,'1252b6'),(.25,'a0d4ff'),(.33,'296ccf'),(.44,'5699eb'),(.58,'e1f4ff'),(.65,'6ab4ff'),(.8,'e8f7ff'),(1,'ffffff')],.86,.35)
opal=surface('Frosted glass',[(0,'8ab4f0'),(.26,'b7d9ff'),(.33,'538bdc'),(.58,'c5e0ff'),(.67,'c7e0ff'),(.9,'f7fdff')],.20,.04)
blue=surface('Sapphire',[(0,'022491'),(.17,'093ddb'),(.31,'368dff'),(.35,'001a80'),(.42,'002aa9'),(.56,'156bff'),(.68,'002eca'),(.87,'268aff'),(1,'bcfaff')],.36,.027)
azure=surface('Azure glass',[(0,'135bdf'),(.28,'61bdff'),(.38,'0753d9'),(.58,'55aeff'),(.72,'2f7aff'),(.87,'8cd8ff')],.42,.12)
pale=surface('Glacier',[(0,'3180e6'),(.3,'92dcff'),(.36,'216ad8'),(.61,'a5d9ff'),(.85,'e6f8ff')],.38,.16)
white=surface('Pearl',[(0,'87bcff'),(.35,'b1d5ff'),(.6,'e0f6ff'),(.74,'ffffff')],.38)
line=surface('Engraving',[(0,'355faa'),(.47,'557ed5'),(.83,'96c6fc')],.05)
ink=surface('Cobalt',[(0,'001967'),(.5,'062ea7'),(.82,'1159e5')],.08)

def group(name,parent=None):
    ob=bpy.data.objects.new(name,None)
    sc.collection.objects.link(ob)
    ob.parent=parent
    return ob

def finish(obj,parent,mat,bevel=0):
    obj.parent=parent
    obj.data.materials.append(mat)
    if bevel:
        b=obj.modifiers.new('Polished edge','BEVEL')
        b.width,b.segments,b.harden_normals=bevel,7,True
        b.use_clamp_overlap=False
        obj.modifiers.new('Normals','WEIGHTED_NORMAL')
    return obj

def slab(parent,center,w,h,d,r,mat,bevel):
    pts=[]
    for a,cx,cy in [(0,1,1),(90,-1,1),(180,-1,-1),(270,1,-1)]:
        for i in range(13):
            t=radians(a+7.5*i)
            pts.append((cx*(w/2-r)+r*cos(t),cy*(h/2-r)+r*sin(t)))
    n=len(pts)
    mesh=bpy.data.meshes.new(mat.name)
    mesh.from_pydata([(x,y,z) for z in (-d/2,d/2) for x,y in pts],[],
        [tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
    obj=bpy.data.objects.new(mat.name,mesh)
    sc.collection.objects.link(obj)
    obj.location=center
    return finish(obj,parent,mat,bevel)

def disc(parent,z,r,depth,b,mat):
    bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=r,depth=depth,location=(0,0,z))
    return finish(bpy.context.object,parent,mat,b)

def ring(parent,z,r,b,mat):
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=b,major_segments=96,minor_segments=16,location=(0,0,z))
    bpy.ops.object.shade_smooth()
    return finish(bpy.context.object,parent,mat)

# Elliptical shadow rendered directly into the continuous website background.
bpy.ops.mesh.primitive_plane_add(size=24,location=(0,0,-1.62))
ground=bpy.context.object
# Keep reflected floor light and a separate alpha channel for both website themes.
ground.visible_camera=draft
floor=bpy.data.materials.new('Cool studio floor')
floor.use_nodes=True
t=floor.node_tree
coord=t.nodes.new('ShaderNodeTexCoord').outputs['Object']
scale=t.nodes.new('ShaderNodeVectorMath')
scale.operation='MULTIPLY'
scale.inputs[1].default_value=(.235,.32,0)
t.links.new(coord,scale.inputs[0])
dist=t.nodes.new('ShaderNodeVectorMath')
dist.operation='LENGTH'
t.links.new(scale.outputs[0],dist.inputs[0])
shadow=ramp(t,dist.outputs['Value'],[(0,'6598e8'),(.38,'92b9f4'),(.68,'bddbfc'),(.92,'d4eaff'),(1,'dbedff')])
light=t.nodes.new('ShaderNodeEmission')
t.links.new(shadow,light.inputs[0])
t.links.new(light.outputs[0],t.nodes['Material Output'].inputs[0])
ground.data.materials.append(floor)

book=group('Report')
pages=[]
for i in range(3):
    sheet=group('Document %d'%i,book)
    pages.append(sheet)
    slab(sheet,(0,0,0),4.98,3.54,.261,.345,clear,.101)
    slab(sheet,(0,0,.025),4.76,3.32,.176,.28,[blue,azure,opal][i],.075)
    slab(sheet,(0,0,.136),4.59,3.15,.043,.236,opal,.019)
    slab(sheet,(-1.6,1.128,.189),.92,.211,.075,.103,blue,.032)
    for j,w in enumerate([.85,.56,.8]):
        slab(sheet,(-2.056+w/2,.654-j*.328,.181),w,.101,.05,.05,line,.022)
    for j,(w,c) in enumerate([(2.81,line),(1.85,line)]):
        slab(sheet,(-2.056+w/2,-.718-.365*j,.181),w,.124,.047,.061,c,.022)
    slab(sheet,(-1.27,-1.713,.033),.86,.383,.226,.143,[azure,clear,blue][i],.093)
    if i<2:
        for j in range(3):
            slab(sheet,(.674,.84-j*.46,.183),2.35,.157,.058,.078,azure,.025)

columns=[]
for j,h in enumerate([.63,1.19,1.84,2.52]):
    base=group('Chart column %d'%j,pages[2])
    base.location=(-.745+.784*j,.505,.159)
    columns.append(base)
    slab(base,(0,0,h/2),.679,.894,h,.129,[clear,pale,azure,blue][j],.082)
    # Dark inset and a narrow rim give the columns a contact line on the glass.
    slab(base,(0,0,.012),.754,.962,.024,.153,line,.011)
    slab(base,(0,0,.042),.685,.90,.084,.129,clear,.037)
    slab(base,(0,0,h-.049),.661,.875,.107,.13,clear,.045)

seal=group('Check')
disc(seal,0,.906,.336,.143,clear)
disc(seal,.116,.793,.239,.105,blue)
ring(seal,.192,.772,.028,white)
ring(seal,.181,.856,.024,clear)
check=group('Tick',seal)
for x,y,w,angle in [(-.274,-.091,.52,-45),(.141,.029,.87,45)]:
    mark=slab(check,(x,y,.311),w,.206,.151,.101,white,.061)
    mark.rotation_euler.z=radians(angle)

# Use periodic time so frame 145 equals frame 1. Each layer settles separately.
def ease(t,a,b):
    x=max(0,min(1,(t-a)/(b-a)))
    return x*x*(3-2*x)

def interval(t,a,b,c,d):
    return ease(t,a,b)*(1-ease(t,c,d))

def animate(t):
    angle=t*pi/3
    book.rotation_euler.z=radians(-3+4*sin(angle+.5))
    book.location.z=.061*sin(angle-.8)
    for i,p in enumerate(pages):
        loose=1-interval(t,.06+i*.25,1.13+i*.34,4.87-i*.132,5.98-i*.205)
        offset=[(-.727,.41,-.26),(.63,-.26,.46),(-.465,.12,1.33)][i]
        p.location=Vector(offset)*loose+Vector((0,0,-.8+i*.365))
        p.rotation_euler=(radians([2,-2,4][i])*loose,radians([-4,4,-2][i])*loose,
                          radians([16,-18,8][i])*loose)
    for i,b in enumerate(columns):
        f=interval(t,1.5+i*.192,2.49+i*.192,4.317-i*.093,5.033-i*.143)
        b.scale.z=max(.001,f)
        b.hide_render=f<.002
        for child in b.children: child.hide_render=f<.002
    appear=interval(t,2.73,3.378,4.425,4.916)
    pop=.052*interval(t,3.17,3.34,3.35,3.59)
    seal.location=(1.74,-1.974,.52+.133*sin(angle+4)-.48*(1-appear))
    seal.rotation_euler=(radians(59),radians(-17),radians(-11-53*(1-appear)+3*cos(angle)))
    seal.scale=(max(.001,appear+pop),)*3
    for part in seal.children_recursive: part.hide_render=appear<.01
    check.scale=(max(.001,ease(t,2.95,3.365)),)*3

# Inclusive shard boundaries allow independent workers without changing timing.
first = int(os.environ.get('FRAME_FIRST', '1'))
last = int(os.environ.get('FRAME_LAST', '144'))
assert 1 <= first <= last <= 144
frames=(1,44,68,95) if draft else range(first,last+1)
for frame in frames:
    sc.frame_set(frame)
    animate((frame-1)/24)
    sc.render.filepath=str(path/('%03d.png'%frame))
    bpy.ops.render.render(write_still=True)
