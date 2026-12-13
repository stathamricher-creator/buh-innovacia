"""БУХ-ИННОВАЦИЯ • Blender 4.3 / Cycles
blender -b --factory-startup -t 2 --python-exit-code 1 -P blender/promo.py -- stills
Modes: stills (five 25% PNGs), draft (25%), final (1080p H.264), project (packed scene).
All frames use the same timeline; there is no audio track.
"""
import bpy
import sys
import os
from math import cos, sin, pi, radians
from pathlib import Path
from mathutils import Vector

HERE = Path(__file__).resolve().parent
MEDIA = HERE.parent / 'media'
ASSETS = HERE / 'assets'
OUT = Path(os.getenv('PROMO_DIR', HERE / 'output')).resolve()
OUT.mkdir(parents=True, exist_ok=True)
MODE = sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'stills'
assert MODE in ('check','stills','project','draft','final')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.name = 'БУХ-ИННОВАЦИЯ'
sc.render.engine = 'CYCLES'
sc.render.resolution_x, sc.render.resolution_y = 1920,1080
sc.render.resolution_percentage = 100
sc.render.fps = 30
sc.frame_start, sc.frame_end = 1,600
sc.view_settings.view_transform = 'Standard'
sc.cycles.samples = 8
sc.cycles.use_denoising = False
sc.cycles.use_adaptive_sampling = False
sc.cycles.max_bounces = sc.cycles.transmission_bounces = 4
sc.cycles.transparent_max_bounces = 8
sc.cycles.diffuse_bounces = sc.cycles.glossy_bounces = 0
sc.cycles.use_light_tree = False
sc.render.use_persistent_data = True
sc.render.image_settings.file_format = 'FFMPEG'
sc.render.ffmpeg.format = 'MPEG4'
sc.render.ffmpeg.codec = 'H264'
sc.render.ffmpeg.audio_codec = 'NONE'
sc.render.ffmpeg.constant_rate_factor = 'HIGH'
sc.render.filepath = '//promo.mp4'
sc.world = bpy.data.worlds.new('Studio')
sc.world.color = (.66,.81,1)
bpy.context.preferences.filepaths.save_version = 0

def rgb(code):
    def linear(b):
        x = int(b,16)/255
        return x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4
    return tuple(linear(code[i:i+2]) for i in (0,2,4))+(1,)

def key(o,field,at,val):
    setattr(o,field,val)
    o.keyframe_insert(data_path=field,frame=at)

def group(name,parent=None,pos=(0,0,0)):
    obj=bpy.data.objects.new(name,None)
    sc.collection.objects.link(obj)
    obj.parent=parent
    obj.location=pos
    return obj

def rot(obj,x=0,y=0,z=0):
    obj.rotation_euler=tuple(map(radians,(x,y,z)))
    return obj

def lift(o,start,span=19,d=.33,spin=0):
    p=o.location.copy()
    key(o,'location',start,p-Vector((0,d,0)))
    key(o,'location',start+span,p)
    if spin:
        r=o.rotation_euler.copy()
        o.rotation_euler.z+=radians(spin)
        o.keyframe_insert(data_path='rotation_euler',frame=start)
        key(o,'rotation_euler',start+span,r)
    return o

