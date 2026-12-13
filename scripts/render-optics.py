"""Orthographic product studio. Blender 4.3, Cycles CPU.
From the repository root: blender -b -t 8 -P scripts/render-optics.py -- bars trend ruble check turn emblem loupe folder acc hr management restore reg
Set DRAFT=1 for look development. Output paths are outside the public directory.
"""
import bpy
import sys
import os
from pathlib import Path
from math import sin, cos, pi, radians
from mathutils import Vector, Matrix

out = Path(os.environ.get("RENDER_DIR", "/tmp/buh-optics")).resolve()
out.mkdir(parents=True, exist_ok=True)
draft = bool(os.environ.get('DRAFT'))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.render.film_transparent = True
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
sc.cycles.samples = 8 if draft else 64
sc.cycles.use_denoising = False
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = .065 if draft else .025
sc.cycles.max_bounces = 10
sc.cycles.transmission_bounces = 8
sc.cycles.glossy_bounces = 6
sc.cycles.diffuse_bounces = 2
sc.cycles.sample_clamp_indirect = 8
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Very High Contrast"
sc.view_settings.exposure=-.72
sc.world = bpy.data.worlds.new("Polar studio")
sc.world.use_nodes = True
bpy.ops.object.camera_add(location=(0,0,22))
camera = sc.camera = bpy.context.object
camera.data.type = 'ORTHO'

def ramp(tree, source, stops):
    node = tree.nodes.new("ShaderNodeValToRGB")
    tree.links.new(source, node.inputs[0])
    r = node.color_ramp
    r.elements.remove(r.elements[1])
    for i, (x,c) in enumerate(stops):
        e = r.elements.new(x) if i else r.elements[0]
        e.position = x
        e.color = (*c,1)
    return node.outputs[0]

def axis(tree, vector, direction, offset=.5):
    dot = tree.nodes.new('ShaderNodeVectorMath')
    dot.operation='DOT_PRODUCT'
    tree.links.new(vector, dot.inputs[0])
    dot.inputs[1].default_value = direction
    plus = tree.nodes.new('ShaderNodeMath')
    plus.operation = 'ADD'
    tree.links.new(dot.outputs['Value'], plus.inputs[0])
    plus.inputs[1].default_value = offset
    return plus.outputs[0]

# Seamless, striped cyclorama. Narrow black flags define the edge of clear glass.
t = sc.world.node_tree
normal = t.nodes.new('ShaderNodeTexCoord').outputs['Normal']
sc.cycles.blur_glossy=.22
sky = ramp(t,axis(t,normal,(.212,.412,-.19)),[
    (0,(.014,.021,.12)),(.09,(.04,.15,.61)),(.14,(1.2,1.8,3.8)),
    (.195,(6,6,6)),(.205,(.019,.05,.22)),(.24,(.004,.012,.09)),(.255,(.15,.42,1.2)),
    (.29,(1.2,1.7,2.4)),(.412,(.72,1.22,2.8)),(.454,(3.4,4,5)),
    (.46,(.015,.042,.25)),(.48,(.002,.01,.095)),(.505,(.06,.25,1.05)),
    (.54,(.89,1.25,2.1)),(.675,(2.3,2.6,3.1)),(.692,(.02,.08,.28)),
    (.72,(.021,.11,.44)),(.739,(.13,.53,1.3)),(.764,(4,4,4)),
    (.805,(.9,1.6,2.4)),(.94,(.125,.43,.98)),(1,(.016,.03,.17))])
t.links.new(sky,t.nodes['Background'].inputs[0])
t.nodes['Background'].inputs[1].default_value=.92

