"""Blender 4.3 Cycles product plates, orthographic, transparent. 
RENDER_DIR=/tmp/prism blender -b -t 9 --python-exit-code 1 -P scripts/render-prism.py -- hero
Other targets: calculator, folder, growth, shield, stamp. DRAFT=1 for blocking.
"""
from pathlib import Path
import math,sys,os,bpy
from math import sin,cos,pi,radians as rad
from mathutils import Matrix
targets=sys.argv[sys.argv.index('--')+1:]
sys.argv=['blender','--']
lib={'__name__':'studio'}
src=Path(__file__).with_name('render-optics.py')
exec(compile(src.read_text(),str(src),'exec'),lib)
globals().update({k:lib[k] for k in ('sc','plate','shape','blue','sapphire','chrome','white','mat','stroke','circle','ring','clear','edge','marine','camera','out')})
draft=bool(os.getenv('DRAFT'))
sc.cycles.samples=6 if draft else int(os.getenv('SPP','52'))
sc.cycles.adaptive_threshold=.036
sc.cycles.max_bounces=7
sc.cycles.transmission_bounces=6
sc.cycles.sample_clamp_indirect=3
sc.render.resolution_percentage=100
sc.view_settings.exposure=-.87
porcelain=mat('Glacier',(.62,.79,.99),.205,.11,0,.24)
steel=mat('Titanium',(.28,.50,.84),.21,.69,0,.36)
navy=mat('Midnight',(.002,.012,.055),.21,.17,0,.17)
ink=mat('Print',(.008,.066,.23),.28,.04,0,.12)
cobalt=mat('Cobalt',[(0,(.001,.009,.15)),(.54,(.002,.068,.8)),(1,(.016,.26,1))],.13,.29,.12,.37)
citron=mat('Citron',[(0,(.185,.49,.002)),(.58,(.50,.95,.018)),(1,(.8,1,.21))],.155,.10,.03,.35)
azure=mat('Polar',[(0,(.004,.058,.61)),(.5,(.025,.34,.98)),(1,(.42,.84,1))],.135,.19,.10,.38)
blueglass=mat('Blue crystal',(.07,.38,.96),.045,.085,.73,.32)
rule=mat('Fine line',(.12,.33,.66),.34,.08,0,.14)
def begin(name,scale,dim,tilt):
    global root
    root=bpy.data.objects.new(name,None)
    sc.collection.objects.link(root)
    lib['pivot']=root
    x,y,z=map(rad,tilt)
    root.rotation_euler=(Matrix.Rotation(z,3,'Z')@Matrix.Rotation(x,3,'X')@Matrix.Rotation(y,3,'Y')).to_euler()
    camera.data.ortho_scale=scale
    retina=os.getenv('SERVICE_RETINA')=='1' and name.startswith(('acc-','hr-','management-','restore-','reg-'))
    sc.render.resolution_x=sc.render.resolution_y=400 if draft else (960 if retina else dim)
    if retina and not draft:
        sc.cycles.samples=96
        sc.cycles.use_denoising=True
        sc.cycles.adaptive_threshold=.025
        sc.view_settings.exposure=-.72
def save():
    sc.render.filepath=str(out/(root.name+'.png'))
    bpy.ops.render.render(write_still=True)
    for obj in [*root.children,root]:bpy.data.objects.remove(obj,do_unlink=True)
def tick(x,y,z,r,m):
    points=[(x+r*a,y+r*b,z) for a,b in [(-.45,.02),(-.13,-.29),(.47,.33)]]
    stroke(points,.088*r,m)
    for px,py,pz in points:circle(px,py,pz,r*.088,r*.175,r*.081,m)
def badge(z=0):
    circle(0,0,z,1,.32,.11,navy)
    circle(0,0,z+.07,1.008,.20,.075,chrome)
    circle(0,0,z+.18,.946,.21,.076,citron)
    ring(z+.275,.811,.02,white)
    tick(0,0,z+.31,1,navy)
def dash(x,y,z,w,h,m):
    plate(x,y,z,w,h,.036,min(h*.48,w*.48),m,.014)
