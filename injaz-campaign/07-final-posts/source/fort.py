"""Impossible Omani fort, isometric. Path runs along +y; on screen it reads left to right."""
import bpy,math,sys
import numpy as np
from mathutils import Vector
PCT,SAMP,OUT=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
def lin(h): return tuple(((c/255)/12.92 if c/255<=.04045 else ((c/255+.055)/1.055)**2.4) for c in bytes.fromhex(h))+(1,)
def pm(n,col,metal=0,rough=.7,em=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=lin(col); b.inputs["Metallic"].default_value=metal; b.inputs["Roughness"].default_value=rough
    b.inputs["Emission Color"].default_value=lin(col); b.inputs["Emission Strength"].default_value=em; return m
wall=pm("wall","F0B98D"); trim=pm("trim","FBE3C4"); dark=pm("dark","0A2C52"); sun=pm("sun","FFA615",0,.35,.55); cu=pm("cu","E08A4A",1,.25); green=pm("green","329D02",0,.35); leaf=pm("leaf","2F8F1A",0,.6); cell=pm("cell","123E75",0,.15); white=pm("white","F7F4EC",0,.4); trunk=pm("trunk","A8683C")
def fin(o,m,b=0):
    o.data.materials.append(m)
    if b: q=o.modifiers.new("b","BEVEL"); q.width=b; q.segments=4
    for p in o.data.polygons: p.use_smooth=True
    if b: w=o.modifiers.new("w","WEIGHTED_NORMAL")
    return o
def box(x0,x1,y0,y1,z0,z1,m,b=.025):
    bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)); o=bpy.context.object; o.scale=(x1-x0,y1-y0,z1-z0); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); return fin(o,m,b)
def cyl(c,r,d,m,rot=(0,0,0),b=0,v=64):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=d,location=c,rotation=rot); return fin(bpy.context.object,m,b)
def ball(c,r,m=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=64,ring_count=32,location=c); return fin(bpy.context.object,m or sun)
def curve(P,r,m):
    c=bpy.data.curves.new("c","CURVE"); c.dimensions="3D"; c.bevel_depth=r; c.bevel_resolution=4; s=c.splines.new("POLY"); s.points.add(len(P)-1)
    for i,p in enumerate(P): s.points[i].co=(*p,1)
    c.use_fill_caps=True; o=bpy.data.objects.new("c",c); S.collection.objects.link(o); c.materials.append(m)
def merlons(x0,x1,y0,y1,z,s=.30,h=.34,n=None): # rounded Omani battlements on all four edges
    def run(a,b): k=max(2,round((b-a)/.62)); return [a+(b-a)*i/(k-1) for i in range(k)]
    pts=set((round(x,3),round(y,3)) for x in run(x0+s/2,x1-s/2) for y in(y0+s/2,y1-s/2))|set((round(x,3),round(y,3)) for y in run(y0+s/2,y1-s/2) for x in(x0+s/2,x1-s/2))
    for x,y in pts: box(x-s/2,x+s/2,y-s/2,y+s/2,z,z+h*.6,trim,.02); cyl((x,y,z+h*.55),s/2,s+.02,trim,(0,math.pi/2,0),0,32)
def arch(face,a,z,w,h,pos,m=dark): # arched opening on the +x or -y face
    t=.02
    if face=="x": box(pos-t,pos+t,a-w/2,a+w/2,z,z+h,m,0); cyl((pos,a,z+h),w/2-.002,2*t+.012,m,(0,math.pi/2,0))
    else: box(a-w/2,a+w/2,pos-t,pos+t,z,z+h,m,0); cyl((a,pos,z+h),w/2-.002,2*t+.012,m,(math.pi/2,0,0))
def spiral(c,r0,r1,t,w):
    curve([(c[0]+(r0+(r1-r0)*i/700)*math.cos(i/700*t*6.2832),c[1]+(r0+(r1-r0)*i/700)*math.sin(i/700*t*6.2832),c[2]) for i in range(701)],w,cu)
def stairs(y0,z0,y1,z1,x=0,w=1.15,n=12):
    dy=(y1-y0)/n; dz=(z1-z0)/n; out=[]
    for i in range(n):
        z=z0+dz*(i+1)-dz; box(x-w/2,x+w/2,y0+i*dy,y0+(i+1)*dy+.01,z+dz-.42,z-.05,wall,.0); box(x-w/2-.03,x+w/2+.03,y0+i*dy,y0+(i+1)*dy+.03,z-.06,z,trim,.012); out.append((x,y0+(i+.5)*dy,z))
    return out
