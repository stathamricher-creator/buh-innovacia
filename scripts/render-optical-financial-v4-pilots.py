"""Independent native financial art pilots for Gemini V4's five asset slots.
Geometry and materials are authored in Blender; not a production integration.
Exact native aspect ratios, fixed camera, transparent alpha, no fictitious figures.
"""
import bpy,sys,os,json,math,hashlib,importlib.util
from pathlib import Path
from mathutils import Matrix,Vector
from bpy_extras.object_utils import world_to_camera_view
target=sys.argv[sys.argv.index('--')+1]
sys.argv=['blender','--']
specs={'documents':(1280,640,95000),'cashflow':(840,540,90000),'lens':(480,480,45000),'route':(640,320,65000),'finale':(880,670,130000)}
assert target in specs
out=Path(os.environ['RENDER_DIR']);out.mkdir(parents=True,exist_ok=True)
studio=Path(__file__).with_name('render-optics.py')
material_src=Path(__file__).with_name('optical-physical-materials.py')
lib={'__name__':'studio'};exec(compile(studio.read_text(),str(studio),'exec'),lib)
spec=importlib.util.spec_from_file_location('physical',material_src)
physical=importlib.util.module_from_spec(spec);spec.loader.exec_module(physical)
s=lib['sc'];cam=lib['camera'];mat=lib['mat'];plate=lib['plate'];circle=lib['circle'];ring=lib['ring']
root=bpy.data.objects.new('OI3 financial '+target,None);s.collection.objects.link(root);lib['pivot']=root
glass=physical.improve(mat('Crystal base',(.94,.98,1),.032,0,1,.08,1.49),'crystal')
metal=physical.improve(mat('Aluminium base',(.65,.71,.79),.31,.96,0,.12),'aluminium')
paper=mat('Ivory paper',(.93,.915,.88),.74,0,0,.03)
ink=mat('Document marks',(.012,.036,.082),.48,0,0,.03)
cobalt=mat('Sapphire ceramic',(.025,.075,.22),.24,.14,0,.20)
blue=mat('Blue enamel',(.06,.27,.68),.18,.08,0,.23)
pale=mat('Ice enamel',(.40,.67,.91),.22,.04,0,.18)
accent=mat('Verification enamel',(.20,.42,.055),.29,0,0,.10)
def slab(x,y,z,w,h,d,m,r=.15,b=.06):
    return plate(x,y,z,w,h,d,min(r,w*.43,h*.43),m,min(b,d*.40,w*.15,h*.15))
def line(x,y,z,w,m=ink,h=.045):
    return slab(x,y,z,w,h,.018,m,.008,.005)
def group(name,x=0,y=0,z=0,a=0):
    g=bpy.data.objects.new(name,None);s.collection.objects.link(g);g.parent=root;g.location=(x,y,z);g.rotation_euler.z=math.radians(a);lib['pivot']=g;return g
def end():lib['pivot']=root
def sheet(name,x,y,z,w,h,a=0,rows=4):
    g=group(name,x,y,z,a)
    slab(0,0,0,w,h,.13,paper,.12,.038)
    line(-w*.12,h*.31,.078,w*.50,ink,.075)
    for i in range(rows):
        yy=h*.12-i*h*.14
        line(-w*.13,yy,.078,w*(.48-.04*(i%3)),ink if i==0 else pale,.043)
        line(w*.28,yy,.078,w*.18,blue,.043)
    end();return g
def bridge(x1,y1,x2,y2,z,m,width=.09):
    d=math.hypot(x2-x1,y2-y1)
    o=slab((x1+x2)/2,(y1+y2)/2,z,d,width,.065,m,.025,.022)
    o.rotation_euler.z=math.atan2(y2-y1,x2-x1)
    return o
def frame(x,y,z,w,h):
    for xx in (x-w/2,x+w/2):slab(xx,y,z,.105,h,.16,glass,.045,.04)
    for yy in (y-h/2,y+h/2):slab(x,yy,z,w-.11,.105,.16,glass,.045,.04)
