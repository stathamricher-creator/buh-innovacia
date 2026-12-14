"""Physical native hero v5: independently authored desktop/mobile. Pilot only until visual comparison and motion acceptance."""
import bpy, sys, os, json, math, hashlib, importlib.util
from pathlib import Path
from mathutils import Matrix
target=sys.argv[sys.argv.index('--')+1]
assert target in ('desktop','mobile')
sys.argv=['blender','--']
lib={'__name__':'studio'}
src=Path(__file__).with_name('render-optics.py')
exec(compile(src.read_text(),str(src),'exec'),lib)
s=lib['sc']; cam=lib['camera']; plate=lib['plate']; ring=lib['ring']; circle=lib['circle']; stroke=lib['stroke']; mat=lib['mat']
out=Path(os.environ['RENDER_DIR']);out.mkdir(parents=True,exist_ok=True)
root=bpy.data.objects.new('OI3 assembly',None);s.collection.objects.link(root);lib['pivot']=root
# Shared physical material system: same approved roles as the physical coupon.
material_src=Path(__file__).with_name('optical-physical-materials.py')
spec=importlib.util.spec_from_file_location('physical',material_src)
physical=importlib.util.module_from_spec(spec);spec.loader.exec_module(physical)
font=bpy.data.fonts.load(os.environ['OI_FONT_TTF'])
glass=physical.improve(mat('OI3 Optical crystal',(.94,.98,1),.027,0,1,.08,1.49),'crystal')
satin=physical.improve(mat('OI3 Satin',(.86,.93,.98),.17,0,.83,.10,1.46),'satin')
paper=physical.improve(mat('OI3 Ivory',(.91,.89,.84),.68,0,0,.03),'paper')
ink=mat('OI3 Print',(.012,.036,.082),.48,0,0,.03)
steel=physical.improve(mat('OI3 Brushed aluminium',(.65,.71,.79),.29,.94,0,.12),'aluminium')
cobalt=mat('OI3 Sapphire ceramic',(.025,.075,.22),.24,.14,0,.20)
blue=mat('OI3 Blue enamel',(.06,.27,.68),.18,.08,0,.23)
pale=mat('OI3 Ice enamel',(.40,.67,.91),.22,.04,0,.18)
accent=mat('OI3 Status green',(.20,.42,.055),.29,0,0,.10)
def slab(x,y,z,w,h,d,m,r=.15,b=.06):
    o=plate(x,y,z,w,h,d,min(r,w*.45,h*.45),m,min(b,d*.43,w*.2,h*.2))
    for mod in o.modifiers:
        if mod.type=='BEVEL':mod.use_clamp_overlap=True
    return o
def line(x,y,z,w,m=ink,h=.06):
    return slab(x,y,z,w,h,.018,m,.009,.006)
def label(name,text,x,y,z,size,m=ink):
    curve=bpy.data.curves.new(name,'FONT');curve.body=text;curve.font=font
    curve.align_x='CENTER';curve.size=size;curve.extrude=.003;curve.bevel_depth=.001;curve.resolution_u=12
    obj=bpy.data.objects.new(name,curve);s.collection.objects.link(obj)
    obj.location=(x,y,z);lib['finish'](obj,m)
    return obj
def group(name,x,y,z,angle=0):
    g=bpy.data.objects.new(name,None);s.collection.objects.link(g);g.parent=root
    g.location=(x,y,z);g.rotation_euler.z=math.radians(angle);lib['pivot']=g
    return g
def endgroup():lib['pivot']=root
def sheet(x,y,z,angle=0,w=2.2,h=2.9):
    group('Document',x,y,z,angle)
    slab(0,0,0,w,h,.12,paper,.12,.045)
    label('Raised document title','УЧЁТ',0,h*.27,.066,w*.17)
    for i in range(4):
        width=w*(.66-.06*(i%3))
        line(-w*.36+width/2,h*.11-i*h*.14,.072,width,ink,.045)
    endgroup()
