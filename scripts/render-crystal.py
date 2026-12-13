"""Blender 4.3. Run from repo root: blender -b -t 2 -P scripts/render-crystal.py -- crystal orbit badge"""
from pathlib import Path
src = Path(__file__).with_name('render-studio.py')
exec(src.read_text().split('models = {')[0])
out = src.resolve().parents[1] / 'media'
temp = Path('/tmp/buh-crystal')
temp.mkdir(exist_ok=True)
sc.cycles.samples = 12
sc.cycles.max_bounces = 10
sc.cycles.transmission_bounces = 7
sc.render.image_settings.quality=90
# Dark and light bands reflected in the rounded edges.
tree=sc.world.node_tree
nodes=tree.nodes
bg=nodes.get('Background')
tex=nodes.new('ShaderNodeTexCoord')
vec=nodes.new('ShaderNodeVectorMath')
vec.operation='DOT_PRODUCT'
vec.inputs[1].default_value=(.42,.78,.47)
tree.links.new(tex.outputs['Normal'],vec.inputs[0])
ramp=nodes.new('ShaderNodeValToRGB')
tree.links.new(vec.outputs['Value'],ramp.inputs[0])
tree.links.new(ramp.outputs[0],bg.inputs[0])
r=ramp.color_ramp
r.elements[0].color=(.42,.64,1,1)
for p,col in [(.15,(1,1,1)),(.2,(.005,.014,.07)),(.24,(.02,.08,.28)),(.3,(.3,.7,1)),(.5,(.63,.8,1)),(.53,(3,3,3)),(.57,(.02,.06,.22)),(.8,(.52,.86,1))]:
    r.elements.new(p).color=(*col,1)
bg.inputs[1].default_value=1.1
light((-4,1,-2),400,1,6,(.14,.6,1))
light((3,-3,-4),820,6,.45,(.24,.5,1))
sapphire=material('Ocean',(.04,.31,.99),.048,.08,.55,.92)
water=material('Liquid',(.54,.87,1),.065,.085,.42,.965)
polish=material('Porcelain blue',(.001,.043,.68),.16,.35,.85,.23)

def crystal():
    plate(0,0,-.55,4.98,5.97,.45,.48,water,.19)
    plate(0,0,-.33,4.79,5.82,.18,.43,sapphire,.083)
    plate(0,0,-.22,4.57,5.62,.12,.38,polish,.055)
    plate(0,0,-.18,4.76,5.78,.11,.44,water,.05)
    for i,c in enumerate([water,sapphire,polish]):
        plate(2.15,1.35-i*.88,-.04,1.04,.79,.146,.19,c,.068)
    for i in range(4):
        plate(.03,-.03*i,-.102+i*.036,4.24,5.15,.034,.23,edge if i%2 else paper,.011).rotation_euler.z = radians((i-3)*1.32)
    plate(0,-.126,.081,4.15,5.08,.044,.21,paper,.02)
    plate(0,2.52,.07,1.98,.65,.3,.2,chrome,.124)
    plate(0,2.4,.21,2.19,.52,.24,.155,water,.105)
    plate(0,2.43,.263,2.05,.34,.15,.126,chrome,.06)
    plate(0,2.23,.339,2.05,.138,.136,.065,silver,.054)
    for x in [-.79,.79]:
        disc(x,2.46,.34,.082,.035,navy)
        disc(x,2.46,.37,.056,.031,chrome)
    for i in range(-5,6):
        plate(i*.072,2.44,.345,.023,.12,.02,.01,silver,.008)
    for i in range(3):
        plate(-1.59+i*.133,1.71,.122,.083,.16+i*.092,.031,.04,blue,.013)

def orbit():
    # Flattened glass band, half twist around a flowing ellipse.
    verts=[];faces=[]
    n,m=360,48
    for i in range(n):
        t=i*2*pi/n
        center=Vector((4.34*cos(t),1.85*sin(t),1.42*sin(t+.4)))
        side=Vector((cos(t),sin(t),0))
        up=Vector((0,0,1))
        a=t*1.5+.34
        for j in range(m):
            b=j*2*pi/m
            dx=.59*cos(b);dy=.143*sin(b)
            verts.append(center + (dx*cos(a)-dy*sin(a))*side+(dx*sin(a)+dy*cos(a))*up)
            k=i*m+j; l=i*m+(j+1)%m
            faces.append((k,(k+m)%(m*n),(l+m)%(m*n),l))
    mesh=bpy.data.meshes.new('Twisted optical band')
    mesh.from_pydata(verts,[],faces)
    for f in mesh.polygons: f.use_smooth=True
    o=bpy.data.objects.new('Ribbon',mesh)
    sc.collection.objects.link(o)
    finish(o,water)

def badge():
    disc(0,0,-.065,1.12,.34,polish,.163)
    disc(0,0,.048,1.01,.22,sapphire,.1)
    ring(1.077,.15,0,water)
    ring(1.036,.025,.146,chrome)
    ring(.968,.022,.137,water)
    c=bpy.data.curves.new('Check','CURVE')
    c.dimensions='2D'; c.extrude=.084; c.bevel_depth=.068;c.bevel_resolution=6
    spline=c.splines.new('POLY')
    pts=[(-.59,0),(-.49,.104),(-.188,-.196),(.475,.47),(.59,.36),(-.188,-.43)]
    spline.points.add(len(pts)-1)
    for p,(x,y) in zip(spline.points,pts):p.co=x,y,0,1
    spline.use_cyclic_u=True
    o=bpy.data.objects.new('Tick',c);sc.collection.objects.link(o)
    o.location.z=.215
    finish(o,pearl)

for key in sys.argv[sys.argv.index('--')+1:]:
    fn,angles,scale,w,h={
        'crystal':(crystal,(-25,22,-18),7.92,1080,1080),
        'orbit':(orbit,(0,0,21),10.2,1312,886),
        'badge':(badge,(7,-21,10),2.65,416,416)
    }[key]
    pivot=bpy.data.objects.new('Rig',None)
    sc.collection.objects.link(pivot)
    fn()
    pivot.rotation_euler=tuple(map(radians,angles))
    sc.camera.data.ortho_scale=scale
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.filepath=str(out/(key+'.webp'))
    bpy.ops.render.render(write_still=True)
    if key=='badge':
        for frame,angle in [(1,-275),(11,-70),(17,-13),(22,-21)]:
            pivot.rotation_euler.y=radians(angle)
            pivot.keyframe_insert(data_path='rotation_euler',frame=frame)
        sc.render.resolution_x=sc.render.resolution_y=236
        sc.cycles.samples=6
        sc.frame_start=1;sc.frame_end=22
        sc.render.filepath=str(temp/'turn-')
        bpy.ops.render.render(animation=True)
    for obj in [*pivot.children,pivot]:bpy.data.objects.remove(obj,do_unlink=True)
