"""Optical Intelligence v3 exploratory studio; Blender 4.3.2 / Cycles.
Not production assets. Every composition uses a common studio, independent geometry
and saved native scene. Usage: RENDER_DIR=... blender -b --python-exit-code 1 -P scripts/render-optical-v3.py -- assembly
"""
import bpy, sys, os, json, math
from pathlib import Path
from mathutils import Matrix
target=sys.argv[sys.argv.index('--')+1]
sys.argv=['blender','--']
lib={'__name__':'studio'}
src=Path(__file__).with_name('render-optics.py')
exec(compile(src.read_text(),str(src),'exec'),lib)
s=lib['sc']; cam=lib['camera']; plate=lib['plate']; ring=lib['ring']; circle=lib['circle']; stroke=lib['stroke']; mat=lib['mat']
out=Path(os.environ['RENDER_DIR']);out.mkdir(parents=True,exist_ok=True)
root=bpy.data.objects.new('OI3 '+target,None);s.collection.objects.link(root);lib['pivot']=root
# Material revisions from review: lighter neutral glass, less tinted ceramic, readable opaque print.
glass=mat('OI3 Optical crystal',(.94,.98,1),.027,0,1,.08,1.49)
satin=mat('OI3 Satin',(.86,.93,.98),.17,0,.83,.10,1.46)
paper=mat('OI3 Ivory',(.91,.89,.84),.68,0,0,.03)
ink=mat('OI3 Print',(.012,.036,.082),.48,0,0,.03)
steel=mat('OI3 Brushed aluminium',(.65,.71,.79),.29,.94,0,.12)
cobalt=mat('OI3 Sapphire ceramic',(.025,.075,.22),.24,.14,0,.20)
blue=mat('OI3 Blue enamel',(.06,.27,.68),.18,.08,0,.23)
pale=mat('OI3 Ice enamel',(.40,.67,.91),.22,.04,0,.18)
accent=mat('OI3 Status green',(.20,.42,.055),.29,0,0,.10)
def slab(x,y,z,w,h,d,m,r=.15,b=.06):
    return plate(x,y,z,w,h,d,min(r,w*.45,h*.45),m,min(b,d*.43,w*.2,h*.2))
def line(x,y,z,w,m=ink,h=.06):
    return slab(x,y,z,w,h,.018,m,.009,.006)
def group(name,x,y,z,angle=0):
    g=bpy.data.objects.new(name,None);s.collection.objects.link(g);g.parent=root
    g.location=(x,y,z);g.rotation_euler.z=math.radians(angle);lib['pivot']=g
    return g
def endgroup():lib['pivot']=root
def sheet(x,y,z,angle=0,w=2.2,h=2.9):
    group('Document',x,y,z,angle)
    slab(0,0,0,w,h,.12,paper,.12,.045)
    for i in range(6):
        width=w*(.54 if i==0 else .69-.05*(i%3))
        line(-w*.36+width/2,h*.34-i*h*.12,.07,width,ink,.09 if i==0 else .045)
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
    # A horizontal optical desk: staggered source documents at left, a physical
    # sapphire report spine and sculptural columns at right. No full-size glass
    # overlay obscures the chart, and the final seal is a separate focal object.
    base(5.8,3.55,-.84)
    group('Ledger stack',-.92,.28,-.35,-8)
    slab(0,0,0,3.46,2.50,.24,cobalt,.20,.10)
    slab(.02,.04,.16,3.37,2.42,.12,glass,.18,.045)
    slab(.04,.08,.28,3.26,2.32,.16,paper,.16,.07)
    for i,w in enumerate([1.54,1.12,1.36,1.02]):
        line(-.72,.60-i*.39,.38,w,ink,.075 if i==0 else .045)
    slab(-.97,-.80,.39,.93,.12,.065,blue,.05,.024)
    endgroup()
    sheet(-1.07,.67,.16,8,2.28,2.65)
    group('Report spine',.72,-.16,.22,0)
    slab(0,0,0,3.24,2.38,.26,cobalt,.22,.105)
    slab(0,0,.19,3.10,2.24,.15,paper,.18,.065)
    line(-.70,.77,.30,1.32,ink,.085)
    for i,w in enumerate([2.31,2.31]):
        line(0,-.55+i*.35,.285,w,pale,.023)
    # Freestanding beveled blocks give the finance graph real z-axis depth.
    for i,depth in enumerate([.33,.68,1.13,1.70]):
        slab(-.98+i*.61,-.19,.31+depth/2,.44,.68,depth,[pale,blue,blue,cobalt][i],.10,.10)
        slab(-.98+i*.61,-.19,.32+depth,.37,.59,.045,glass,.075,.019)
    endgroup()
    group('Verification seal',1.73,-.84,1.02,0)
    circle(0,0,0,.62,.22,.09,steel)
    circle(0,0,.15,.54,.19,.075,blue)
    ring(.28,.58,.047,glass)
    stroke([(-.24,.01,.27),(-.07,-.15,.27),(.26,.22,.27)],.065,paper)
    endgroup()
