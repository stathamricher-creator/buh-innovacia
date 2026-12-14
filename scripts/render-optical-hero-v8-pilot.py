"""Native v8 desktop motion direction pilot. Three representative frames; not a production asset."""
import bpy, sys, os, json, math, hashlib, importlib.util
from pathlib import Path
from mathutils import Matrix, Vector
target=sys.argv[sys.argv.index('--')+1]
assert target=='desktop'
sys.argv=['blender','--']
lib={'__name__':'studio'}
src=Path(__file__).with_name('render-optics.py')
exec(compile(src.read_text(),str(src),'exec'),lib)
s=lib['sc']; cam=lib['camera']; plate=lib['plate']; ring=lib['ring']; circle=lib['circle']; stroke=lib['stroke']; mat=lib['mat']
# Preserve physical Cycles material roles; lift the key/rim exposure rather than adding fake glow.
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=-.25
lib['strip']('OI8 upper silk',(2,5,8),5,2.4,420,(.86,.94,1))
lib['strip']('OI8 column rim',(5,-1,5),.8,5.5,340,(.69,.86,1))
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
blue=mat('OI3 Blue enamel',(.035,.24,.82),.13,.12,0,.32)
pale=mat('OI3 Ice enamel',(.56,.78,.98),.16,.06,0,.28)
column_blue=mat('OI8 data sapphire',(.025,.16,.66),.12,.15,0,.34)
column_cap=mat('OI8 ceramic cap',(.88,.96,1),.17,.08,0,.28)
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
    slab(0,0,z,w,h,.16,cobalt,.28,.055)
    slab(0,0,z+.10,w-.08,h-.08,.055,glass,.26,.022)
    slab(0,0,z+.155,w-.22,h-.22,.055,steel,.24,.022)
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
    base(4.65 if mobile else 5.30,4.0 if mobile else 3.80,-.70)
    group('Ledger stack',-1.10 if mobile else -1.43,.47,-.42,-10)
    slab(0,0,0,2.50,2.42,.24,cobalt,.20,.10)
    slab(0,.01,.15,2.40,2.32,.11,satin,.17,.045)
    slab(.02,.05,.26,2.30,2.22,.13,paper,.15,.055)
    label('Raised ledger title','УЧЁТ',-.18,.66,.332,.25)
    for i,w in enumerate([1.36,1.08,1.28]):
        line(-.22,.30-i*.37,.34,w,ink,.045)
    endgroup()
    # Mobile uses a staggered back-left sheet rather than shrinking desktop.
    sheet(-1.28 if mobile else -1.56,1.20 if mobile else 1.06,.10,15,1.76 if mobile else 1.98,2.38)
    report_group=group('Report spine',.59 if mobile else .61,-.32,.05,-3)
    w=2.65 if mobile else 2.88
    slab(0,0,0,w,2.35,.27,cobalt,.23,.11)
    slab(0,0,.19,w-.14,2.21,.14,paper,.16,.06)
    label('Raised report title','ОТЧЁТ',-.30,-1.045,.270,.22)
    for yy in (-.72,-.35,.02):line(0,yy,.267,w-.32,pale,.023)
    # Ascending data columns run left to right with larger clear gaps.
    for i,depth in enumerate([.65,1.35,2.25,3.35] if not mobile else [.34,.75,1.24,1.82]):
        x=(-.81+i*.52) if mobile else (-1.02+i*.66)
        bw=.36 if mobile else .43
        g=bpy.data.objects.new('Column '+str(i+1),None);s.collection.objects.link(g);g.parent=report_group;g.location=(x,-.20,.30);lib['pivot']=g
        slab(0,0,depth/2,bw,.56,depth,[pale,blue,blue,column_blue][i],.075,.075)
        slab(0,0,.01+depth,bw-.05,.49,.055,column_cap,.065,.022)
        slab(0,0,.055+depth,bw-.09,.45,.04,glass,.05,.016)
        lib['pivot']=report_group
    endgroup()
    # Reserve a separate verification zone: right of the narrower desktop
    # report, front-left of the compact mobile report. The rim is seated on
    # the chassis, not floating under or intersecting the analytics plane.
    slab(2.25,-1.54,-.38,1.04,.92,.28,cobalt,.20,.075)
    seal_group=group('Verification seal',2.25,-1.54,.18,0)
    seal_group.rotation_euler.x=math.radians(37)
    circle(0,0,0,.69,.22,.07,steel)
    circle(0,0,.15,.61,.18,.065,blue)
    ring(.27,.65,.045,glass)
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
    glyph.scale.x=glyph.scale.y=1.65
    for mod in glyph.modifiers:
        if mod.type=='BEVEL':mod.use_clamp_overlap=True
    endgroup()