# Deterministic studio gradients, real rounded edges and moving strip-light
# reflections. Only lenses trace through the scene; typography is unlit.
class Shader:
    def __init__(self,name):
        self.m=bpy.data.materials.new(name)
        self.m.use_nodes=True
        tree=self.m.node_tree
        tree.nodes.clear()
        self.node=tree.nodes.new
        self.link=tree.links.new
        self.coord=self.node('ShaderNodeTexCoord').outputs
        self.normal=self.node('ShaderNodeNewGeometry').outputs['Normal']
        self.xyz=self.coord['Generated']

    def put(self,src,dst):
        if isinstance(src,bpy.types.NodeSocket):self.link(src,dst)
        else:dst.default_value=rgb(src) if isinstance(src,str) else src

    def axis(self,src,vec,bias=0):
        dot=self.node('ShaderNodeVectorMath')
        dot.operation='DOT_PRODUCT'
        self.put(src,dot.inputs[0]);self.put(vec,dot.inputs[1])
        return self.math('ADD',dot.outputs['Value'],bias) if bias else dot.outputs['Value']

    def math(self,op,a,b):
        n=self.node('ShaderNodeMath')
        n.operation=op
        self.put(a,n.inputs[0]);self.put(b,n.inputs[1])
        return n.outputs[0]

    def ramp(self,src,stops):
        n=self.node('ShaderNodeValToRGB')
        self.link(src,n.inputs[0])
        b=n.color_ramp
        b.elements.remove(b.elements[-1])
        for i,(p,c) in enumerate(stops):
            e=b.elements.new(p) if i else b.elements[0]
            e.position=p
            e.color=rgb(c)
        return n.outputs[0]

    def mix(self,a,b,f,op='MIX'):
        n=self.node('ShaderNodeMixRGB')
        n.blend_type=op
        for i,v in enumerate((f,a,b)):self.put(v,n.inputs[i])
        return n.outputs[0]

    def paint(self,color,alpha=None,refraction=0):
        em=self.node('ShaderNodeEmission')
        self.put(color,em.inputs[0])
        result=em.outputs[0]
        if alpha is not None or refraction:
            n=self.node('ShaderNodeMixShader')
            if refraction:
                g=self.node('ShaderNodeBsdfRefraction')
                g.inputs['Roughness'].default_value=0
                g.inputs['IOR'].default_value=1.35
                self.put('dbf4ff',g.inputs[0])
                self.put(refraction,n.inputs[0])
                self.link(result,n.inputs[1]);self.link(g.outputs[0],n.inputs[2])
            else:
                self.put(alpha,n.inputs[0])
                self.link(self.node('ShaderNodeBsdfTransparent').outputs[0],n.inputs[1])
                self.link(result,n.inputs[2])
            result=n.outputs[0]
        self.link(result,self.node('ShaderNodeOutputMaterial').inputs[0])
        # Tidy the graph for the packed project.
        def arrange(node,depth,rows,seen):
            if node.name in seen:return
            seen.add(node.name)
            node.location=(-265*depth, -330*rows.get(depth,0))
            rows[depth]=rows.get(depth,0)+1
            for port in node.inputs:
                for link in port.links:arrange(link.from_node,depth+1,rows,seen)
        arrange(next(n for n in self.m.node_tree.nodes if n.type=='OUTPUT_MATERIAL'),0,{},set())
        return self.m

def solid(name,c):return Shader(name).paint(c)
def gloss(name,colors,edge=.94,trans=0):
    s=Shader(name)
    vertical=s.axis(s.xyz,(-.16,.83,.03),.145)
    face=s.ramp(vertical,[(i/(len(colors)-1),c) for i,c in enumerate(colors)])
    facing=s.axis(s.normal,(0,0,1))
    border=s.ramp(facing,[(0,'013280'),(.16,'4e8efe'),(.3,'f5ffff'),(.43,'80caff'),
        (.55,'235bd1'),(.7,'89bfff'),(.78,'d9faff'),(.92,'ffffff'),(1,'eefaff')])
    reflect=s.axis(s.coord['Reflection'],(.26,.26,.24),.495)
    sweep=s.math('ADD',reflect,s.axis(s.xyz,(.09,.07,0),-.08))
    strips=s.ramp(sweep,[(0,'3964bb'),(.19,'001240'),(.24,'ffffff'),(.302,'ffffff'),
        (.342,'091a53'),(.476,'041637'),(.496,'ecfcff'),(.519,'ffffff'),(.55,'044ba5'),
        (.594,'a9eaff'),(.603,'ffffff'),(.62,'010811'),(.803,'00010c'),(.829,'dffeff'),
        (.847,'ffffff'),(.886,'08228b'),(.953,'badfff'),(1,'ffffff')])
    rim=s.math('MINIMUM',1,s.math('MULTIPLY',s.math('SUBTRACT',1,facing),edge*3.1))
    col=s.mix(face,border,rim)
    col=s.mix(col,strips,s.math('ADD',s.math('MULTIPLY',rim,.78),.055),'ADD')
    return s.paint(col,refraction=trans)