def accounting():
    base()
    sheet(-1.05,.44,-.10,-8)
    sheet(-.65,.43,.20,3)
    slab(-.98,-.84,.56,2.8,1.12,.36,glass,.18,.12)
    slab(1.17,-.05,.38,1.82,2.85,.35,cobalt,.22,.12)
    slab(1.17,.77,.61,1.43,.57,.13,pale,.10,.045)
    grid(.65,.12,.65,3,3,.52,.52)
def hr():
    base()
    for i,(x,y) in enumerate([(-1.25,.25),(.05,.45),(1.2,-.20)]):
        z=-.05+i*.30
        slab(x,y,z,1.78,2.65,.22,paper,.19,.075)
        circle(x,y+.58,z+.15,.29,.12,.04,pale)
        slab(x,y+.06,z+.15,.75,.30,.10,blue,.12,.04)
        for k in range(2):line(x,y-.47-k*.27,z+.14,1.06,ink,.045)
    check(1.55,-.92,.79,.85)
def management():
    base()
    report(-.67,.08,.08,3.1,2.65)
    slab(1.44,.15,.38,1.48,2.72,.22,paper,.14,.08)
    for i,w in enumerate([.76,.94,.55,.88]):
        line(1.44,.87-i*.46,.51,w,blue,.15)
    frame(1.44,.15,.63,1.40,2.62)
def restore():
    base()
    for i,(x,y,a) in enumerate([(-1.35,.46,-17),(-.70,.22,10),(.10,.01,-5)]):
        sheet(x,y,-.15+i*.30,a,1.9,2.7)
    slab(1.15,-.12,.84,2.04,2.79,.32,satin,.18,.11)
    check(1.15,-.10,1.12,1.5)
def registration():
    base()
    sheet(-.56,.10,-.04,-6,2.6,3.25)
    circle(1.25,-.68,.22,.77,.32,.11,steel)
    circle(1.25,-.68,.48,.69,.20,.075,cobalt)
    circle(1.25,-.68,.85,.27,.56,.09,cobalt)
    circle(1.25,-.68,1.24,.60,.28,.12,blue)
    check(-.60,-.81,.20,.72)
def documents():
    base()
    for i in range(3):sheet(-1.48+i*.34,.40,-.22+i*.28,(-13+i*5),1.78,2.65)
    report(1.0,-.12,.52,2.55,2.35)
def cashflow():
    base()
    slab(0,0,.06,4.5,3.05,.26,paper,.19,.10)
    for k in range(4):line(0,1.0-k*.58,.205,3.9,pale,.034)
    for i in range(5):
        h=[.58,1.0,.73,1.35,1.13][i]
        slab(-1.6+i*.79,-.86+h/2,.35,.27,h,.23,blue,.055,.05)
        h2=[.35,.58,.88,.62,.75][i]
        slab(-1.26+i*.79,-.86+h2/2,.35,.22,h2,.23,accent,.05,.045)
    frame(0,0,.59,4.4,2.95)
def risk():
    base()
    for i,(x,y) in enumerate([(-1.2,.7),(1.2,.7),(-1.2,-.75),(1.2,-.75)]):
        slab(x,y,.10,2.04,1.16,.22,paper,.16,.075)
        circle(x-.58,y,.27,.20,.10,.035,accent if i!=2 else blue)
        line(x+.22,y+.18,.24,.89,ink,.065)
        line(x+.19,y-.14,.24,.68,pale,.065)