def base(w=5.1,h=3.9,z=-.75):
    slab(0,0,z,w,h,.38,cobalt,.35,.15)
    slab(0,0,z+.21,w-.12,h-.12,.065,steel,.31,.024)
def frame(x,y,z,w,h):
    # Open optical border avoids obscuring document and data glyphs.
    for xx in (x-w/2,x+w/2):
        slab(xx,y,z,.12,h,.16,glass,.05,.05)
    for yy in (y-h/2,y+h/2):
        slab(x,yy,z,w-.14,.12,.16,glass,.05,.05)
def bars(x,y,z,hs,spacing=.48):
    for i,h in enumerate(hs):
        slab(x+i*spacing,y+h/2,z,.30,h,.24,blue if i%2 else pale,.065,.06)
def report(x,y,z,w=2.9,h=2.35):
    slab(x,y,z,w,h,.25,paper,.16,.09)
    line(x-w*.22,y+h*.34,z+.14,w*.45,ink,.085)
    bars(x-w*.33,y-h*.33,z+.27,[.35,.58,.47,.86,1.15],w*.16)
    frame(x,y,z+.48,w-.09,h-.09)
def check(x,y,z,scale=1):
    circle(x,y,z,.42*scale,.18,.06,accent)
    stroke([(x-.22*scale,y,z+.11),(x-.06*scale,y-.16*scale,z+.11),(x+.25*scale,y+.20*scale,z+.11)],.045*scale,paper)
def grid(x,y,z,cols,rows,dx=.54,dy=.48):
    for i in range(cols):
        for j in range(rows):
            slab(x+i*dx,y-j*dy,z,.39,.33,.10,pale if (i+j)%3 else blue,.065,.035)
def assembly():
    # Optical instrument, not a floating folder. A solid, low sapphire chassis
    # carries three distinct levels: source documents, analytical ledger and
    # ascending volumetric data. Front-facing camera makes z read upward.
    mobile=target=='mobile'
    base(4.65 if mobile else 5.95,4.0 if mobile else 4.05,-.95)
    group('Ledger stack',-1.10 if mobile else -1.70,.47,-.42,-7)
    slab(0,0,0,2.50,2.42,.24,cobalt,.20,.10)
    slab(0,.01,.15,2.40,2.32,.11,satin,.17,.045)
    slab(.02,.05,.26,2.30,2.22,.13,paper,.15,.055)
    label('Raised ledger title','УЧЁТ',-.18,.66,.332,.25)
    for i,w in enumerate([1.36,1.08,1.28]):
        line(-.22,.30-i*.37,.34,w,ink,.045)
    endgroup()
    # Mobile uses a staggered back-left sheet rather than shrinking desktop.
    sheet(-1.28 if mobile else -1.78,1.20 if mobile else .94,.10,11,1.76 if mobile else 1.98,2.25)
    group('Report spine',.59 if mobile else .60,-.38,.05,0)
    w=2.65 if mobile else 2.88
    slab(0,0,0,w,2.35,.27,cobalt,.23,.11)
    slab(0,0,.19,w-.14,2.21,.14,paper,.16,.06)
    label('Raised report title','ОТЧЁТ',-.30,.80,.267,.25)
    for yy in (-.72,-.35,.02):line(0,yy,.267,w-.32,pale,.023)
    # Ascending data columns run left to right with larger clear gaps.
    for i,depth in enumerate([.40,.89,1.55,2.28] if not mobile else [.34,.75,1.24,1.82]):
        x=(-.81+i*.52) if mobile else (-1.02+i*.66)
        bw=.36 if mobile else .43
        slab(x,-.20,.30+depth/2,bw,.56,depth,[pale,blue,blue,cobalt][i],.075,.075)
        slab(x,-.20,.31+depth,bw-.05,.49,.055,glass,.065,.022)
    endgroup()
    # Reserve a separate verification zone: right of the narrower desktop
    # report, front-left of the compact mobile report. The rim is seated on
    # the chassis, not floating under or intersecting the analytics plane.
    group('Verification seal',-1.42 if mobile else 2.40,-1.45 if mobile else -1.35,-.59,0)
    circle(0,0,0,.49,.22,.07,steel)
    circle(0,0,.15,.42,.18,.065,cobalt)
    ring(.27,.46,.035,glass)
    # Closed, beveled mesh glyph, rather than a swept curve with duplicated
    # endpoint boundaries reported by the native geometry audit.
    outline=[(-.24,.015),(-.19,.065),(-.055,-.075),(.17,.18),(.22,.135),(-.055,-.19)]
    area=sum(x*y2-x2*y for (x,y),(x2,y2) in zip(outline,outline[1:]+outline[:1]))
    if area<0:outline.reverse()
    m=len(outline)
    mesh=bpy.data.meshes.new('Verification glyph solid')
    mesh.from_pydata([(x,y,z) for z in (.2375,.2725) for x,y in outline],[],
        [tuple(reversed(range(m))),tuple(range(m,2*m))]+[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)])
    mesh.update()
    glyph=bpy.data.objects.new('Verification glyph solid',mesh)
    s.collection.objects.link(glyph)
    lib['finish'](glyph,paper,.007)
    for mod in glyph.modifiers:
        if mod.type=='BEVEL':mod.use_clamp_overlap=True
    endgroup()