def strip(name,pos,w,h,power,color=(1,1,1)):
    bpy.ops.object.light_add(type='AREA',location=pos)
    obj=bpy.context.object
    obj.name = name
    obj.rotation_euler = (-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    obj.data.shape = 'RECTANGLE'
    obj.data.size, obj.data.size_y, obj.data.energy, obj.data.color = w,h,power,color
strip("Main silk",(-5,6,7),6,4,500)
strip("Rake",(6,3,3),.65,7,520,(.65,.85,1))
strip("Edge",(-3,-2,-5),6,.74,320,(.26,.49,1))
strip("Top",(0,5,-4),8,2,670,(.79,.93,1))
strip("Bounce",(-5,-1,2),1,6,190,(.46,.75,1))
strip("Floor",(1,-6,2),6,.42,240,(.82,.95,1))

def mat(name,c,rough=.05,metal=0,trans=.0,coat=.3,ior=1.48):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    t=m.node_tree
    p=t.nodes["Principled BSDF"]
    if isinstance(c,list):
        v=t.nodes.new('ShaderNodeTexCoord').outputs['Generated']
        grad=ramp(t,axis(t,v,(.25,.75,0),0),c)
        t.links.new(grad,p.inputs['Base Color'])
    else: p.inputs['Base Color'].default_value=(*c,1)
    for k,val in [('Roughness',rough),('Metallic',metal),('Transmission Weight',trans),
                  ('Coat Weight',coat),('Coat Roughness',.046),('IOR',ior)]:
        p.inputs[k].default_value=val
    return m

clear=mat("Optical crystal",(.68,.87,1),.026,.028,.992,.26)
edge=mat("Ice",(.205,.63,1),.035,.035,.965,.22)
chrome=mat("Silver",(.81,.89,1),.118,.96,0,.4)
white=mat("Porcelain",(.92,.97,1),.128,.22,0,.64)
blue=mat("Cobalt enamel",(.0004,.022,.49),.088,.28,.1,.33)
marine=mat("Blue glass",(.006,.127,.91),.046,.125,.79,.43)
sapphire=mat("Cerulean",[(0,(.003,.027,.29)),(.3,(.002,.044,.76)),(.65,(.008,.18,1)),(1,(.002,.085,.89))],.043,.33,.32,.43)
bars_mats=[]
for i,(c0,c1,c2) in enumerate([
    ((.035,.29,.94),(.20,.591,.99),(.89,.97,1)),
    ((.009,.12,.87),(.045,.4,1),(.63,.89,1)),
    ((.001,.03,.58),(.003,.101,1),(.068,.5,1)),
    ((.001,.018,.32),(.0005,.045,.69),(.02,.30,1))]):
    bars_mats.append(mat("Gradient "+str(i+1),[(0,c0),(.32,c1),(.93,c2),(1,c2)],.026,.055,.92-i*.185,.19))
def finish(o,m,b=0):
    o.parent = pivot
    o.data.materials.append(m)
    if b:
        bev=o.modifiers.new("Polished bevel","BEVEL")
        bev.width=b
        bev.segments=10
        bev.harden_normals=True
        bev.use_clamp_overlap=False
        bev.limit_method='ANGLE'
        o.modifiers.new('Face normals','WEIGHTED_NORMAL')
    return o

def box(pos,size,b,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=pos)
    o=bpy.context.object
    o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,m,b)

def disc(z,r,d,b,m):
    bpy.ops.mesh.primitive_cylinder_add(vertices=160,radius=r,depth=d,location=(0,0,z))
    return finish(bpy.context.object,m,b)
def ring(z,r,b,m):
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=b,major_segments=160,minor_segments=20,location=(0,0,z))
    bpy.ops.object.shade_smooth()
    return finish(bpy.context.object,m)

def shape(points,z,depth,bevel,m):
    c=bpy.data.curves.new("Outline","CURVE")
    c.dimensions='2D'
    c.fill_mode='BOTH'
    c.extrude=depth/2-bevel
    c.bevel_depth=bevel
    c.bevel_resolution=8
    s=c.splines.new('POLY')
    s.points.add(len(points)-1)
    for p,(x,y) in zip(s.points,points):
        p.co=(x,y,0,1)
    s.use_cyclic_u=True
    o=bpy.data.objects.new(m.name,c)
    sc.collection.objects.link(o)
    o.location.z=z
    return finish(o,m)
