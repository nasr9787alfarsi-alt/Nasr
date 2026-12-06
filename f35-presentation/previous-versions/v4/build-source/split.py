import bpy, bmesh
from mathutils import Vector
PLANES=[((2.05,0,0),(1,0,0)),((-2.05,0,0),(1,0,0)),((0,-3.4,0),(0,1,0)),((0,3.9,0),(0,1,0)),((0,5.1,0),(0,1,0)),((1.7,0,0),(1,0,0)),((-1.7,0,0),(1,0,0))]
def classify(c):
    x,y,z=c.x,c.y,c.z; ax=abs(x)
    sd='L' if x<0 else 'R'
    if y>3.6 and z>0.55 and ax>0.55: return 'tail'+sd
    if y>3.9 and ax>1.7: return 'stab'+sd
    if y>5.1 and ax<1.05: return 'nozzle'
    if ax>2.05 and y>-2.6: return 'wing'+sd
    if y<-3.4: return 'nose'
    return 'body'
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath='model/f35b.glb')
    sc=bpy.context.scene
    groups={}
    for o in [o for o in sc.objects if o.type=='MESH']:
        if o.name in ('Object_4','Object_6','Object_14'):
            groups.setdefault('cockpit',[]).append(o); continue
        mw=o.matrix_world; inv=mw.inverted()
        bm=bmesh.new(); bm.from_mesh(o.data)
        for co,no in PLANES:
            p=inv@Vector(co); n=(inv.to_3x3().transposed().inverted()@Vector(no)).normalized()
            geom=bm.verts[:]+bm.edges[:]+bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=p, plane_no=n)
        bm.to_mesh(o.data); bm.free()
        for cls in ['tailL','tailR','stabL','stabR','nozzle','wingL','wingR','nose','body']:
            n=o.copy(); n.data=o.data.copy(); sc.collection.objects.link(n)
            bm=bmesh.new(); bm.from_mesh(n.data)
            kill=[f for f in bm.faces if classify(mw@f.calc_center_median())!=cls]
            bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(n.data); bm.free()
            if len(n.data.polygons): groups.setdefault(cls,[]).append(n); n.name=f'{cls}_{o.name}'
            else: bpy.data.objects.remove(n)
        bpy.data.objects.remove(o)
    return groups
