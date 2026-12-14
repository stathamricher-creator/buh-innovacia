"""Five independent service motion pilots, native Blender 4.3.2.
36-frame/24fps authored sequences; render only frames 1/18/36 for visual gate.
Full native render only after composition review. All-frame camera preflight.
"""
import bpy,sys,os,json,math,hashlib
from pathlib import Path
from mathutils import Matrix,Vector
from bpy_extras.object_utils import world_to_camera_view
target=sys.argv[sys.argv.index('--')+1]
assert target in ('accounting','hr','management','restore','registration')
sys.argv=['blender','--']
lib={'__name__':'studio'}
src=Path(__file__).with_name('render-optics.py')
exec(compile(src.read_text(),str(src),'exec'),lib)
s=lib['sc'];cam=lib['camera'];plate=lib['plate'];circle=lib['circle'];ring=lib['ring'];mat=lib['mat']
out=Path(os.environ['RENDER_DIR']);out.mkdir(parents=True,exist_ok=True)
root=bpy.data.objects.new('OI3 service '+target,None);s.collection.objects.link(root);lib['pivot']=root
glass=mat('OI3 crystal',(.94,.98,1),.032,0,1,.08,1.49)
satin=mat('OI3 satin',(.92,.96,.99),.27,0,.84,.08,1.46)
paper=mat('OI3 paper',(.93,.915,.88),.74,0,0,.03)
ink=mat('OI3 ink',(.012,.036,.082),.48,0,0,.03)
metal=mat('OI3 metal',(.65,.71,.79),.31,.96,0,.12)
cobalt=mat('OI3 cobalt',(.025,.075,.22),.24,.14,0,.20)
blue=mat('OI3 blue',(.06,.27,.68),.18,.08,0,.23)
pale=mat('OI3 ice',(.40,.67,.91),.22,.04,0,.18)
green=mat('OI3 status',(.20,.42,.055),.29,0,0,.10)
def slab(x,y,z,w,h,d,m,r=.15,b=.06):
    return plate(x,y,z,w,h,d,min(r,w*.45,h*.45),m,min(b,d*.43,w*.2,h*.2))
def line(x,y,z,w,m=ink,h=.06):
    return slab(x,y,z,w,h,.018,m,.009,.006)
def group(name,x=0,y=0,z=0,angle=0):
    g=bpy.data.objects.new(name,None);s.collection.objects.link(g);g.parent=root
    g.location=(x,y,z);g.rotation_euler.z=math.radians(angle);lib['pivot']=g;return g
def end():lib['pivot']=root
def chassis(w=5.1,h=3.9):
    slab(0,0,-.82,w,h,.36,cobalt,.35,.15)
    slab(0,0,-.61,w-.12,h-.12,.065,metal,.31,.024)
def doc(g,w=1.8,h=2.5):
    slab(0,0,0,w,h,.16,paper,.12,.045)
    for i in range(5):line(-.15,h*.32-i*h*.14,.09,w*(.52-.04*(i%3)),ink,.07 if i==0 else .045)
def solid_check(z,r=.4):
    # Closed polygon, not an open swept curve.
    pts=[(-.24,.015),(-.19,.065),(-.055,-.075),(.17,.18),(.22,.135),(-.055,-.19)]
    if sum(x*y2-x2*y for (x,y),(x2,y2) in zip(pts,pts[1:]+pts[:1]))<0:pts.reverse()
    m=len(pts);mesh=bpy.data.meshes.new('solid check')
    mesh.from_pydata([(x*r/.4,y*r/.4,z+dz) for dz in (-.016,.016) for x,y in pts],[],
        [tuple(reversed(range(m))),tuple(range(m,2*m))]+[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)])
    mesh.update();o=bpy.data.objects.new('solid check',mesh);s.collection.objects.link(o);lib['finish'](o,paper,.006)
    for mod in o.modifiers:
        if mod.type=='BEVEL':mod.use_clamp_overlap=True
def seal(x,y,z,r=.40):
    g=group('Verification',x,y,z)
    circle(0,0,0,r,.20,.06,metal);circle(0,0,.14,r*.85,.15,.05,cobalt)
    ring(.23,r*.91,.025,glass);solid_check(.234,r)
    end();return g