assembly()
x,y,z=map(math.radians,(-54,-12,-8) if target=='desktop' else (-41,-7,-5))
root.rotation_euler=(Matrix.Rotation(z,3,'Z')@Matrix.Rotation(x,3,'X')@Matrix.Rotation(y,3,'Y')).to_euler()
from bpy_extras.object_utils import world_to_camera_view
def points():
    bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();p=[]
    for obj in root.children_recursive:
        if obj.type not in {'MESH','CURVE','FONT'}:continue
        ev=obj.evaluated_get(deps);mesh=ev.to_mesh()
        if mesh:
            p.extend(ev.matrix_world @ v.co for v in mesh.vertices);ev.to_mesh_clear()
    assert p
    return p
p=points();lo=[min(v[i] for v in p) for i in range(3)];hi=[max(v[i] for v in p) for i in range(3)]
root.location.x=-(hi[0]+lo[0])/2;root.location.y=-(hi[1]+lo[1])/2
cam.data.ortho_scale=max(hi[0]-lo[0],hi[1]-lo[1])*1.20
s.render.resolution_x=s.render.resolution_y=1600
s.render.resolution_percentage=100;s.render.film_transparent=True
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='8'
s.cycles.samples=192;s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.015
s.cycles.max_bounces=14;s.cycles.transmission_bounces=10
p=[world_to_camera_view(s,cam,v) for v in points()]
bounds=[min(v.x for v in p),min(v.y for v in p),max(v.x for v in p),max(v.y for v in p)]
assert min(bounds[0],bounds[1],1-bounds[2],1-bounds[3])>=.075,bounds
materials={}
for m in (glass,satin,paper,steel):
    n=m.node_tree.nodes.get('Principled BSDF')
    materials[m.name]={'nodes':[o.bl_idname for o in m.node_tree.nodes],'roughness':n.inputs['Roughness'].default_value,'ior':n.inputs['IOR'].default_value,'metallic':n.inputs['Metallic'].default_value,'transmission':n.inputs['Transmission Weight'].default_value,'slots':sum(slot.material==m for obj in root.children_recursive for slot in obj.material_slots)}
    assert materials[m.name]['slots']>0,m.name
s.render.filepath=str(out/'scene.png')
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'scene.blend'))
bpy.ops.render.render(write_still=True)
(out/'settings.json').write_text(json.dumps({'target':target,'blender':bpy.app.version_string,'engine':s.render.engine,'samples':s.cycles.samples,'resolution':[1600,1600],'bounds':bounds,'materials':materials,'labels':[o.data.body for o in root.children_recursive if o.type=='FONT'],'status':'new physical still pilot, not accepted motion or production'},indent=2))