def calendar():
    base()
    slab(0,0,.10,4.3,3.15,.25,paper,.19,.09)
    slab(0,1.12,.26,4.05,.52,.16,cobalt,.12,.06)
    grid(-1.65,.55,.29,7,4,.55,.45)
    check(1.65,-.79,.55,.63)
def planning():
    base()
    slab(-1.12,0,.10,2.03,2.80,.24,paper,.17,.08)
    slab(1.12,0,.10,2.03,2.80,.24,paper,.17,.08)
    bars(-1.79,-.94,.34,[.43,.76,1.07],.57)
    bars(.45,-.94,.34,[.65,1.12,1.62],.57)
    line(-1.12,1.02,.24,1.20);line(1.12,1.02,.24,1.20)
    frame(-1.12,0,.58,1.94,2.71);frame(1.12,0,.58,1.94,2.71)
def transparency():
    base()
    sheet(-1.0,.13,-.04,-6,2.4,3.05)
    report(1.0,.03,.35,2.55,2.6)
    # A true clear lens over a deliberately isolated paper structure.
    ring(.57,.72,.08,steel).location=(-1.0,.35,.57)
    circle(-1.0,.35,.68,.65,.16,.065,glass)
def route():
    base(5.65,3.85)
    coords=[(-1.8,.72),(-.9,.72),(0,.05),(.9,-.60),(1.8,-.60)]
    stroke([(x,y,.04) for x,y in coords],.065,steel)
    for i,(x,y) in enumerate(coords):
        circle(x,y,.10,.34,.18,.065,blue if i<4 else accent)
        circle(x,y,.21,.23,.09,.032,paper)
        if i<4:line(x,y,.27,.25,blue,.055)
        else:check(x,y,.32,.50)
def result():
    base()
    report(-.40,.05,.10,3.8,2.95)
    slab(1.38,-.88,.85,1.30,1.14,.28,cobalt,.18,.10)
    check(1.38,-.88,1.04,1.25)
scenes={k:v for k,v in [('assembly',assembly),('accounting',accounting),('hr',hr),('management',management),('restore',restore),('registration',registration),('documents',documents),('cashflow',cashflow),('risk',risk),('calendar',calendar),('planning',planning),('transparency',transparency),('route',route),('result',result)]}
assert target == 'assembly', 'This iteration is an isolated hero study'
scenes[target]()
x,y,z=map(math.radians,(39,-24,-17))
root.rotation_euler=(Matrix.Rotation(z,3,'Z')@Matrix.Rotation(x,3,'X')@Matrix.Rotation(y,3,'Y')).to_euler()
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get();points=[]
for obj in root.children_recursive:
    if obj.type not in {'MESH','CURVE'}:continue
    ev=obj.evaluated_get(deps);mesh=ev.to_mesh()
    points.extend(ev.matrix_world @ v.co for v in mesh.vertices)
    ev.to_mesh_clear()
lo=[min(p[i] for p in points) for i in range(3)];hi=[max(p[i] for p in points) for i in range(3)]
root.location.x=-(hi[0]+lo[0])/2;root.location.y=-(hi[1]+lo[1])/2
cam.data.ortho_scale=max(hi[0]-lo[0],hi[1]-lo[1])*1.17
s.render.resolution_x=s.render.resolution_y=1600
s.render.resolution_percentage=100;s.render.film_transparent=True
s.cycles.samples=192;s.cycles.use_denoising=True;s.cycles.adaptive_threshold=.015
s.cycles.max_bounces=14;s.cycles.transmission_bounces=10
s.render.filepath=str(out/'scene.png')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'scene.blend'))
bpy.ops.render.render(write_still=True)
(out/'settings.json').write_text(json.dumps({'target':target,'blender':bpy.app.version_string,'engine':s.render.engine,'samples_max':192,'resolution':[1600,1600],'status':'exploratory still, not final motion or production acceptance; abstract marks, no real financial data'},indent=2))