def pose(x,y,z):
    pivot.rotation_euler=(Matrix.Rotation(radians(z),3,'Z') @ Matrix.Rotation(radians(x),3,'X') @ Matrix.Rotation(radians(y),3,'Y')).to_euler()

def bars():
    for i,h in enumerate((1.46,2.33,3.44,4.96)):
        x=(i-1.5)*1.47
        box((x,h/2-2.37,0),(1.265,h,1.38),.185,bars_mats[i])
    pose(23,29,1)
def trend():
    # A swept, tapered arrow with a rounded tip, in front of the rising columns.
    def arc(u,side):
        x=-3.48+u*5.98
        y=-1.52+.65*u+1.6*u*u+.94*u**4
        a=.65+3.2*u+3.76*u**3
        n=Vector((-a,5.98)).normalized()
        return Vector((x,y))+n*(.022+.175*u)*side
    pts=[arc(i/72,1) for i in range(73)]
    tip=arc(1,0)
    d=Vector((5.98,7.61)).normalized()
    n=Vector((-d.y,d.x))
    pts.extend([tip+n*.64,tip+d*1.24,tip-n*.64])
    pts.extend(arc(i/72,-1) for i in range(72,-1,-1))
    shape(pts,0,.45,.115,sapphire)
    pose(16,-12,1)
def ruble():
    disc(0,1.02,.36,.078,chrome)
    disc(0,1.024,.194,.024,blue)
    for i in range(100):
        a=2*pi*i/100
        box((1.025*cos(a),1.025*sin(a),0),(.023,.026,.162),.009,chrome).rotation_euler.z=a
    ring(.152,.965,.072,clear)
    ring(.177,.899,.018,chrome)
    disc(.158,.879,.12,.055,blue)
    ring(.212,.812,.009,edge)
    # Construct the ruble as a continuous custom outline and counter.
    pts=[(-.25,-.568),(-.25,-.343),(-.439,-.343),(-.439,-.263),(-.25,-.263),
         (-.25,-.113),(-.439,-.113),(-.439,-.01),(-.25,-.01),(-.25,.573)]
    pts += [(.102+.354*cos(pi/2-i*pi/48),.23+.343*sin(pi/2-i*pi/48)) for i in range(49)]
    pts += [(-.129,-.113),(-.129,-.263),(.23,-.263),(.23,-.343),(-.129,-.343),(-.129,-.568)]
    o=shape(pts,.269,.132,.029,white)
    hole=[(-.129,-.01)]+[(.077+.254*cos(-pi/2+i*pi/48),.23+.24*sin(-pi/2+i*pi/48)) for i in range(49)]+[(-.129,.47)]
    s=o.data.splines.new('POLY')
    s.points.add(len(hole)-1)
    for p,(x,y) in zip(s.points,hole):p.co=(x,y,0,1)
    s.use_cyclic_u=True
    pose(15,-31,-14)
def check():
    disc(-.01,1,.4,.165,clear)
    disc(.022,.856,.31,.136,sapphire)
    ring(.113,.869,.032,chrome)
    ring(.122,.945,.044,clear)
    shape([(-.521,.008),(-.424,.108),(-.155,-.15),(.415,.418),(.521,.313),(-.155,-.371)],.219,.17,.064,white)
    pose(10,26,10)