assembly()
x,y,z=map(math.radians,(-54,-16,-10) if target=='desktop' else (-41,-7,-5))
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

# One continuous physical sequence; columns grow from anchored bottom pivots.
s.frame_start=1;s.frame_end=48;s.render.fps=24
ledger=bpy.data.objects['Ledger stack'];document=bpy.data.objects['Document'];report=bpy.data.objects['Report spine'];seal=bpy.data.objects['Verification seal']
def align(o,offset,angle,start,end):
    final=o.location.copy();rot=o.rotation_euler.copy()
    for f,t in [(1,0),(start,0),(end,1),(48,1)]:
        o.location=final+Vector(offset)*(1-t);o.rotation_euler=rot.copy();o.rotation_euler.z+=math.radians(angle)*(1-t)
        o.keyframe_insert(data_path='location',frame=f);o.keyframe_insert(data_path='rotation_euler',frame=f)
align(ledger,(-.31,.10,.12),-5,5,17)
align(document,(-.38,.29,.21),9,7,20)
align(report,(.18,-.08,.12),-4,9,22)
for i in range(4):
    o=bpy.data.objects['Column '+str(i+1)]
    for f,v in [(1,.18),(15+i*3,.18),(25+i*3,1),(48,1)]:
        o.scale.z=v;o.keyframe_insert(data_path='scale',frame=f)
align(seal,(.10,-.08,.15),-12,27,40)
for f,t in [(1,.87),(28,.87),(40,1),(48,1)]:
    seal.scale=(t,t,t);seal.keyframe_insert(data_path='scale',frame=f)
# Fit the unchanged camera to every evaluated frame, including typography.
# Camera projection depends on output aspect ratio: establish the square output first.
s.render.resolution_x=s.render.resolution_y=1024;s.render.resolution_percentage=100
s.render.pixel_aspect_x=s.render.pixel_aspect_y=1
allp=[]
for f in range(1,49):
    s.frame_set(f);allp.extend(points())
lo=[min(v[i] for v in allp) for i in range(3)];hi=[max(v[i] for v in allp) for i in range(3)]
root.location.x=-(hi[0]+lo[0])/2;root.location.y=-(hi[1]+lo[1])/2
cam.data.ortho_scale=max(hi[0]-lo[0],hi[1]-lo[1])*1.20
bounds=[]
for f in range(1,49):
    s.frame_set(f);p=[world_to_camera_view(s,cam,v) for v in points()]
    b=[min(v.x for v in p),min(v.y for v in p),max(v.x for v in p),max(v.y for v in p)]
    assert min(b[0],b[1],1-b[2],1-b[3])>=.075,(f,b)
    bounds.append(b)
s.render.resolution_x=s.render.resolution_y=1024;s.render.resolution_percentage=100
s.render.film_transparent=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='8'
s.cycles.samples=128;s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.02;s.cycles.max_bounces=14;s.cycles.transmission_bounces=10
s.render.use_persistent_data=True
s.frame_set(48);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(out/'hero-v8-pilot.blend'))
for f in (1,24,48):
    s.frame_set(f);s.render.filepath=str(out/f'frame-{f:03d}.png');bpy.ops.render.render(write_still=True)
(out/'settings.json').write_text(json.dumps({'target':'desktop','engine':s.render.engine,'blender':bpy.app.version_string,'samples':128,'resolution':[1024,1024],'timeline':[1,48],'fps':24,'evaluated_bounds':bounds,'rendered_frames':[1,24,48],'status':'motion direction pilot; full render and visual acceptance pending'},indent=2))