D=-24
# --- post 1: sun tower. The slots on its wall are the storage level.
box(-1.35,1.35,-1.35,1.35,D,-.1,wall); box(-1.45,1.45,-1.45,1.45,-.22,0,trim); merlons(-1.45,1.45,-1.45,1.45,0)
for i in range(4): box(1.35,1.39,-.75,.75,-2.55-i*.42,-2.27-i*.42,sun if i>0 else dark,.0)
arch("y",0,-3.2,.8,1.1,-1.36); arch("y",0,-6.4,.8,1.1,-1.36); arch("x",0,-7.2,.8,1.1,1.36)
box(-3.6,-1.35,-1.0,1.0,D,-3.4,trim); merlons(-3.6,-1.35,-1.0,1.0,-3.4); box(-1.2,1.2,-3.6,-1.35,D,-5.2,trim); merlons(-1.2,1.2,-3.6,-1.35,-5.2); arch("x",-2.5,-7.6,.7,.9,1.21); arch("y",0,-7.8,.7,.9,-3.61)
from mathutils import Matrix
M=Matrix.Translation((0,0,.62))@Matrix.Rotation(math.radians(45),4,'Z')@Matrix.Rotation(math.radians(32),4,'X')
def pbox(c,s,m):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.data.transform(Matrix.Diagonal((*s,1))); o.matrix_world=M@Matrix.Translation(c); fin(o,m,.01)
pbox((0,0,0),(2.5,1.5,.08),white)
for i in range(5):
    for j in range(3): pbox((-1.0+i*.5,-.47+j*.47,.05),(.44,.41,.03),cell)
ball((-.95,.95,2.0),.95)
arch("x",1.0,0,0,0,0) if 0 else None
path=stairs(1.35,-1.25,5.8,-5.2,n=11); arch("y",0,-3.2,0.01,0.01,-1.36)
box(-.75,.75,5.8,7.1,-5.6,-5.2,trim); path2=stairs(7.1,-5.2,10.7,-9.0,n=10)
box(-.5,.5,6.0,6.9,D,-5.6,wall); arch("x",6.45,-8.2,.5,1.4,.51)
for i in(0,3,6,9): p=path[i]; ball((p[0],p[1],p[2]+.33),.33)
for i in(1,4,7): p=path2[i]; ball((p[0],p[1],p[2]+.33),.33)
# --- post 2: two coils, one gap
Y=12.4; Z=-9.0
box(-1.7,1.7,Y-1.7,Y+1.7,D,Z-.1,wall); box(-1.8,1.8,Y-1.8,Y+1.8,Z-.2,Z,trim); arch("x",Y-.75,Z-2.6,.7,1.0,1.71); arch("x",Y+.75,Z-2.6,.7,1.0,1.71); arch("y",0,Z-2.6,.8,1.0,Y-1.71); arch("x",Y,Z-5.6,.9,1.3,1.71); arch("y",0,Z-5.6,.9,1.3,Y-1.71)
cyl((0,Y,Z+.05),1.42,.1,dark,b=.02); spiral((0,Y,Z+.15),.35,1.32,8,.062)
U=Z+3.15
spiral((0,Y,U),.35,1.42,9,.066); cyl((0,Y,U+.09),.92,.08,dark,b=.02)
box(-.8,.8,Y-.8,Y+.8,U+.12,U+.9,wall); box(-.88,.88,Y-.88,Y+.88,U+.80,U+.97,trim); merlons(-.88,.88,Y-.88,Y+.62,U+.97,.24,.28); arch("x",Y,U+.12,.42,.32,.81)
ball((0,Y,Z+1.62),.42)
# --- stairs that nothing holds up
T=-12.95
path3=stairs(Y+.88,U+.97,20.6,T,n=20)
for i in(1,5,9,13,17): p=path3[i]; ball((p[0],p[1],p[2]+.33),.33)
# --- post 3: terrace, car, the sun in the driver's seat
box(-2.6,2.5,20.6,27.0,D,T-.1,wall); box(-2.7,2.6,20.5,27.1,T-.22,T,trim)
for y in(21.7,23.0,24.3,25.6): arch("x",y,T-2.9,.8,1.2,2.51)
for x in(-1.6,0,1.5): arch("y",x,T-2.9,.8,1.2,20.59)
for y in np.arange(20.75,27.1,.62): 
    box(-2.7,-2.4,y-.15,y+.15,T,T+.2,trim); cyl((-2.55,y,T+.19),.15,.32,trim,(0,math.pi/2,0),0,32)
