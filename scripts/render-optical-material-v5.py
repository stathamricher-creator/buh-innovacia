"""Physical material acceptance coupon with actual raised local Golos typography.
Both backgrounds are physically lit; transparent version separately validates alpha.
"""
import bpy,os,math,json,importlib.util
from pathlib import Path
from mathutils import Vector
out=Path(os.environ['RENDER_DIR']);out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=192
s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.012
s.cycles.use_denoising=True;s.cycles.max_bounces=16;s.cycles.transmission_bounces=12
s.cycles.glossy_bounces=10;s.cycles.diffuse_bounces=4
s.render.resolution_x=1920;s.render.resolution_y=1440;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='8'
s.view_settings.view_transform='AgX'
s.world=bpy.data.worlds.new('Neutral studio');s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.65,.72,.84,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.25
def mat(name,color,roughness,metal=0,transmission=0,ior=1.48):
    m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF']
    for k,v in {'Base Color':(*color,1),'Roughness':roughness,'Metallic':metal,'Transmission Weight':transmission,'IOR':ior}.items():p.inputs[k].default_value=v
    return m
spec=importlib.util.spec_from_file_location('physical',Path(__file__).with_name('optical-physical-materials.py'))
lib=importlib.util.module_from_spec(spec);spec.loader.exec_module(lib)
glass=lib.improve(mat('Crystal base',(.89,.96,1),.035,transmission=1,ior=1.49),'crystal')
satin=lib.improve(mat('Satin base',(.82,.91,.97),.25,transmission=.82,ior=1.46),'satin')
paper=lib.improve(mat('Ivory base',(.88,.86,.81),.69),'paper')
metal=lib.improve(mat('Metal base',(.61,.67,.75),.29,.94),'aluminium')
ink=mat('Midnight ink',(.012,.035,.075),.46)
blue=mat('Sapphire enamel',(.014,.075,.28),.24,.15)
background=mat('Studio backdrop',(.62,.67,.73),.66)
font=bpy.data.fonts.load(os.environ['OI_FONT_TTF'])
def slab(name,loc,dimensions,material,bevel):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dimensions
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(material)
    b=o.modifiers.new('Physical edge bevel','BEVEL');b.width=bevel;b.segments=12;b.harden_normals=True;b.use_clamp_overlap=True
    o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
def label(name,text,loc,size,material,relief=.012):
    c=bpy.data.curves.new(name,'FONT');c.body=text;c.font=font;c.align_x='CENTER';c.size=size;c.extrude=relief;c.bevel_depth=.001
    o=bpy.data.objects.new(name,c);s.collection.objects.link(o);o.location=loc;o.data.materials.append(material);return o
for x,y,m in [(-1.65,1.3,glass),(1.65,1.3,satin),(-1.65,-1.3,paper),(1.65,-1.3,metal)]:
    slab(m.name+' substrate',(x,y,.11),(2.65,1.95,.16),paper,.055)
    if m in (glass,satin):
        for i in range(3):
            slab('Underlying optical test line',(x-.35,y+.56-i*.24,.205),(1.55-i*.14,.065,.018),ink,.008)
    slab('Sample '+m.name,(x,y,.53),(2.85,2.1,.38),m,.115)
# Essential print sits on a deliberately opaque reading plane ABOVE satin.
slab('Satin opaque reading plane',(1.65,.89,.756),(2.22,.62,.06),paper,.02)
label('Satin visible label','УЧЁТ',(1.65,.79,.791),.29,ink,.005)
# Paper: actual readable glyphs and same-material emboss, restrained rules.
label('Paper title','ОТЧЁТ',(-1.65,-.85,.735),.37,ink,.009)
label('Paper embossed title','УЧЁТ',(-1.65,-1.42,.735),.32,paper,.022)
for i in range(2):
    slab('Paper structured rule',(-1.80,-1.72-i*.23,.739),(1.55-i*.28,.045,.026),ink,.008)
for i in range(3):
    slab('Metal contrast detail',(1.50,-.83-i*.35,.739),(1.55-i*.18,.06,.026),blue,.009)
floor=slab('Backdrop',(0,0,-.16),(200,200,.25),background,.03)
def area(name,loc,power,w,h,color):
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name
    o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.data.shape='RECTANGLE'
    o.data.size=w;o.data.size_y=h;o.data.energy=power;o.data.color=color
area('Silk key',(-4,5,8),1250,6,4,(1,.94,.87))
area('Edge strip',(5,2,5),1050,.8,6,(.75,.85,1))
area('Soft fill',(-5,-3,4),460,4,4,(.85,.92,1))
area('Rear rim',(1,6,3),650,5,1,(.68,.82,1))
bpy.ops.object.camera_add(location=(6,-8,14));cam=bpy.context.object
cam.rotation_euler=(Vector((0,0,.2))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=9.4;s.camera=cam
for theme,c in [('light',(.62,.67,.73)),('dark',(.018,.029,.052)),('alpha',None)]:
    floor.hide_render=c is None;s.render.film_transparent=c is None
    if c:background.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1)
    s.render.filepath=str(out/f'material-{theme}.png')
    bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(out/f'material-{theme}.blend'))
    bpy.ops.render.render(write_still=True)
materials={}
for m in (glass,satin,paper,metal):
    p=m.node_tree.nodes['Principled BSDF']
    materials[m.name]={'nodes':[n.bl_idname for n in m.node_tree.nodes],'roughness':p.inputs['Roughness'].default_value,'ior':p.inputs['IOR'].default_value,'metallic':p.inputs['Metallic'].default_value,'transmission':p.inputs['Transmission Weight'].default_value}
(out/'settings.json').write_text(json.dumps({'target':'materials','blender':bpy.app.version_string,'engine':s.render.engine,'samples':s.cycles.samples,'resolution':[1920,1440],'materials':materials,'text':[{'body':o.data.body,'name':o.name,'extrude':o.data.extrude,'z':o.location.z} for o in s.objects if o.type=='FONT'],'physical_backgrounds':['light','dark'],'transparent':'alpha','status':'physical coupon v5, visual review required'},indent=2))
