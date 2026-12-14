"""Native Blender geometry/material audit. Run on authenticated saved scenes.
Read-only; reports intentional contacts separately from unresolved overlaps.
No claim of physical validity from names or metadata alone.
"""
import bpy,bmesh,json,os,math,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
scene=bpy.context.scene
out=Path(os.environ['AUDIT_REPORT'])
deps=bpy.context.evaluated_depsgraph_get()
roots=[o for o in scene.objects if o.type=='EMPTY' and o.name.startswith('OI3 ')]
assert len(roots)==1,[r.name for r in roots]
root=roots[0]
materials={};objects=[];trees=[];issues=[];pts=[]
def finite(values):return all(math.isfinite(float(x)) for x in values)
for o in root.children_recursive:
    if o.type not in {'MESH','CURVE'}:continue
    ev=o.evaluated_get(deps);mesh=ev.to_mesh()
    if mesh is None:
        issues.append([o.name,'missing evaluated geometry']);continue
    try:
        vs=[ev.matrix_world@v.co for v in mesh.vertices]
        fs=[tuple(p.vertices) for p in mesh.polygons]
        if not vs or not fs or not all(finite(v) for v in vs):
            issues.append([o.name,'empty or nonfinite mesh']);continue
        lo=[min(v[i] for v in vs) for i in range(3)]
        hi=[max(v[i] for v in vs) for i in range(3)]
        pts.extend(vs)
        bm=bmesh.new();bm.from_mesh(mesh)
        bm.normal_update()
        boundary=sum(e.is_boundary for e in bm.edges)
        nonmanifold=sum(not e.is_manifold for e in bm.edges)
        degenerate=sum(f.calc_area()<1e-10 for f in bm.faces)
        volume=bm.calc_volume(signed=True) if not nonmanifold else None
        bm.free()
        if degenerate or nonmanifold or (volume is not None and volume<=0):
            issues.append([o.name,{'nonmanifold':nonmanifold,'boundary':boundary,'degenerate_faces':degenerate,'signed_volume':volume}])
        if min(o.scale)<=0:issues.append([o.name,'nonpositive object scale'])
        names=[]
        for m in o.data.materials:
            if not m:continue
            names.append(m.name)
            if m.name in materials:continue
            p=m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None
            params={}
            if p:
                for k in ('Base Color','Roughness','Metallic','Transmission Weight','Coat Weight','IOR','Anisotropic IOR Level'):
                    if k not in p.inputs:continue
                    value=p.inputs[k].default_value
                    params[k]={'value':float(value) if isinstance(value,(int,float)) else list(value),'linked':p.inputs[k].is_linked}
            materials[m.name]={'principled':params,'nodes':[n.bl_idname for n in m.node_tree.nodes] if m.use_nodes else []}
        group=o
        while group.parent and group.parent!=root:group=group.parent
        record={'name':o.name,'group':group.name,'type':o.type,'vertices':len(vs),'faces':len(fs),'bounds':[lo,hi],'scale':list(o.scale),'materials':names,'smooth_faces':sum(p.use_smooth for p in mesh.polygons),'modifiers':[{'type':m.type,'name':m.name,**({'width':m.width,'segments':m.segments} if m.type=='BEVEL' else {})} for m in o.modifiers]}
        objects.append(record);trees.append((record,BVHTree.FromPolygons(vs,fs,all_triangles=False)))
    finally:ev.to_mesh_clear()
overlaps=[]
for i,(a,ta) in enumerate(trees):
    for b,tb in trees[i+1:]:
        if not all(min(a['bounds'][1][k],b['bounds'][1][k])-max(a['bounds'][0][k],b['bounds'][0][k])>1e-5 for k in range(3)):continue
        hits=ta.overlap(tb)
        if hits:overlaps.append({'a':a['name'],'b':b['name'],'same_group':a['group']==b['group'],'triangle_intersections':len(hits)})
assert objects and pts
cam=scene.camera
screen=[world_to_camera_view(scene,cam,v) for v in pts]
bounds=[min(v.x for v in screen),min(v.y for v in screen),max(v.x for v in screen),max(v.y for v in screen)]
lights=[{'name':o.name,'type':o.data.type,'location':list(o.location),'power':o.data.energy,'color':list(o.data.color),'size':getattr(o.data,'size',None),'size_y':getattr(o.data,'size_y',None)} for o in scene.objects if o.type=='LIGHT']
report={'source_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'root':root.name,'blender':bpy.app.version_string,'engine':scene.render.engine,'samples':scene.cycles.samples,'resolution':[scene.render.resolution_x,scene.render.resolution_y],'transparent':scene.render.film_transparent,'camera':{'type':cam.data.type,'ortho_scale':cam.data.ortho_scale,'projected_bounds':bounds,'min_depth':min(v.z for v in screen)},'color':{'transform':scene.view_settings.view_transform,'look':scene.view_settings.look,'exposure':scene.view_settings.exposure},'units':{'system':scene.unit_settings.system,'scale_length':scene.unit_settings.scale_length},'lights':lights,'materials':materials,'objects':objects,'geometry_issues':issues,'intersection_candidates':overlaps,'limitations':['BVH surface intersection candidates; no proof of absence of containment or intended contact','inspect every flagged issue visually; metadata is not material visual acceptance','no animation or production gate claimed']}
out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2),encoding='utf-8')
assert scene.render.engine=='CYCLES' and scene.render.film_transparent
assert 0<bounds[0]<bounds[2]<1 and 0<bounds[1]<bounds[3]<1
print('Audit written:',out,'objects',len(objects),'issues',len(issues),'intersections',len(overlaps))