cx,cy=.35,23.7
def prof(P,x0,x1,m,b): # side profile (y,z) extruded across x
    n=len(P); V=[(x0,*p) for p in P]+[(x1,*p) for p in P]; F=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    d=bpy.data.meshes.new("p"); d.from_pydata(V,[],F); d.update(); o=bpy.data.objects.new("p",d); S.collection.objects.link(o); return fin(o,m,b)
prof([(cy+a,T+z) for a,z in((-1.95,.32),(1.95,.32),(2.0,.62),(1.85,.84),(.95,.98),(.75,.98),(-.75,.98),(-1.75,.98),(-1.98,.78))],cx-.88,cx+.88,green,.11)
box(cx-.68,cx+.68,cy-.72,cy+.66,T+.80,T+1.0,dark,.03)
prof([(cy+a,T+z) for a,z in((.62,.95),(.72,.95),(.40,1.50),(.32,1.50))],cx-.72,cx+.72,white,.03)
box(cx-.70,cx+.70,cy-1.05,cy-.72,T+.9,T+1.32,white,.08)
ball((cx,cy-.12,T+1.42),.62)
for y in(-1.18,1.2):
    for s in(-1,1): cyl((cx+s*.84,cy+y,T+.40),.40,.24,dark,(0,math.pi/2,0),.05); cyl((cx+s*.97,cy+y,T+.40),.22,.03,white,(0,math.pi/2,0),.01)
for s in(-1,1): cyl((cx+s*.6,cy+1.97,T+.68),.12,.08,white,(math.pi/2,0,0),.02)
def palm(x,y,z,h):
    curve([(x+.25*math.sin(u*1.4),y,z+h*u) for u in np.linspace(0,1,14)],.10,trunk); t=(x+.25*math.sin(1.4),y,z+h)
    for k in range(9):
        a=k*2*math.pi/9; P=[(t[0]+1.15*u*math.cos(a),t[1]+1.15*u*math.sin(a),t[2]+.45*u-1.15*u*u) for u in np.linspace(0,1,12)]
        c=bpy.data.curves.new("f","CURVE"); c.dimensions="3D"; c.bevel_depth=.13; c.bevel_resolution=2; s=c.splines.new("POLY"); s.points.add(11)
        for i,p in enumerate(P): s.points[i].co=(*p,1); s.points[i].radius=math.sin(math.pi*(i+1)/13)**.7
        o=bpy.data.objects.new("f",c); S.collection.objects.link(o); c.materials.append(leaf)
palm(-1.75,26.4,T,.85)
# --- light + isometric camera
def area(l,to,sz,p,col):
    d=bpy.data.lights.new("a","SUN"); d.angle=sz; d.energy=p; d.color=col; o=bpy.data.objects.new("a",d); o.rotation_euler=(Vector(to)-Vector(l)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o)
area((-3,-10,11),(0,0,0),.12,3.3,(1,.93,.82)); w=bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True; bg=w.node_tree.nodes["Background"]; bg.inputs[0].default_value=lin("C3C6E8"); bg.inputs[1].default_value=.75
r=Vector((1,1,0)).normalized(); up=Vector((-1,1,2)).normalized(); f=Vector((-1,1,-1)).normalized()
cd=bpy.data.cameras.new("c"); cd.type="ORTHO"; cd.ortho_scale=24; cd.clip_end=300; o=bpy.data.objects.new("c",cd); S.collection.objects.link(o); S.camera=o
o.location=r*9.9+up*(-.55)-f*80; o.rotation_euler=f.to_track_quat('-Z','Y').to_euler()
R=S.render; R.engine="CYCLES"; S.cycles.samples=SAMP; S.cycles.use_denoising=True; S.cycles.max_bounces=5; S.view_settings.view_transform="Standard"; R.film_transparent=True; R.image_settings.color_mode="RGBA"; R.resolution_x=3240; R.resolution_y=1350; R.resolution_percentage=PCT; R.filepath=OUT; bpy.ops.render.render(write_still=True)