def hero():
    def layer(n,dim=1200):begin(n,8.35,dim,(39,-26,-13))
    layer('foundation')
    plate(0,0,-.17,5.55,4.27,.52,.45,cobalt,.20)
    plate(0,0,-.10,5.565,4.28,.047,.45,chrome,.020)
    plate(0,0,.125,5.49,4.23,.17,.41,blueglass,.079)
    plate(0,0,.205,5.16,3.90,.086,.34,navy,.04)
    for i in range(3):circle(-2.01+i*.31,-1.7,.26,.087,.07,.031,citron if not i else steel)
    save()
    layer('sheet',1030)
    plate(0,0,0,5.32,4.03,.14,.33,porcelain,.058)
    plate(0,0,.082,5.29,4,.038,.31,white,.017)
    dash(-1.54,1.49,.115,1.39,.19,ink)
    for j in range(5):
        y=.93-.54*j
        dash(-1.25,y,.12,2,.073,rule)
        dash(1.7,y,.12,.93,.088,ink)
        dash(.43,y,.12,.64,.088,rule)
        dash(0,y-.22,.117,4.58,.024,porcelain)
    save()
    layer('crystal')
    plate(0,0,0,5.56,4.26,.34,.43,blueglass,.15)
    plate(0,0,.165,5.47,4.17,.155,.39,clear,.073)
    plate(0,0,.23,5.07,3.8,.12,.30,porcelain,.056)
    dash(-1.42,1.34,.31,1.35,.20,navy)
    dash(-1.7,1.01,.31,.8,.084,rule)
    for i in range(3):circle(1.53+i*.251,1.4,.33,.078,.075,.031,[rule,ink,cobalt][i])
    for j in range(4):dash(0,-1.21+j*.54,.30,4.32,.022,rule)
    for i in range(6):
        x=-1.85+i*.643
        dash(x,-1.49,.312,.27,.055,ink)
    save()
    layer('columns')
    for i,h in enumerate([.58,.97,.78,1.35,1.71,2.13]):
        x=-1.85+i*.643
        plate(x,-1.16+h*.5,.442,.442,h,.316,.125,[azure,cobalt,azure,cobalt,cobalt,citron][i],.082)
    save()
    begin('coin',2.52,560,(15,-21,9))
    badge()
    save()
if 'hero' in targets:hero()

def spin():
    begin('turn',2.52,352,(15,-21,9))
    badge()
    sc.render.use_persistent_data=True
    for i in range(32):
        t=i/31
        e=1-(1-t)**3
        pitch,yaw,roll=map(rad,(15+12*(1-e),-21+110*(1-e),9-49*(1-e)))
        root.rotation_euler=(Matrix.Rotation(roll,3,'Z')@Matrix.Rotation(pitch,3,'X')@Matrix.Rotation(yaw,3,'Y')).to_euler()
        sc.render.filepath=str(out/f'turn-{i:02}.png')
        bpy.ops.render.render(write_still=True)

def calculator():
    def layer(part):begin('acc-'+part,5.55,650,(16,-19,-12))
    layer('body')
    plate(0,0,-.17,3.55,4.32,.56,.45,cobalt,.20)
    plate(0,0,-.05,3.57,4.335,.06,.45,chrome,.026)
    plate(0,0,.12,3.51,4.28,.25,.43,blueglass,.112)
    plate(0,0,.255,3.27,4.05,.17,.32,porcelain,.068)
    plate(0,1.29,.34,2.88,1.02,.16,.22,navy,.073)
    for i,n in enumerate(['8','0','0','0','0']):
        for j,(a,b,c,d) in enumerate([(0,.28,.22,.047),(.125,.14,.045,.22),(.125,-.14,.045,.22),(0,-.28,.22,.047),(-.125,-.14,.045,.22),(-.125,.14,.045,.22),(0,0,.22,.048)]):
            if j==6 and n=='0':continue
            dash(-.72+i*.456+a,1.29+b,.43,c,d,citron)
    for i in range(4):
        for j in range(3):
            x=-1.05+i*.70;y=.30-.80*j
            if (i,j)==(3,2):continue
            m=cobalt if i==3 else white
            plate(x,y,.44,.58,.64,.27,.15,m,.082)
            if i==3:
                dash(x,y,.586,.32,.068,white)
                if j==0:dash(x,y,.586,.068,.32,white)
            else:
                face=bpy.data.curves.new('Key number','FONT')
                face.body=str(7+i-j*3)
                face.align_x='CENTER';face.align_y='CENTER'
                face.size=.405;face.extrude=.006;face.bevel_depth=.005
                glyph=bpy.data.objects.new('Key '+face.body,face)
                sc.collection.objects.link(glyph)
                glyph.location=(x,y,.577)
                lib['finish'](glyph,ink)
    save()
    layer('key')
    plate(1.05,-1.30,.46,.60,.65,.31,.16,citron,.095)
    for y in (-1.38,-1.22):dash(1.05,y,.62,.34,.06,navy)
    save()