def move(g,start,end_frame,offset=(0,0,0),angle=0,scale=(1,1,1)):
    final=g.location.copy(); rot=g.rotation_euler.copy()
    for f,loc,a,sc in [(1,final+Vector(offset),rot.z+math.radians(angle),scale),(start,final+Vector(offset),rot.z+math.radians(angle),scale),(end_frame,final,rot.z,(1,1,1)),(36,final,rot.z,(1,1,1))]:
        g.location=loc;g.rotation_euler.z=a;g.scale=sc
        for key in ('location','rotation_euler','scale'):g.keyframe_insert(data_path=key,frame=f)
    if g.animation_data and g.animation_data.action:
        for fc in g.animation_data.action.fcurves:
            for k in fc.keyframe_points:k.interpolation='BEZIER';k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
def accounting():
    chassis(5.15,3.8)
    # Distinct folder silhouette: an actual translucent, tabbed cover.
    folder=group('Optical folder',-1.10,.35,-.52,-8)
    slab(0,0,0,2.38,2.86,.18,cobalt,.18,.07)
    slab(-.61,1.36,.015,1.10,.35,.19,cobalt,.12,.07)
    slab(0,-.96,.14,2.25,.78,.18,glass,.15,.06)
    end()
    for i in range(2):
        g=group('Source document '+str(i),-1.10+i*.18,.36,-.31+i*.25,-8+i*5);doc(g,1.82,2.58);end()
        move(g,3+i*5,17+i*4,(-.22-i*.15,.22,.35),-6+i*3)
    g=group('Ledger register',1.14,-.07,-.15)
    slab(0,0,0,1.90,2.8,.30,cobalt,.22,.10)
    slab(0,0,.20,1.72,2.62,.12,paper,.17,.045)
    line(0,.84,.27,1.16,ink,.08)
    for row in range(3):
        for col in range(3):slab(-.51+col*.51,.32-row*.48,.30,.39,.33,.10,blue if col==2 else pale,.065,.035)
    end();move(g,10,26,(.24,0,.25),5)
    move(seal(-1.38,-1.23,-.42),23,32,(0,-.14,.28),-12)
def hr():
    chassis(5.3,3.8)
    for i,(x,y) in enumerate([(-1.51,.18),(-.12,.39),(1.24,.16)]):
        g=group('Personnel card '+str(i),x,y,-.32+i*.17,-7+i*7)
        slab(0,0,0,1.60,2.50,.22,paper,.17,.075)
        circle(0,.57,.15,.29,.12,.04,pale)
        slab(0,.06,.15,.80,.27,.10,blue,.12,.04)
        for k in range(2):line(0,-.45-k*.27,.14,1.06,ink,.045)
        end();move(g,3+i*5,18+i*5,((i-1)*.23,.20,.30),-8+i*8)
    move(seal(1.7,-1.32,-.44),24,32,(0,-.15,.28),8)
def management():
    chassis(5.2,3.8)
    g=group('Analysis plane',-.08,.09,-.30)
    slab(0,0,0,4.38,2.75,.28,cobalt,.23,.10)
    slab(0,0,.19,4.17,2.56,.12,paper,.16,.045)
    for yy in (-.75,-.34,.08):line(0,yy,.26,3.65,pale,.023)
    line(-.75,.87,.26,1.85,ink,.076);end()
    # Distinct paired plan/fact series, separated by material and depth.
    # Illustrative abstract values, not actual financial figures.
    for i,(plan,fact) in enumerate(((.30,.42),(.66,.80),(1.05,.91),(1.40,1.66))):
        for j,h in enumerate((plan,fact)):
            g=group(('Plan ' if j==0 else 'Actual ')+str(i),-1.42+i*.90+j*.32,-.05-j*.23,.19)
            slab(0,0,h/2,.25,.43,h,pale if j==0 else cobalt,.065,.045)
            slab(0,0,h+.022,.21,.37,.045,glass,.05,.018);end()
            move(g,4+i*4+j*2,17+i*4+j*2,scale=(1,1,.18))
