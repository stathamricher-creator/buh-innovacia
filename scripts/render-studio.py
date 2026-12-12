"""Rebuild local artwork with Blender 4.3: blender -b -t 2 -P scripts/render-studio.py -- ledger pen seal folder reg acc hr management restore"""
import sys
import math
from math import sin, cos, pi, radians
from pathlib import Path
import bpy
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 28
sc.cycles.use_denoising = False
sc.cycles.max_bounces = 6
sc.render.film_transparent = True
sc.render.image_settings.file_format = 'WEBP'
sc.render.image_settings.color_mode = 'RGBA'
sc.render.image_settings.quality = 79
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
sc.world = bpy.data.worlds.new('Studio')
sc.world.use_nodes = True
sc.world.node_tree.nodes.get('Background').inputs[0].default_value = (.58,.7,1,1)
sc.world.node_tree.nodes.get('Background').inputs[1].default_value = .58
bpy.ops.object.camera_add(location=(0,0,15))
sc.camera = bpy.context.object
sc.camera.data.type = 'ORTHO'

def light(pos, power, w, h, color=(1,1,1)):
    bpy.ops.object.light_add(type='AREA',location=pos)
    obj = bpy.context.object
    obj.rotation_euler = (-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    obj.data.shape = 'RECTANGLE'
    obj.data.size, obj.data.size_y = w,h
    obj.data.energy, obj.data.color = power,color

light((-4,5,6),680,4,5)
light((5,1,4),330,1.3,6,(.72,.87,1))
light((0,5,-2),760,6,2,(.65,.83,1))
light((-4,-3,1),220,1,5,(.32,.54,1))
light((1,-6,5),110,5,.65)

def material(name,color,rough=.35,metal=0,coat=0,trans=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    for k,v in [('Base Color',(*color,1)),('Roughness',rough),('Metallic',metal),
                ('Coat Weight',coat),('Coat Roughness',.1),('Transmission Weight',trans)]:
        p.inputs[k].default_value = v
    return m

blue = material('Lapis',(.004,.036,.46),.23,.52,.45)
ice = material('Anodised',(.075,.32,1),.23,.64,.65)
navy = material('Enamel',(.004,.012,.06),.24,.5,.55)
paper = material('Vellum',(1,1,1),.56)
edge = material('Pages',(.45,.56,.77),.44)
pearl = material('Porcelain',(.95,.97,1),.18,.19,.57)
chrome = material('Palladium',(.66,.77,.94),.16,.97,.4)
silver = material('Satin',(.42,.54,.73),.31,.91,.26)
glass = material('Sapphire',(.015,.16,.94),.09,.21,.6,.51)
clear = material('Crystal',(.52,.81,1),.08,.38,.55,.44)
green = material('Jade',(.004,.42,.24),.21,.45,.6)

def finish(obj,mat,bevel=0):
    obj.parent = pivot
    obj.data.materials.append(mat)
    if bevel:
        b = obj.modifiers.new('Fillet','BEVEL')
        b.width, b.segments = bevel,5
        b.harden_normals = True
        b.use_clamp_overlap = False
        obj.modifiers.new('Normals','WEIGHTED_NORMAL')
    return obj

def plate(x,y,z,w,h,d,r,mat,b=.015):
    verts = []
    for dx,dy,angle in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
        for i in range(13):
            a = radians(angle + 90*i/12)
            verts.append((dx*(w/2-r)+r*cos(a),dy*(h/2-r)+r*sin(a)))
    n = len(verts)
    mesh = bpy.data.meshes.new(mat.name)
    mesh.from_pydata([(u,v,t) for t in [-d/2,d/2] for u,v in verts],[],
        [tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
    obj = bpy.data.objects.new(mat.name,mesh)
    sc.collection.objects.link(obj)
    obj.location = x,y,z
    return finish(obj,mat,b)

def disc(x,y,z,r,d,mat,b=.01):
    bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=r,depth=d,location=(x,y,z))
    return finish(bpy.context.object,mat,b)

def ring(r,rim,z,mat):
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=rim,major_segments=160,minor_segments=32,location=(0,0,z))
    bpy.ops.object.shade_smooth()
    return finish(bpy.context.object,mat)

def stroke(points,thickness,mat):
    path = bpy.data.curves.new('Stroke','CURVE')
    path.dimensions = '3D'
    path.bevel_depth, path.bevel_resolution = thickness,6
    spline = path.splines.new('POLY')
    spline.points.add(len(points)-1)
    for p,co in zip(spline.points,points):
        p.co = (*co,1)
    obj = bpy.data.objects.new('Stroke',path)
    sc.collection.objects.link(obj)
    return finish(obj,mat)

def board():
    plate(0,0,-.43,4.52,5.55,.47,.36,blue,.11)
    plate(0,0,-.23,4.51,5.54,.046,.34,ice,.021)
    plate(0,0,-.178,4.52,5.55,.095,.35,blue,.04)
    for i,c in enumerate([ice,blue,navy]):
        plate(2,1.39-i*.88,-.087,.87,.82,.078,.115,c,.032)
    for i in range(5):
        plate(0,-.025*i,-.102+i*.036,4.15,5.08,.034,.18,edge if i%2 else paper,.011).rotation_euler.z = radians((i-4)*.68)
    plate(0,-.126,.081,4.15,5.08,.044,.18,paper,.012)
    # Folded metal spring clip with rolled edge and two countersunk rivets.
    plate(0,2.4,.04,1.88,.59,.22,.17,navy,.065)
    plate(0,2.44,.14,1.83,.56,.18,.16,silver,.06)
    plate(0,2.31,.238,1.99,.53,.17,.13,chrome,.067)
    plate(0,2.18,.308,1.89,.21,.085,.078,silver,.035)
    plate(0,2.11,.345,1.82,.044,.038,.02,chrome,.014)
    for x in [-.71,.71]:
        disc(x,2.44,.33,.079,.023,navy)
        disc(x,2.44,.348,.061,.025,chrome)
    for i in range(-5,6):
        plate(i*.072,2.42,.327,.023,.12,.02,.01,silver,.008)
    for i in range(3):
        plate(-1.59+i*.133,1.71,.122,.083,.16+i*.092,.031,.04,blue,.013)

def pen():
    def section(y1,y2,r1,r2,m,b=.009):
        bpy.ops.mesh.primitive_cone_add(vertices=96,radius1=r1,radius2=r2,depth=y2-y1,location=(0,(y1+y2)/2,0),rotation=(-pi/2,0,0))
        finish(bpy.context.object,m,b)
    section(-2.2,-2.05,.011,.036,navy,.004)
    section(-2.08,-1.62,.038,.158,chrome)
    section(-1.63,-.43,.16,.18,blue)
    for i in range(11):
        y = -1.55+i*.055
        section(y,y+.018,.164+i*.001,.164+i*.001,ice,.006)
    section(-.44,1.96,.182,.194,blue,.033)
    section(-.54,-.38,.184,.185,chrome)
    section(-.51,-.42,.188,.188,silver)
    section(1.86,2.03,.197,.197,chrome,.026)
    section(2.03,2.19,.138,.138,silver,.03)
    plate(.08,1.87,.155,.132,.18,.157,.06,chrome,.05)
    plate(.08,1.21,.224,.117,1.43,.092,.055,chrome,.04)
    plate(.08,.58,.178,.1,.152,.096,.041,silver,.033)

def seal():
    ring(1.06,.124,-.15,glass)
    ring(1.075,.115,.033,blue)
    ring(1.045,.084,.102,glass)
    ring(1.076,.027,.169,clear)
    ring(.974,.024,.10,ice)
    ring(1.174,.015,-.026,chrome)
    check = bpy.data.curves.new('Verified','CURVE')
    check.dimensions = '2D'
    check.extrude, check.bevel_depth, check.bevel_resolution = .092,.054,8
    spline = check.splines.new('POLY')
    pts = [(-.59,0),(-.49,.104),(-.188,-.196),(.475,.47),(.59,.36),(-.188,-.43)]
    spline.points.add(len(pts)-1)
    for p,(x,y) in zip(spline.points,pts):
        p.co = x,y,0,1
    spline.use_cyclic_u = True
    obj = bpy.data.objects.new('Verified',check)
    sc.collection.objects.link(obj)
    obj.location.z = .18
    finish(obj,pearl)

def ruled(x,y,z,w,count):
    for i in range(count):
        length = w * (1 if i%3!=2 else .65)
        plate(x+length/2,y-.29*i,z,length,.092,.044,.045,edge,.021)

def tick(x,y,z,s):
    for px,py,w,angle in [(-.26,-.12,.52,-45),(.185,.067,1.04,45)]:
        plate(x+px*s,y+py*s,z,w*s,.18*s,.08*s,.088*s,pearl,.035*s).rotation_euler.z = radians(angle)

def registration():
    plate(-.36,0,-.17,2.52,3.21,.23,.23,blue,.11)
    plate(-.24,-.05,-.015,2.52,3.21,.16,.23,edge,.065)
    plate(-.11,-.13,.14,2.52,3.21,.19,.23,paper,.08)
    plate(-.51,.94,.29,1.03,.22,.11,.099,blue,.048)
    ruled(-1.04,.47,.25,1.91,5)
    disc(1.03,-.87,.46,.88,.36,green,.134)
    tick(1.02,-.88,.69,1.04)

def accounting():
    plate(-.62,.26,-.25,3.63,2.49,.22,.29,blue,.09)
    plate(-.62,.64,-.121,3.61,.48,.055,.01,navy,.008)
    plate(-1.84,-.43,-.11,.58,.47,.12,.07,chrome,.037)
    plate(.75,-.35,.17,3.43,2.3,.28,.26,paper,.107)
    for i in range(3):
        y = .2-i*.54
        disc(-.4,y,.36,.158,.09,ice if i==1 else blue,.043)
        plate(.45,y,.36,1.03,.126,.069,.061,silver,.033)
        plate(1.7,y,.36,.62,.126,.069,.06,blue,.032)

def employee():
    plate(0,-.31,-.23,4,2.73,.42,.3,blue,.159)
    plate(0,-.31,-.021,3.77,2.47,.16,.22,paper,.074)
    plate(-.932,-.39,.14,1.41,1.72,.2,.19,edge,.09)
    disc(-.93,-.079,.32,.349,.26,blue,.118)
    plate(-.93,-.851,.32,1.07,.58,.28,.28,blue,.138)
    ruled(.049,-.34,.08,1.45,3)
    plate(.58,.14,.1,1.08,.22,.14,.109,blue,.068)
    plate(0,1.11,.201,.69,1.18,.32,.14,chrome,.106)
    plate(0,1.51,.399,.53,.81,.19,.13,blue,.08)
    disc(0,.847,.39,.109,.09,navy,.034)

def management():
    for i,h in enumerate([1.13,1.94,1.42,2.6]):
        plate(-1.39+i*.92,-1.47+h/2,0,.79,h,.78,.145,[silver,ice,blue,glass][i],.109)
    stroke([(-1.68,.37,.53),(-.49,1.2,.53),(.41,.72,.53),(1.6,1.84,.53)],.066,blue)
    for x,y in [(-1.68,.37),(-.49,1.2),(.41,.72),(1.6,1.84)]:
        disc(x,y,.53,.146,.16,chrome,.053)

def calendar():
    plate(0,-.13,-.26,3.81,2.88,.44,.33,blue,.15)
    plate(0,-.13,0,3.59,2.7,.21,.23,paper,.08)
    plate(0,.86,.14,3.59,.78,.24,.21,blue,.105)
    for x in [-1,0,1]:
        plate(x,1.22,.3,.268,.847,.237,.119,chrome,.096)
    for x in range(5):
        for y in range(3):
            c = green if x==3 and y==1 else edge if y==0 else ice
            plate(-1.35+x*.675,.101-y*.552,.185,.516,.391,.15,.076,c,.067)
    tick(.675,-.45,.29,.348)

def organizer():
    plate(0,0,-.55,4.01,2.77,.22,.21,blue,.095)
    plate(-1,1.35,-.55,1.99,.64,.22,.21,blue,.091)
    for i,mat in enumerate([edge,paper,pearl]):
        page = plate(.03,.25-i*.11,-.26+i*.31,3.55,2.64,.12,.17,mat,.058)
        page.rotation_euler.x = radians(6-i*7)
        page.rotation_euler.z = radians(4-i*5)
    plate(0,-.38,.88,4.03,2.15,.22,.21,blue,.096).rotation_euler.x = radians(14)
    plate(-1,.11,1.155,1.21,.199,.09,.095,chrome,.044).rotation_euler.x = radians(14)
    plate(-1,-.29,1.052,1.21,.085,.076,.04,ice,.034).rotation_euler.x = radians(14)
    plate(-1.25,-.51,1.001,.71,.085,.076,.04,ice,.034).rotation_euler.x = radians(14)
    plate(0,-1.43,.04,3.98,.17,1.25,.079,blue,.079)

models = {
    'folder': (organizer,(-21,-26,14),6.4,576,404),
    'reg': (registration,(-22,26,-11),6.3,576,404),
    'acc': (accounting,(-26,22,-9),6.36,576,404),
    'hr': (employee,(-17,-29,11),6.4,576,404),
    'management': (management,(-25,29,-10),6.4,576,404),
    'restore': (calendar,(-19,32,-13),6.4,576,404),
    'ledger': (board,(-25,22,-18),7.4,1080,1080),
    'pen': (pen,(-12,10,0),4.6,124,800),
    'seal': (seal,(12,-26,13),2.65,392,392),
}
out = Path(__file__).resolve().parents[1] / 'media'
for name in sys.argv[sys.argv.index('--')+1:]:
    fn,angles,scale,w,h = models[name]
    pivot = bpy.data.objects.new('Rig',None)
    sc.collection.objects.link(pivot)
    fn()
    pivot.rotation_euler = tuple(map(radians,angles))
    sc.camera.data.ortho_scale = scale
    # Preserve the projection for a lighter version on narrow 1x and 2x screens.
    for factor, suffix in ([(1, ''), (2/3, '-sm')] if name in ('ledger','pen','seal') else [(1, '')]):
        sc.render.resolution_x, sc.render.resolution_y = round(w*factor),round(h*factor)
        sc.render.filepath = str(out / (name+suffix+'.webp'))
        bpy.ops.render.render(write_still=True)
    for obj in [*pivot.children,pivot]:
        bpy.data.objects.remove(obj,do_unlink=True)