navy=solid('Midnight ink','0a2040')
sapphire=solid('Sapphire ink','084abe')
snow=solid('Porcelain','ffffff')
trim=solid('Palladium','b4d7ff')
dark=solid('Screen gasket','091e47')
blue=gloss('Polished sapphire',['011369','0129af','0956f0','278aff','59bcff'],.74)
deep=gloss('Cobalt edges',['051c7d','013dd2','004eff','2b8aff'],.57)
silver=gloss('Brushed aluminium',['5787c8','a2cbff','eef6ff','91b8ed','e4faff'])
glass=gloss('Optical glass',['4588ef','a3d8ff','eef9ff','b6ddff','ffffff'],1,.32)
pearl=gloss('Frosted glass',['afceff','d4e9ff','edf7ff','ffffff'],1)
steel=gloss('Anodised keys',['2354a2','739feb','b0d2ff'],.17)
lens=gloss('Refracting lens',['468dff','85beff','f4fdff'],.47,.73)

def finish(o,parent,m,bevel=0):
    o.parent=parent
    o.data.materials.append(m)
    if bevel:
        b=o.modifiers.new('Polish','BEVEL')
        b.width,b.segments,b.harden_normals=bevel,8,True
        b.use_clamp_overlap=False
        b.limit_method='ANGLE'
        o.modifiers.new('Face normals','WEIGHTED_NORMAL')
    return o

def tile(parent,pos,w,h,d,r,m,b=0):
    points=[]
    for a,cx,cy in [(0,1,1),(90,-1,1),(180,-1,-1),(270,1,-1)]:
        for i in range(13):
            t=radians(a+7.5*i)
            points.append((cx*(w/2-r)+r*cos(t),cy*(h/2-r)+r*sin(t)))
    n=len(points)
    mesh=bpy.data.meshes.new(m.name)
    mesh.from_pydata([(x,y,z) for z in (-d/2,d/2) for x,y in points],[],
        [tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
    obj=bpy.data.objects.new(m.name,mesh)
    sc.collection.objects.link(obj)
    obj.location=pos
    return finish(obj,parent,m,b)

def disc(parent,pos,r,d,m,b=.02):
    bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=r,depth=d,location=pos)
    return finish(bpy.context.object,parent,m,b)

def ring(parent,pos,r,b,m):
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=b,major_segments=192,minor_segments=20,location=pos)
    bpy.ops.object.shade_smooth()
    return finish(bpy.context.object,parent,m)

def orb(parent,x,y,r,m,z=-2):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=r,location=(x,y,z))
    bpy.ops.object.shade_smooth()
    return finish(bpy.context.object,parent,m)