def restore():
    chassis(5.3,3.9)
    # Separate before and after planes. The large circular reconciliation
    # loupe makes this recognizably restoration rather than a second calculator.
    # Keep both ends of the transformation visible.
    for i in range(3):
        g=group('Unsorted '+str(i),-1.35+.13*i,.33-.08*i,-.37+.16*i,(-15,8,-4)[i])
        doc(g,1.65,2.35);end();move(g,3+3*i,17+3*i,(-.13,.14,.24),(-9,6,-5)[i])
    g=group('Restored ledger',1.16,.22,-.27)
    slab(0,0,0,2.18,2.67,.24,cobalt,.22,.09)
    slab(0,0,.18,2.02,2.50,.12,paper,.16,.045)
    for i in range(4):
        slab(0,.75-i*.42,.27,1.65,.26,.075,pale if i<3 else blue,.07,.025)
        line(-.20,.75-i*.42,.318,.91,ink,.041)
    end();move(g,11,26,(.28,.05,.22),5)
    loupe=group('Reconciliation lens',.84,-.58,.22,-27)
    ring(0,.61,.09,metal);circle(0,0,.005,.54,.11,.045,glass)
    slab(.02,-.88,-.015,.19,.63,.17,cobalt,.09,.06)
    end();move(loupe,15,30,(-.65,.60,.34),-14)
    move(seal(1.80,-1.25,-.40),24,33,(0,-.18,.30),10)
def registration():
    chassis()
    g=group('Registration application',-.92,.21,-.33,-7);doc(g,2.45,3.0)
    # Abstract signature flourish: not a real legal signature.
    for x,y,a in [(-.48,-1.04,18),(-.19,-1.04,-22),(.08,-1.01,12)]:
        q=slab(x,y,.10,.39,.042,.026,blue,.018,.009);q.rotation_euler.z=math.radians(a)
    end()
    move(g,3,17,(-.25,.10,.27),-7)
    g=group('Stamp handle',1.20,.45,-.30)
    circle(0,0,0,.63,.24,.08,metal);circle(0,0,.20,.56,.18,.065,cobalt)
    circle(0,0,.55,.25,.60,.075,cobalt);circle(0,0,.92,.48,.27,.09,blue)
    end();move(g,10,25,(0,0,.85),7)
    move(seal(.90,-1.25,-.40),22,33,(0,-.12,.27),-10)
scenes={'accounting':accounting,'hr':hr,'management':management,'restore':restore,'registration':registration}
scenes[target]()
x,y,z=map(math.radians,(-39,-11,-7))
root.rotation_euler=(Matrix.Rotation(z,3,'Z')@Matrix.Rotation(x,3,'X')@Matrix.Rotation(y,3,'Y')).to_euler()
s.frame_start=1;s.frame_end=36;s.render.fps=24
s.render.resolution_x=s.render.resolution_y=896;s.render.resolution_percentage=100
s.render.film_transparent=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
s.cycles.samples=96;s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.02;s.cycles.max_bounces=14;s.cycles.transmission_bounces=10
def points(frame):
    s.frame_set(frame);bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();p=[]
    for o in root.children_recursive:
        if o.type not in {'MESH','CURVE'}:continue
        ev=o.evaluated_get(deps);me=ev.to_mesh();p.extend(ev.matrix_world@v.co for v in me.vertices);ev.to_mesh_clear()
    assert p
    return p
# One fixed center and scale from all 36 evaluated frame bounds.
lo=[float('inf')]*2;hi=[float('-inf')]*2
for f in range(1,37):
    p=points(f)
    for i in range(2):lo[i]=min(lo[i],min(v[i] for v in p));hi[i]=max(hi[i],max(v[i] for v in p))
root.location.x=-(hi[0]+lo[0])/2;root.location.y=-(hi[1]+lo[1])/2
cam.data.ortho_scale=max(hi[i]-lo[i] for i in range(2))*1.22
bounds=[]
for f in range(1,37):
    q=[world_to_camera_view(s,cam,v) for v in points(f)]
    b=[min(v.x for v in q),min(v.y for v in q),max(v.x for v in q),max(v.y for v in q)]
    margin=min(b[0],b[1],1-b[2],1-b[3]);assert margin>=.075,(f,b)
    bounds.append({'frame':f,'bounds':b,'margin':margin})
s.frame_set(36);bpy.ops.wm.save_as_mainfile(filepath=str(out/'scene.blend'))
for f in (1,18,36):
    s.frame_set(f);s.render.filepath=str(out/f'frame-{f:03}.png');bpy.ops.render.render(write_still=True)
(out/'settings.json').write_text(json.dumps({'target':target,'fps':24,'frames':36,'rendered':[1,18,36],'resolution':[896,896],'samples':96,'bounds':bounds,'min_margin':min(b['margin'] for b in bounds),'studio_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'status':'native motion pilot, not full sequence or visual approval'},indent=2))