def folder():
    def layer(part):begin('hr-'+part,6.1,640,(16,-16,8))
    layer('back')
    plate(0,-.38,-.60,4.58,3.1,.24,.31,cobalt,.1)
    plate(-1.06,1.17,-.60,2.42,.84,.23,.25,cobalt,.099)
    save()
    for j in range(2):
        layer('paper'+str(j))
        plate(0,.27,j*.26,3.8,3.55,.18,.23,porcelain if not j else white,.078)
        for k in range(3):dash(-.95,1.63-.33*k,.1+j*.26,1.24,.105,ink if not k else steel)
        circle(1.23,1.31,.11+j*.26,.318,.08,.037,azure)
        save()
    layer('front')
    plate(0,-.86,.68,4.63,2.39,.33,.32,sapphire,.145)
    plate(0,-.86,.839,4.59,2.34,.145,.32,clear,.064)
    plate(-1.25,-.28,.92,1.30,.15,.1,.07,white,.04)
    circle(1.31,-.92,.98,.616,.22,.088,chrome)
    circle(1.31,-.92,1.08,.54,.15,.06,citron)
    tick(1.31,-.92,1.17,.54,ink)
    save()
def growth():
    def layer(part):begin('management-'+part,6.4,620,(19,-22,5))
    layer('base')
    plate(.18,-1.57,-.06,5.02,1.39,.38,.35,blueglass,.16)
    plate(.18,-1.57,-.24,4.98,1.37,.17,.33,cobalt,.077)
    save()
    for i,h in enumerate([1.13,1.74,2.42,3.33]):
        layer(str(i))
        x=-1.39+i*1.058
        plate(x,-1.53+h/2,.67,.85,h,.97,.16,[azure,cobalt,sapphire,citron][i],.135)
        save()
    layer('arrow')
    shape([(-2.01,.71),(-.10,2.075),(-.52,2.17),(-.44,2.44),(.45,2.24),(.22,1.31),(-.05,1.38),(.05,1.79),(-1.82,.46)],.6,.19,.04,chrome)
    save()
def shield():
    def layer(part):begin('restore-'+part,5.86,660,(10,-20,-7))
    layer('body')
    outline=[(0,2.26),(.98,1.92),(2.0,1.71),(1.96,.28),(1.82,-.52),(1.5,-1.15),(.91,-1.73),(0,-2.27),(-.91,-1.73),(-1.5,-1.15),(-1.82,-.52),(-1.96,.28),(-2.0,1.71),(-.98,1.92)]
    for s,z,d,b,m in [(1,-.28,.52,.14,cobalt),(.99,.025,.17,.071,chrome),(.935,.21,.33,.11,blueglass),(.8,.36,.19,.084,sapphire)]:
        shape([(x*s,y*s) for x,y in outline],z,d,b,m)
    save()
    layer('check')
    shape([(-1.06,.04),(-.79,.31),(-.28,-.16),(.84,.94),(1.1,.68),(-.28,-.74)],.61,.26,.073,citron)
    save()
def stamp():
    def layer(part):begin('reg-'+part,6.45,680,(-51,16,-12))
    layer('page')
    plate(-.14,-.27,-.87,4.35,4.05,.28,.30,cobalt,.114)
    plate(-.14,-.27,-.65,4.22,3.92,.18,.24,white,.071)
    for j in range(4):dash(-1.15,1.17-j*.44,-.54,1.38,.123 if j else .24,steel if j else ink)
    save()
    layer('imprint')
    mark=ring(-.55,.77,.038,cobalt);mark.location=(.8,-1.02,-.55)
    tick(.80,-1.02,-.52,.83,cobalt)
    save()
    layer('handle')
    circle(.60,-.33,.16,1.28,.28,.088,navy)
    circle(.60,-.33,.37,1.36,.33,.128,chrome)
    circle(.60,-.33,.60,1.25,.25,.11,cobalt)
    circle(.60,-.33,.78,.70,.24,.10,citron)
    circle(.60,-.33,1.16,.45,.82,.16,navy)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=80,ring_count=48,radius=.83,location=(.60,-.33,1.92))
    knob=bpy.context.object
    bpy.ops.object.shade_smooth()
    lib['finish'](knob,cobalt)
    ring(1.37,.515,.044,chrome).location=(.60,-.33,1.37)
    save()
for name in targets:
    if name!='hero':dict(spin=spin,calculator=calculator,folder=folder,growth=growth,shield=shield,stamp=stamp)[name]()