def plate(x,y,z,w,h,d,r,m,b=.045):
    verts=[]
    for a,cx,cy in [(0,1,1),(90,-1,1),(180,-1,-1),(270,1,-1)]:
        for i in range(13):
            t=radians(a+7.5*i)
            verts.append((cx*(w/2-r)+r*cos(t),cy*(h/2-r)+r*sin(t)))
    n=len(verts)
    mesh=bpy.data.meshes.new(m.name)
    mesh.from_pydata([(u,v,z) for z in [-d/2,d/2] for u,v in verts],[],
        [tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
    o=bpy.data.objects.new(m.name,mesh)
    sc.collection.objects.link(o)
    o.location=x,y,z
    return finish(o,m,b)

def stroke(points,gauge,m):
    path=bpy.data.curves.new("Metalwork","CURVE")
    path.dimensions='3D'
    path.bevel_resolution=6
    path.bevel_depth=gauge
    path.use_fill_caps=True
    line=path.splines.new("POLY")
    line.points.add(len(points)-1)
    for p,v in zip(line.points,points):p.co=(*v,1)
    o=bpy.data.objects.new(m.name,path)
    sc.collection.objects.link(o)
    return finish(o,m)

def circle(x,y,z,r,d,b,m):
    o=disc(z,r,d,b,m)
    o.location.x=x
    o.location.y=y
    return o

frost=mat("Opal",(.54,.75,1),.14,.28,.15,.25)
aqua=mat("Turquoise",(.002,.46,.76),.08,.12,.43,.48)
def emblem():
    for i,m in enumerate([blue,clear,sapphire]):
        z=(i-1)*1.3
        plate(0,0,z,4,4,.72,.56,m,.2)
        plate(0,0,z-.12,4.012,4.012,.059,.56,chrome,.023)
    pivot.rotation_euler=(Matrix.Rotation(radians(-58),3,'X') @ Matrix.Rotation(radians(-42),3,'Z')).to_euler()
def folder():
    plate(.1,-.12,-.86,4.5,2.95,.28,.32,blue,.12)
    plate(-.92,1.27,-.86,2.46,.86,.27,.25,blue,.12)
    for i,m in enumerate([edge,white,frost,white]):
        o=plate(0,.61-i*.19,-.45+i*.27,3.98,2.83,.112,.23,m,.045)
        o.rotation_euler.z=radians(7-i*4)
    for i in range(3):
        plate(-.72,1.12-.25*i,.433,1.65,.113,.07,.05,edge if i else blue,.032).rotation_euler.z=radians(-5)
    plate(0,-.55,.93,4.6,2.22,.31,.32,sapphire,.142).rotation_euler.x=radians(12)
    plate(1.42,.09,1.235,.89,.16,.09,.08,white,.04)
    ring(1.4,.51,.084,chrome).location=(1.34,-.81,1.45)
    circle(1.34,-.81,1.431,.523,.23,.09,white)
    shape([(-.32,0),(-.26,.06),(-.1,-.091),(.25,.25),(.31,.18),(-.09,-.22)],1.586,.097,.032,blue).location=(1.34,-.81,1.586)
    pose(17,-26,-8)

def loupe():
    for r,b,z,m in [(1.26,.168,0,chrome),(1.24,.12,.11,marine),(1.34,.1,.07,clear),(1.13,.027,.169,chrome)]:
        ring(z,r,b,m)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48)
    o=finish(bpy.context.object,clear)
    o.scale=(1.23,1.23,.245)
    bpy.ops.object.shade_smooth()
    for x1,x2,rad,m in [(1.31,1.96,.161,chrome),(1.65,1.81,.218,clear),(1.82,3.38,.29,sapphire),(1.82,1.95,.292,chrome),(3.29,3.45,.29,chrome)]:
        stroke([(0,-x1,0),(0,-x2,0)],rad,m)
    pose(11,28,-42)
    pivot.location=(.68,.7,0)
# Service series. One lens, common lighting and the same apparent scale even
# for a wide ID card and a tall ledger. Transparent rims surround satin inlays.
satin=mat("Etched silica",(.66,.83,1),.31,.04,.48,.21)
ink=mat("Sapphire ink",(.005,.055,.55),.18,.32,.1,.38)
mist=mat("Blue etching",(.093,.335,.78),.22,.19,.15,.25)

def ledger():
    plate(0,0,-.32,3.21,3.85,.29,.35,sapphire,.126)
    for i in range(3):
        plate(.03,0,-.12+i*.106,3.05,3.67,.1,.26,white if i!=1 else frost,.04)
    plate(0,0,.276,3.21,3.85,.247,.35,clear,.104)
    plate(.08,0,.41,2.77,3.43,.123,.23,satin,.057)
    plate(-1.04,0,.477,.18,3.41,.112,.088,marine,.05)
    for y in [-1.22,-.41,.41,1.22]:
        circle(-1.32,y,.43,.145,.105,.04,ink)
        loop=ring(0,.35,.093,chrome)
        loop.rotation_euler.x=pi/2
        loop.location=(-1.59,y,.281)
    plate(-.19,1.07,.545,1.07,.268,.156,.13,sapphire,.069)
    for i in range(3):
        y=.414-i*.51
        plate(-.18,y,.504,1.09,.139,.084,.069,mist,.039)
        plate(.94,y,.523,.485,.148,.115,.073,ink,.05)
    shape([(.53,-1.16),(1.19,-1.16),(1.19,-2.16),(.86,-1.936),(.53,-2.16)],.565,.174,.064,sapphire)
    pose(21,-26,15)

def employee():
    plate(0,-.22,-.188,4.14,2.97,.41,.42,sapphire,.18)
    plate(0,-.22,.064,4.13,2.96,.28,.41,clear,.125)
    plate(0,-.22,.20,3.78,2.59,.138,.26,satin,.063)
    plate(-.92,-.27,.336,1.45,1.8,.181,.27,clear,.081)
    circle(-.92,.025,.541,.366,.284,.133,sapphire)
    plate(-.92,-.71,.533,1.133,.575,.277,.28,ink,.132)
    for i,w in enumerate([1.37,1.37,.91]):
        plate(.112+w/2,-.25-.332*i,.312,w,.128,.086,.063,mist,.04)
    plate(.649,.245,.35,1.074,.243,.162,.116,ink,.078)
    plate(0,1.33,.327,.73,1.13,.263,.165,chrome,.109)
    plate(0,1.618,.476,.515,.788,.193,.112,sapphire,.086)
    circle(0,1.06,.477,.098,.103,.043,ink)
    pose(18,-26,15)

def breakdown():
    # The separated wedge and cut-through centre stay legible at 40 CSS px.
    for a,b,h,offset,m in [(5,88,.78,.42,sapphire),(94,231,.05,.04,satin),(237,359,.05,.04,marine)]:
        def arc(radius,angles):
            return [(radius*cos(radians(t)),radius*sin(radians(t))) for t in angles]
        outline=arc(1.81,range(a,b+1))+arc(.71,range(b,a-1,-1))
        mid=radians((a+b)/2)
        for z,depth,bevel,material in [(h-.41,.252,.051,clear),(h+.083,.718,.068,m)]:
            p=shape(outline,z,depth,bevel,material)
            p.location=(offset*cos(mid),offset*sin(mid),z)
    pose(37,-19,-12)

def restore():
    plate(-.12,.13,-.48,3.28,3.69,.314,.34,sapphire,.135).rotation_euler.z=.125
    plate(-.03,.04,-.165,3.28,3.69,.244,.34,clear,.11).rotation_euler.z=.061
    plate(.09,-.09,.07,3.28,3.69,.206,.32,satin,.091)
    plate(.09,-.09,.187,3.07,3.47,.103,.27,white,.049)
    # Continuous rewind arrow with a short clock hand inside the open loop.
    def arc(r,start,end,step):
        return [(r*cos(radians(t)),r*sin(radians(t))-.12) for t in range(start,end,step)]
    arrow=arc(1.266,-142,171,2)+[(-1.59,.086),(-1.15,-.551),(-.49,.022)]+arc(.894,170,-143,-2)
    shape(arrow,.438,.364,.074,sapphire)
    shape([(-.088,.528),(.08,.528),(.08,-.059),(.475,-.31),(.388,-.451),(-.088,-.166)],.364,.216,.063,ink)
    pose(21,-26,15)

def registration():
    plate(-.32,.08,-.362,2.87,3.61,.326,.36,blue,.138)
    plate(-.16,0,-.048,2.87,3.61,.26,.33,clear,.112)
    plate(-.02,-.1,.2,2.87,3.61,.21,.275,satin,.094)
    for i,w in enumerate([1.21,1.99,1.99,1.62,1.08]):
        plate(-1+w/2,1.064-.46*i,.37,w,.24 if i==0 else .156,.127,.077,mist if i else ink,.056)
    circle(1,-.743,.582,1.09,.456,.192,clear)
    circle(1,-.743,.739,.958,.331,.143,sapphire)
    shape([(-.568,.01),(-.423,.165),(-.16,-.098),(.441,.505),(.59,.352),(-.16,-.404)],.974,.198,.078,white).location=(1,-.743,.974)
    pose(19,-26,15)

services={'acc':ledger,'hr':employee,'management':breakdown,'restore':restore,'reg':registration}

def fit_service():
    # Measure projected, bevelled silhouettes without a preliminary render.
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    points=[]
    for child in pivot.children:
        obj=child.evaluated_get(deps)
        mesh=obj.to_mesh()
        points.extend(obj.matrix_world @ v.co for v in mesh.vertices)
        obj.to_mesh_clear()
    lo,hi=[Vector([op(p[i] for p in points) for i in range(3)]) for op in (min,max)]
    scale=4.5/max(hi.x-lo.x,hi.y-lo.y)
    pivot.scale=(scale,)*3
    pivot.location=-(lo+hi)*(.5*scale)

shots={
       'emblem':(emblem,6.62,1040,940),'folder':(folder,6.45,920,736),
       'loupe':(loupe,5.67,720,670),
       **{key:(fn,5,1024,1024) for key,fn in services.items()},
       'bars':(bars,7.,1456,1360),'trend':(trend,7.5,1600,1344),
       'turn':(ruble,2.24,224,224),'ruble':(ruble,2.24,520,520),'check':(check,2.21,420,420)}
def render(name):
    global pivot
    pivot=bpy.data.objects.new(name, None)
    sc.collection.objects.link(pivot)
    fn,scale,w,h=shots[name]
    if name == 'turn':
        ruble()
        # Axis through the milled rim. The camera, key light and crystal reflections stay fixed.
        origin = pivot.rotation_euler.to_matrix()
        for frame,angle in [(1,-360),(11,-210),(20,-31),(26,4),(30,0)]:
            pivot.rotation_euler = (origin @ Matrix.Rotation(radians(angle),3,'Y')).to_euler('XYZ',pivot.rotation_euler)
            pivot.keyframe_insert(data_path="rotation_euler",frame=frame)
        sc.frame_start=1
        sc.frame_end=30
        sc.cycles.samples=6 if draft else 12
        sc.render.use_persistent_data=True
    else:
        fn()
        if name in services: fit_service()
        sc.cycles.samples=8 if draft else (128 if name in services or name in ['check','ruble'] else 96)
    camera.data.ortho_scale=scale
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.resolution_percentage=25 if draft else 100
    sc.render.filepath=str(out/(name+'.png'))
    if name=='turn':
        sc.render.filepath=str(out/'turn-')
        bpy.ops.render.render(animation=True)
    else:
        bpy.ops.render.render(write_still=True)
    for obj in [*pivot.children,pivot]:bpy.data.objects.remove(obj,do_unlink=True)

for name in sys.argv[sys.argv.index('--')+1:]:
    render(name)