def art(name,path,screen=None):
    s=Shader(name)
    tex=s.node('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(path),check_existing=True)
    tex.interpolation='Linear'
    vector=s.xyz
    if screen:
        width,viewport,header,distance=screen
        iw,ih=tex.image.size
        assert iw==width and viewport+distance<=ih
        # The top navigation stays put. Translate the rest of the real page in
        # texture space, with the original horizontal and vertical pixel ratio.
        y=s.axis(vector,(0,1,0))
        scroll=s.node('ShaderNodeValue').outputs[0]
        key(scroll,'default_value',119,0.)
        key(scroll,'default_value',225,distance/ih)
        mask=s.math('LESS_THAN',y,1-header/viewport)
        offset=s.math('SUBTRACT',1-viewport/ih,s.math('MULTIPLY',mask,scroll))
        uv=s.node('ShaderNodeCombineXYZ')
        s.link(s.axis(vector,(1,0,0)),uv.inputs[0])
        s.link(s.math('ADD',s.math('MULTIPLY',y,viewport/ih),offset),uv.inputs[1])
        vector=uv.outputs[0]
    s.link(vector,tex.inputs[0])
    return s.paint(tex.outputs['Color'],None if screen else tex.outputs['Alpha'])

logo=art('Б • botanical mark',MEDIA/'logo.webp')
desk=art('Desktop • 1440',ASSETS/'page-1440.webp',(1440,900,100,814))
mobile=art('Mobile • 390',ASSETS/'page-390.webp',(390,844,82,772))
fonts={w:bpy.data.fonts.load(str(ASSETS/('Golos-%d.ttf'%w))) for w in [550,670]}

def text(parent,body,x,y,z,width,material=navy,weight=670,align='CENTER',depth=0,tracking=1,height=10):
    c=bpy.data.curves.new(body,'FONT')
    c.body=body
    c.font=fonts[weight]
    c.space_character=tracking
    c.resolution_u=16
    c.extrude=depth
    c.bevel_depth=min(.012,depth*.29)
    c.bevel_resolution=5
    o=bpy.data.objects.new(body,c)
    sc.collection.objects.link(o)
    finish(o,parent,material)
    bpy.context.view_layer.update()
    xs,ys=zip(*[(p[0],p[1]) for p in o.bound_box])
    f=min(width/(max(xs)-min(xs)),height/(max(ys)-min(ys)))
    o.scale=(f,)*3
    o.location=(x-f*(min(xs) if align=='LEFT' else (max(xs)+min(xs))*.5),y-f*(min(ys)+max(ys))*.5,z)
    return o

def studio(root,shadows,alternate=False):
    s=Shader('Silk • '+root.name)
    tone=s.axis(s.xyz,((-.38 if alternate else .38),-.66,0),(.98 if alternate else .6))
    color=s.ramp(tone,[(0,'ffffff'),(.25,'f8fbff'),(.49,'ebf5ff'),(.7,'cce7ff'),(1,'8ec2ff')])
    for x,y,w,h,opacity in shadows:
        delta=s.node('ShaderNodeVectorMath')
        delta.operation='SUBTRACT'
        s.link(s.xyz,delta.inputs[0])
        delta.inputs[1].default_value=(.5+x/20,.5+y/12,0)
        size=s.node('ShaderNodeVectorMath')
        size.operation='MULTIPLY'
        s.link(delta.outputs[0],size.inputs[0])
        size.inputs[1].default_value=(20/w,12/h,0)
        dist=s.node('ShaderNodeVectorMath')
        dist.operation='DOT_PRODUCT'
        for i in [0,1]:s.link(size.outputs[0],dist.inputs[i])
        weight=s.math('POWER',s.math('MAXIMUM',0,s.math('SUBTRACT',1,dist.outputs['Value'])),3)
        color=s.mix(color,'1255bc',s.math('MULTIPLY',weight,opacity))
    tile(root,(0,0,-8),20,12,.02,.1,s.paint(color))
    # Broad arcs cut by the edges of the camera, well behind the main objects.
    hand=-1 if alternate else 1
    for radius,tube,mat in [(5.69,.216,lens),(6.09,.042,glass),(6.24,.015,snow)]:
        rot(ring(root,(9.81*hand,6.80,-5),radius,tube,mat),16,-5,9*hand)
    for radius,tube,mat in [(6.33,.46,glass),(5.74,.026,snow)]:
        rot(ring(root,(-10.22*hand,-7.21,-5),radius,tube,mat),8,12,10*hand)

def shot(number,label,start,end,shadows,accents,alternate=False):
    root=group('%02d • %s'%(number,label),pos=((number-1)*40,0,0))
    camera=bpy.data.cameras.new(label)
    camera.type='ORTHO'
    cam=bpy.data.objects.new(label,camera)
    sc.collection.objects.link(cam)
    cam.parent=root
    key(cam,'location',start,(-.09,.06,32))
    key(cam,'location',end,(.09,-.06,32))
    key(camera,'ortho_scale',start,16.34)
    key(camera,'ortho_scale',end,15.78)
    if number==1:sc.camera=cam
    sc.timeline_markers.new(label,frame=start).camera=cam
    studio(root,shadows,alternate)
    for j,(x,y,r,m) in enumerate(accents):
        bubble=orb(root,x,y,r,m,-2.8)
        key(bubble,'location',start,(x,y-.14,-2.8))
        key(bubble,'location',end,(x+.17,y+.18,-2.8))
    return root

def brand(parent,x,y,z,r):
    disc(parent,(x,y,z),r,.21,glass,.095)
    disc(parent,(x,y,z+.124),r*.925,.075,snow,.035)
    disc(parent,(x,y,z+.17),r*.88,.009,logo,0)
    ring(parent,(x,y,z+.133),r*.949,.021,trim)

# 0–3s. The actual botanical mark is inset into a rounded optical block.
opening=shot(1,'Бухгалтерия',1,90,[(-4.4,-3.04,4.2,.82,.39),(-4.5,-1.4,5,4,.23)],
    [(-7.12,2.77,.25,blue),(-6.43,3.54,.12,lens),(-1.78,-2.84,.39,lens),(6.95,-3.21,.21,blue)])
gem=group('Logo block',opening,(-4.43,.25,0))
rot(gem,6,-13,6)
tile(gem,(0,0,-.415),5.07,5.07,.42,.99,deep,.19)
tile(gem,(0,0,-.026),5.23,5.23,.35,1.02,glass,.165)
tile(gem,(0,0,.207),4.97,4.97,.112,.91,pearl,.053)
brand(gem,0,.36,.38,1.925)
text(gem,'БУХ-ИННОВАЦИЯ',0,-1.94,.294,3.76,navy,670,tracking=1.12)
lift(gem,1,35,.48,-12)
key(gem,'rotation_euler',90,(radians(4),radians(-7),radians(3)))
headline=group('Title',opening)
for j,(line,y,width,mat) in enumerate([('Бухгалтерия',1.23,7.17,navy),('для бизнеса.',-.01,7.38,sapphire)]):
    lift(text(headline,line,-.73,y,0,width,mat,align='LEFT'),1+j*4,24,.34)
lift(text(headline,'Для ИП и ООО',-.73,-1.64,0,4.65,navy,550,'LEFT'),10,23,.21)

# 3–8s. The laptop display and keyboard share a hinge. Its base projects toward
# the lens. The phone has a separate footprint and a full-height 390:844 screen.
devices=shot(2,'Сайт',91,240,[(-2.01,-3.8,7.2,.81,.39),(5.1,-3.89,2.8,.57,.45),
    (4.92,-.92,3.61,5,.24),(-1.9,-1.7,7.32,4,.19)],[],True)
notebook=rot(group('Laptop',devices,(-2.33,.575,0)),0,5,0)
lid=rot(group('Display',notebook,(0,-3.07,0)),-8,0,0)
tile(lid,(0,3.07,0),9.91,6.45,.25,.354,glass,.108)
tile(lid,(0,3.07,.142),9.699,6.236,.091,.238,dark,.04)
tile(lid,(0,3.07,.195),9.41,5.88125,.012,.124,desk)
disc(lid,(0,6.095,.198),.042,.016,silver,.006)
base=rot(group('Keyboard',notebook,(0,-3.18,.19)),-77,0,0)
tile(base,(0,-2.58,0),10.18,5.12,.229,.285,glass,.097)
tile(base,(0,-2.58,.12),9.99,4.96,.053,.233,silver,.023)
tile(base,(0,-1.837,.154),9.01,2.965,.04,.143,steel,.016)
for row in range(5):
    for col in range(14):
        if row==4 and 4<=col<=9:
            if col!=4:continue
            x,kw=0,3.64
        else:x,kw=(col-6.5)*.622,.572
        tile(base,(x,-.69-row*.569,.22),kw,.507,.081,.055,pearl,.023)
tile(base,(0,-4.143,.161),3.49,1.413,.027,.117,steel,.01)
tile(base,(0,-4.143,.184),3.396,1.33,.019,.099,silver,.008)
lift(notebook,91,23,.22)
phone=rot(group('Phone',devices,(5.52,.03,1.2)),3,-11,-3)
tile(phone,(0,0,0),3.683,7.492,.425,.56,glass,.182)
tile(phone,(0,0,.229),3.52,7.345,.109,.468,dark,.051)
tile(phone,(0,0,.29),3.316,3.316*844/390,.012,.38,mobile)
for y in [1.476,.772]:tile(phone,(-1.862,y,0),.044,.52,.148,.019,silver,.016)
tile(phone,(1.86,.94,0),.042,.805,.172,.02,silver,.017)
lift(phone,91,24,.43,6)
key(phone,'rotation_euler',240,(radians(2),radians(-5),radians(-1)))

# 8–15s. Raised optical cards carry the same five Cycles models as the site.
items=[('acc','Бухгалтерское','обслуживание'),('hr','Кадровое','обслуживание'),
       ('management','Управленческий','учёт'),('reg','Регистрация','ООО и ИП'),
       ('restore','Восстановление','бухучёта')]
centers=[(-4.94,1.94),(0,1.94),(4.94,1.94),(-2.47,-1.91),(2.47,-1.91)]
services=shot(3,'Услуги',241,450,[(x+.06,y-.77,3.43,2.64,.35) for x,y in centers],
    [(-6.15,-2.16,.52,lens),(-5.59,-3.21,.174,blue),(5.98,-1.48,.278,blue),(6.6,-2.68,.647,lens)])
for i,((icon,line1,line2),(x,y)) in enumerate(zip(items,centers)):
    card=rot(group(icon,services,(x,y,0)),4,-x*1.17,0)
    tile(card,(.012,-.041,-.267),4.543,3.449,.081,.41,silver,.037)
    tile(card,(0,0,-.088),4.59,3.483,.262,.438,glass,.128)
    tile(card,(0,0,.069),4.432,3.327,.062,.36,pearl,.03)
    texture=art(icon,MEDIA/(icon+'.webp'))
    model=tile(card,(0,.596,.197),1.977,1.977,.008,.01,texture)
    lift(model,245+i*4,27,.119,-6)
    key(model,'rotation_euler',432,(0,0,radians(3 if i%2 else -3)))
    for j,line in enumerate((line1,line2)):
        text(card,line,0,-.626-j*.55,.125,3.99,navy,670,height=.431)
    lift(card,241+i*4,23,.186)

# 15–17s. Solid extruded numerals with a sapphire bevel.
experience=shot(4,'Опыт',451,510,[(-4.09,-2.42,4.68,.83,.36),(-4.32,.08,4.8,4.6,.18)],
    [(-7.12,2.641,.33,lens),(-1.41,2.79,.187,blue),(6.39,-3.19,.403,lens)],True)
rot(ring(experience,(-4.114,.07,-2.36),3.145,.128,glass),-8,-10,11)
years=rot(group('20',experience,(-4.182,.06,.12)),6,-13,4)
text(years,'20',0,0,0,5.75,blue,670,depth=.044)
lift(years,451,16,.33,-6)
for j,(caption,w,color) in enumerate([('лет опыта',5.393,sapphire),('специалиста',6.82,navy),('в бухгалтерии',7.914,navy)]):
    lift(text(experience,caption,-.87,1.268-j*1.27,0,w,color,670,'LEFT'),451+j*2,15,.24)

# 17–20s. Keep the phone number on a single high-contrast line.
contact=shot(5,'MAX',511,600,[(0,-1.78,8.52,2.55,.29),(0,1.914,2.66,1.99,.18)],
   [(-6.62,2.03,.633,lens),(-5.632,2.87,.19,blue),(6.14,1.26,.236,blue),
    (6.53,-3.237,.464,lens),(-5.93,-3.37,.203,blue)])
mark=group('Seal',contact,(0,2.241,0))
brand(mark,0,0,0,1.206)
lift(mark,511,21,.29,9)
lift(text(contact,'Напишите нам в MAX:',0,.259,0,9.392,navy,550),511,19,.25)
pill=group('MAX',contact,(0,-1.683,0))
tile(pill,(0,0,0),13.1,2.138,.29,1.06,glass,.131)
tile(pill,(0,0,.19),12.82,1.873,.164,.932,deep,.078)
text(pill,'+7 967 300-44-22',0,0,.298,10.741,snow,670)
lift(pill,514,22,.367)

frames=[58,115,349,486,564]
sc.frame_set(1)
bpy.context.view_layer.update()
if MODE=='check':
    for frame in frames:
        sc.frame_set(frame)
        print(frame,sc.camera.name,[round(n,2) for n in sc.camera.matrix_world.translation])
    print('objects',len(sc.objects))
elif MODE=='project':
    bpy.data.texts.load(str(HERE/'promo.py'))
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'promo.blend'),compress=True)
else:
    if MODE=='stills':
        sc.render.resolution_percentage=25
        sc.render.image_settings.file_format='PNG'
        sc.cycles.samples=16
        for i,f in enumerate(frames,1):
            sc.frame_set(f)
            sc.render.filepath=str(OUT/f'scene-{i}.png')
            bpy.ops.render.render(write_still=True)
    else:
        if MODE=='draft':
            sc.render.resolution_percentage=25
            sc.cycles.samples=2
        sc.render.filepath=str(OUT/('draft.mp4' if MODE=='draft' else 'promo.mp4'))
        bpy.ops.render.render(animation=True)