def glyph(z,scale=1):
    pts=[(-.24,.015),(-.19,.065),(-.055,-.075),(.17,.18),(.22,.135),(-.055,-.19)]
    if sum(x*y2-x2*y for (x,y),(x2,y2) in zip(pts,pts[1:]+pts[:1]))<0:pts.reverse()
    n=len(pts);mesh=bpy.data.meshes.new('Verification glyph solid')
    mesh.from_pydata([(x*scale,y*scale,z+dz) for dz in (-.017,.017) for x,y in pts],[],
      [tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
    mesh.update();o=bpy.data.objects.new('Verification glyph solid',mesh);s.collection.objects.link(o);lib['finish'](o,paper,.006)
    for mod in o.modifiers:
        if mod.type=='BEVEL':mod.use_clamp_overlap=True
def seal(x,y,z,r=.38):
    group('Verification',x,y,z)
    circle(0,0,0,r,.16,.045,metal);circle(0,0,.115,r*.86,.10,.035,cobalt);ring(.18,r*.91,.022,glass);glyph(.18,r/.38)
    end()
def documents():
    # Three source types feed the same optical reconciliation plane.
    sheet('Source act',-2.27,.25,-.28,1.60,1.90,-10)
    sheet('Source statement',-1.77,.16,-.05,1.55,1.84,7)
    sheet('Source receipt',-1.42,-.57,.14,.67,1.15,-7,3)
    bridge(-.72,.05,.18,.05,-.13,metal,.15)
    group('Reconciliation prism',-.08,.05,.10)
    slab(0,0,0,.78,1.62,.28,cobalt,.17,.08)
    slab(0,0,.20,.72,1.48,.24,glass,.16,.08)
    for yy in (-.42,0,.42):slab(0,yy,.34,.43,.075,.04,blue,.025,.01)
    end()
    group('Structured report',1.45,.07,-.04,5)
    slab(0,0,0,2.38,1.98,.24,cobalt,.20,.085)
    slab(0,0,.17,2.22,1.83,.13,paper,.16,.04)
    line(-.30,.60,.25,1.21,ink,.074)
    for i in range(3):
        yy=.22-i*.43;line(-.43,yy,.25,.83,ink);line(.57,yy,.25,.49,blue,.054)
    frame(0,0,.27,2.17,1.77);end()
    seal(2.26,-.77,.19,.36)
def cashflow():
    # Abstract calendar/flow instrument, no numerical financial claims.
    group('Calendar plane',-.73,.13,-.19,-5)
    slab(0,0,0,2.45,2.72,.27,cobalt,.22,.11)
    slab(0,0,.20,2.25,2.52,.13,paper,.15,.046)
    slab(0,.94,.29,2.10,.36,.13,blue,.10,.045)
    for row in range(4):
        for col in range(4):
            slab(-.78+col*.52,.49-row*.45,.275,.36,.29,.052,pale if (row+col)%3 else blue,.055,.014)
    end()
    group('Flow aperture',1.02,-.05,.10,5)
    slab(0,0,0,1.36,2.36,.24,cobalt,.20,.09)
    slab(0,0,.19,1.19,2.20,.12,glass,.16,.045)
    for i in range(3):
        y=.63-i*.59
        slab(-.22,y,.27,.40,.22,.13,pale,.075,.045)
        slab(.24,y,.27,.40,.22,.13,blue,.075,.045)
    slab(0,0,.35,.085,1.93,.11,metal,.025,.023)
    end()
    seal(1.34,-1.03,.19,.33)
def lens():
    # Empty optical aperture: no disk/plane may obscure the analytical text.
    ring(-.04,1.033,.048,metal)
    ring(.045,1.024,.039,glass)
    ring(.090,1.063,.014,blue)
    ring(-.075,1.064,.014,metal)
def route():
    # Exactly five neutral nodes, decorative rather than a second progress UI.
    coords=[(-2.20,.35),(-1.10,.35),(0,0),(1.10,-.35),(2.20,-.35)]
    for (x,y),(xx,yy) in zip(coords,coords[1:]):bridge(x,y,xx,yy,-.10,metal,.13)
    for i,(x,y) in enumerate(coords):
        group('Route node '+str(i+1),x,y,0)
        circle(0,0,0,.37,.20,.065,cobalt)
        circle(0,0,.15,.30,.13,.045,pale)
        ring(.23,.30,.032,glass)
        circle(0,0,.235,.115,.07,.025,blue)
        end()
def finale():
    # One larger, elevated report; supporting sheets are restrained, no slab wall.
    sheet('Supporting register',-.98,.38,-.50,2.72,2.93,-13,4)
    sheet('Supporting evidence',-.66,.24,-.26,2.70,2.98,7,4)
    group('Final report',.51,.03,.20,2)
    slab(0,0,0,2.98,3.16,.27,cobalt,.24,.11)
    slab(0,0,.20,2.79,2.97,.14,paper,.18,.052)
    line(-.39,1.01,.285,1.49,ink,.10)
    for j in range(3):
        yy=.54-j*.44
        line(-.54,yy,.285,1.02,ink,.052)
        line(.75,yy,.285,.62,blue,.055)
    # Abstract verified output mark, not a financial graph or fictional amount.
    slab(0,-.96,.29,2.31,.32,.11,pale,.08,.035)
    frame(0,0,.30,2.75,2.91)
    end()
    seal(1.81,-.96,.54,.56)
{'documents':documents,'cashflow':cashflow,'lens':lens,'route':route,'finale':finale}[target]()
if target!='lens':
    angles={'documents':(-30,-9,-5),'cashflow':(-33,-12,-8),'route':(-20,-8,-3),'finale':(-35,-15,-12)}
    x,y,z=map(math.radians,angles[target]);root.rotation_euler=(Matrix.Rotation(z,3,'Z')@Matrix.Rotation(x,3,'X')@Matrix.Rotation(y,3,'Y')).to_euler()
w,h,budget=specs[target]
s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
s.render.film_transparent=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='8'
s.cycles.samples=160;s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.015
s.cycles.max_bounces=14;s.cycles.transmission_bounces=10
def points():
    bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();p=[]
    for o in root.children_recursive:
        if o.type not in {'MESH','CURVE'}:continue
        ev=o.evaluated_get(deps);me=ev.to_mesh();p.extend(ev.matrix_world@v.co for v in me.vertices);ev.to_mesh_clear()
    assert p
    return p
p=points();lo=[min(v[i] for v in p) for i in range(2)];hi=[max(v[i] for v in p) for i in range(2)]
root.location.x=-(hi[0]+lo[0])/2;root.location.y=-(hi[1]+lo[1])/2
# Orthographic width for these landscape/square outputs, then validate actual projection.
cam.data.ortho_scale=max(hi[0]-lo[0],(hi[1]-lo[1])*w/h)*1.24
p=[world_to_camera_view(s,cam,v) for v in points()]
bounds=[min(v.x for v in p),min(v.y for v in p),max(v.x for v in p),max(v.y for v in p)]
margin=min(bounds[0],bounds[1],1-bounds[2],1-bounds[3]);assert margin>=.08,(target,bounds)
s.render.filepath=str(out/'scene.png')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'scene.blend'));bpy.ops.render.render(write_still=True)
(out/'settings.json').write_text(json.dumps({'target':target,'native_dimensions':[w,h],'webp_budget_proposed':budget,'samples':160,'blender':bpy.app.version_string,'engine':s.render.engine,'bounds':bounds,'min_margin':margin,'studio_sha256':hashlib.sha256(studio.read_bytes()).hexdigest(),'material_sha256':hashlib.sha256(material_src.read_bytes()).hexdigest(),'status':'native exploratory art for V4 slots; no financial data or production acceptance'},indent=2))
