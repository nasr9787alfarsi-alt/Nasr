"""One continuous scene, 12 x 5 units = three 1080x1350 posts. Orthographic, so every post has identical perspective.
Solid = 3D material. Invisible energy = flat drawn lines traced from the field of two coaxial current loops."""
import bpy, math, sys, bmesh
import numpy as np
from mathutils import Vector, Matrix
PCT=int(sys.argv[1]); SAMP=int(sys.argv[2]); OUT=sys.argv[3]
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; E=math.radians(9); GY=872; U=270
def lin(h): return tuple(((c/255)/12.92 if c/255<=.04045 else ((c/255+.055)/1.055)**2.4) for c in bytes.fromhex(h))+(1,)
def pm(n,col,metal=0,rough=.4,**k):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=lin(col); b.inputs["Metallic"].default_value=metal; b.inputs["Roughness"].default_value=rough
    for a,v in k.items(): b.inputs[a.replace("_"," ")].default_value=v
    return m
def flat(n,col,st=1):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=lin(col); e.inputs[1].default_value=st
    t.links.new(e.outputs[0],t.nodes.new("ShaderNodeOutputMaterial").inputs[0]); return m
def glass(n,tint="FFFFFF",edge="01203F",pw=3.2,lo=.015):
    # thin glass: clear face-on, ink-dark at the silhouette, with real reflections
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; N=t.nodes; N.clear(); L=t.links.new
    tr=N.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value=lin(tint); ed=N.new("ShaderNodeBsdfDiffuse"); ed.inputs[0].default_value=lin(edge)
    gl=N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value=.04
    lw=N.new("ShaderNodeLayerWeight"); p=N.new("ShaderNodeMath"); p.operation="POWER"; p.inputs[1].default_value=pw; L(lw.outputs["Facing"],p.inputs[0])
    a=N.new("ShaderNodeMath"); a.operation="MULTIPLY_ADD"; a.inputs[1].default_value=.5; a.inputs[2].default_value=lo; L(p.outputs[0],a.inputs[0])
    m1=N.new("ShaderNodeMixShader"); L(a.outputs[0],m1.inputs[0]); L(tr.outputs[0],m1.inputs[1]); L(ed.outputs[0],m1.inputs[2])
    f=N.new("ShaderNodeFresnel"); f.inputs[0].default_value=1.22; m2=N.new("ShaderNodeMixShader"); L(f.outputs[0],m2.inputs[0]); L(m1.outputs[0],m2.inputs[1]); L(gl.outputs[0],m2.inputs[2])
    L(m2.outputs[0],N.new("ShaderNodeOutputMaterial").inputs[0]); return m
copper=pm("cu","D9824A",1,.2); gold=pm("gold","F5A300",0,.10,Subsurface_Weight=.5,Subsurface_Scale=.25,Coat_Weight=1.0,Emission_Color=lin("FFA400"),Emission_Strength=.22)
navy=pm("nv","01203F",0,.35); cell=pm("cell","0B2F5E",0,.15); white=pm("w","E9ECEA",0,.4); paper=pm("paper","F4F3EE",0,1); green=flat("g","329D02"); ink=flat("ink","01203F"); GL=glass("gl")
def curve(P,r,m,rad=None,cyc=False,shadow=True):
    c=bpy.data.curves.new("c","CURVE"); c.dimensions="3D"; c.bevel_depth=r; c.bevel_resolution=4; s=c.splines.new("POLY"); s.points.add(len(P)-1); s.use_cyclic_u=cyc; s.use_smooth=True
    for i,p in enumerate(P): s.points[i].co=(*p,1); s.points[i].radius=rad[i] if rad else 1
    c.use_fill_caps=True; o=bpy.data.objects.new("c",c); S.collection.objects.link(o); c.materials.append(m)
    if not shadow: o.visible_shadow=o.visible_glossy=o.visible_diffuse=False
    return o
def box(c,s,m,bev=.03,M=None):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.data.transform(Matrix.Diagonal((*s,1))); o.data.materials.append(m)
    o.matrix_world=(M or Matrix())@Matrix.Translation(c)
    if bev: b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=4
    for p in o.data.polygons: p.use_smooth=True
    return o
def mesh(V,F,m,sub=0):
    d=bpy.data.meshes.new("m"); d.from_pydata(V,[],F); d.update(); o=bpy.data.objects.new("m",d); S.collection.objects.link(o); d.materials.append(m)
    bm=bmesh.new(); bm.from_mesh(d); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(d); bm.free()
    for p in d.polygons: p.use_smooth=True
    return o
def W(px,py,y=0): # screen pixel -> world point at depth y
    return Vector((px/U-6,y,((GY-py)/U-y*math.sin(E))/math.cos(E)))
# ---------- ground: paper surface, navy earth in section ----------
FY=-1.5
mesh([(-9,FY,0),(9,FY,0),(9,70,0),(-9,70,0)],[(0,1,2,3)],paper).is_shadow_catcher=True
mesh([(-9,FY,0),(9,FY,0),(9,FY,-4),(-9,FY,-4)],[(0,1,2,3)],ink)
# ---------- coils ----------
CX=.55; ZT=.10; ZR=.665; R0,R1=.34,.93; T=8
def spiral(z,turns=T): return [(CX+(R0+(R1-R0)*i/900)*math.cos(i/900*turns*2*math.pi),(R0+(R1-R0)*i/900)*math.sin(i/900*turns*2*math.pi),z) for i in range(901)]
curve(spiral(ZT),.031,copper); curve(spiral(ZR),.031,copper)
for a in(.5,2.64): curve([(CX+.93*math.cos(a),.93*math.sin(a),ZR),(CX+.93*math.cos(a),.93*math.sin(a),.86)],.018,copper)
bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=1.04,depth=.05,location=(CX,0,.026)); o=bpy.context.object; o.data.materials.append(navy); b=o.modifiers.new("b","BEVEL"); b.width=.02
# buried wire: battery -> ground coil
JX=-4.83; wy=FY-.012; zc=-.30
P=[(JX+.2,-.55,.05),(JX+.2,FY+.02,.03),(JX+.2,wy,-.02)]+[(JX+.2+.18*(1-math.cos(a)),wy,-.12-.18*math.sin(a)) for a in np.linspace(0,math.pi/2,12)]
P+=[(CX-.18+.18*math.sin(a),wy,zc+.18*(1-math.cos(a))) for a in np.linspace(0,math.pi/2,12)]+[(CX,wy,-.02),(CX,FY+.02,.03),(CX,-.95,.09)]
curve(P,.03,copper)
# ---------- magnetic field, traced ----------
def loopB(r,z,a):
    ph=np.linspace(0,2*np.pi,240,endpoint=False); dx=r-a*np.cos(ph); d3=(dx*dx+(a*np.sin(ph))**2+z*z)**1.5
    return (a*z*np.cos(ph)/d3).sum(),(a*(a-r*np.cos(ph))/d3).sum()
def B(r,z):
    x=y=0
    for a in(.45,.68,.9):
        for zz in(ZT,ZR): q=loopB(r,z-zz,a); x+=q[0]; y+=q[1]
    return x,y
def trace(r):
    out=[]
    for sg in(1,-1):
        p=[r,(ZT+ZR)/2]; L=[]
        for _ in range(150):
            b=B(*p); n=math.hypot(*b) or 1; p=[p[0]+sg*.03*b[0]/n,p[1]+sg*.03*b[1]/n]
            if p[1]<.13 and sg<0 and len(L)>14 or p[1]>1.50 or p[0]>1.30: break
            L.append(tuple(p))
        out.append(L)
    return out[1][::-1]+[(r,(ZT+ZR)/2)]+out[0]
for r,na in((.08,5),(.24,10),(.40,16),(.55,22)):
    L=trace(r); n=len(L); zz=[q[1] for q in L]
    for k in range(na):
        a=2*math.pi*(k+.5*(na%4==2))/na
        rad=[max(.10,min(1.15-max(0,z-ZR-.02)/.62,(n-1-i)/14+.1,i/10+.3)) for i,z in enumerate(zz)]
        curve([(CX+q[0]*math.cos(a),q[0]*math.sin(a),q[1]) for q in L],.0085,green,rad,shadow=False)
# ---------- glass car ----------
X0,X1=-1.9,4.95; WX=(-1.02,3.72); WR=.50; HB=.60
from bisect import bisect
def spl(K):
    xs=[k[0] for k in K]; ys=[k[1] for k in K]; n=len(K); d=[(ys[i+1]-ys[i])/(xs[i+1]-xs[i]) for i in range(n-1)]; m=[d[0]]+[0 if d[i-1]*d[i]<=0 else 2*d[i-1]*d[i]/(d[i-1]+d[i]) for i in range(1,n-1)]+[d[-1]]
    def f(x):
        i=min(max(bisect(xs,x)-1,0),n-2); h=xs[i+1]-xs[i]; t=(x-xs[i])/h
        return (2*t**3-3*t*t+1)*ys[i]+(t**3-2*t*t+t)*h*m[i]+(-2*t**3+3*t*t)*ys[i+1]+(t**3-t*t)*h*m[i+1]
    return f
top=spl([(-1.9,1.02),(-1.8,1.20),(-1.5,1.30),(-.9,1.50),(-.1,1.74),(.8,1.84),(1.7,1.79),(2.5,1.60),(3.1,1.38),(3.7,1.24),(4.4,1.08),(4.8,.96),(4.95,.84)])
belt=spl([(-1.9,.98),(-1.5,1.20),(0,1.22),(2.4,1.20),(3.7,1.13),(4.6,.95),(4.95,.82)])
hw=spl([(-1.9,.55),(-1.5,.76),(-.6,.86),(2.4,.86),(4,.80),(4.7,.62),(4.95,.42)])
def bot(x):
    z=.80
    for w in WX:
        d=(WR+.09)**2-(x-w)**2
        if d>0: z=max(z,WR+math.sqrt(d))
    return z
def section(x,s=1,lvl=None):
    t,b,w=top(x),bot(x),hw(x); g=min(belt(x),t-.02); g=max(g,b+.04)
    H=[(b,.80),(b+.02,.93),(b+(g-b)*.35,1.0),(b+(g-b)*.75,.99),(g,.94)]+[(g+(t-g)*u,.94-.30*u**1.3-(.10*u**8)) for u in(.2,.4,.6,.75,.88,.96)]
    H.append((t,.30))
    return [(x,-w*k*s,z) for z,k in H]+[(x,w*k*s,z) for z,k in H[::-1]]
XS=sorted(set(np.round(np.concatenate([np.linspace(X0,X1,130)]+[w+(WR+.09)*np.cos(np.linspace(0,math.pi,40)) for w in WX]),4)))
def loft(sec,m):
    n=len(sec[0]); V=[v for s in sec for v in s]; F=[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(len(sec)-1) for j in range(n)]+[tuple(range(n)),tuple(range((len(sec)-1)*n,len(sec)*n))]
    return mesh(V,F,m)
loft([section(x) for x in XS],GL)
# the same glass battery as post 1, now inside the car, wired to the receiver coil
def battery(x,y,z,w,d,h,fill):
    box((x,y,z+h/2),(w,d,h),GL,.08); box((x,y,z+.035+fill/2),(w-.08,d-.08,fill),gold,.06)
    for k in(-1,1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.075,depth=.10,location=(x+k*w*.33,y-.1,z+h+.04)); o=bpy.context.object; o.data.materials.append(copper); b=o.modifiers.new("b","BEVEL"); b.width=.02; b.segments=3
battery(2.62,-.05,.84,1.06,.95,.50,.30)
curve([(CX+.93+(2.12-CX-.93)*u,-.12*min(1,u*4),ZR+(.97-ZR)*(3*min(1,u*1.7)**2-2*min(1,u*1.7)**3)) for u in np.linspace(0,1,50)],.026,copper)
# ink contour + window lines: the drawing meets the object
def side(x,z,s=-1):
    q=section(x); q=q[:len(q)//2]; zs=[p[2] for p in q]
    for i in range(len(q)-1):
        if zs[i]<=z<=zs[i+1]+1e-6: t=(z-zs[i])/max(1e-6,zs[i+1]-zs[i]); return (x,s*abs(q[i][1]+(q[i+1][1]-q[i][1])*t)+s*.004,z)
    return (x,s*abs(q[-1][1]),z)
xx=np.linspace(X0+.02,X1-.01,240)
curve([(x,0,top(x)+.004) for x in xx],.011,ink,shadow=False)
wl=[x for x in np.linspace(-1.05,2.95,130)]
up=[side(x,belt(x)+(top(x)-belt(x))*.80) for x in wl if top(x)-belt(x)>.16]; lo=[side(x,belt(x)+.05) for x in wl if top(x)-belt(x)>.16]
curve(up+lo[::-1],.009,ink,cyc=True,shadow=False)
curve([side(.92+.03*u,belt(.92)+.05+(top(.92)*.8+belt(.92)*.2-belt(.92)-.05)*u) for u in np.linspace(0,1,12)],.009,ink,shadow=False)
curve([(x,side(x,bot(x)+.03)[1],bot(x)) for x in XS],.011,ink,shadow=False)
for x in WX:
    for y in(-.72,.72):
        bpy.ops.mesh.primitive_torus_add(major_radius=WR-.10,minor_radius=.10,major_segments=96,minor_segments=24,location=(x,y,WR),rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(navy); bpy.ops.object.shade_smooth()
        bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=WR-.13,depth=.10,location=(x,y,WR),rotation=(math.pi/2,0,0)); o=bpy.context.object; o.data.materials.append(white); b=o.modifiers.new("b","BEVEL"); b.width=.03; b.segments=3
        if y<0:
            for k in range(5): a=k*2*math.pi/5+.3; curve([(x+.07*math.cos(a),y-.058,WR+.07*math.sin(a)),(x+.29*math.cos(a),y-.058,WR+.29*math.sin(a))],.016,copper)
# ---------- post 1: a melting sun, the panel as a spout, the glass battery ----------
c=W(905,545,0); M=Matrix.Translation(c+Vector((-.55,0,-.05)))@Matrix.Rotation(math.radians(-20),4,'Y')@Matrix.Rotation(math.radians(38),4,'X')
pw,ph=2.05,1.25
box((0,0,0),(pw,ph,.06),white,.02,M); nx,ny=6,4
for i in range(nx):
    for j in range(ny): box((-pw/2+.07+(pw-.14)*(i+.5)/nx,-ph/2+.07+(ph-.14)*(j+.5)/ny,.034),((pw-.14)/nx-.03,(ph-.14)/ny-.03,.016),cell,.006,M)
q=M@Vector((.25,.1,-.05)); curve([q,(q[0]+.02,q[1],.02)],.045,white); bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.26,depth=.05,location=(q[0]+.02,q[1],.025)); bpy.context.object.data.materials.append(white)
JZ=.78; jw=.98; jd=.78; jy=0
hit=M@Vector((.62,.05,.07)); edge=M@Vector((-pw/2-.02,-.10,.07)); sx=hit[0]
sun=Vector((sx+.02,0,W(0,20)[2]))
bpy.ops.mesh.primitive_uv_sphere_add(radius=.46,segments=96,ring_count=48,location=sun); o=bpy.context.object; bpy.ops.object.shade_smooth()
for v in o.data.vertices:
    if v.co.z<0: k=(-v.co.z/.46); v.co.z*=1+.55*k**6; f=1-.25*k**3; v.co.x*=f; v.co.y*=f
o.data.materials.append(gold)
P=[];R=[]
z0=sun.z-.50
for i in range(60):
    u=i/59; P.append((sx+.015*math.sin(u*5),hit.y*u,z0+(hit.z-z0)*u)); R.append(.055+.12*math.exp(-u*9)+.035*max(0,u-.9)*10*.5)
for i in range(1,50):
    u=i/49; l=Vector((.62+(-pw/2-.02-.62)*u,.05-.15*u+.05*math.sin(u*7),.075)); P.append(tuple(M@l)); R.append(.072+.012*math.sin(u*9))
jx=edge.x-.50; ZL=.52
for i in range(1,40):
    u=i/39; P.append((edge.x-.50*(1-(1-u)**2),edge.y*(1-u)+jy*u,edge.z-(edge.z-ZL)*u**1.7)); R.append(.066-.018*u)
curve(P,1,gold,R)
JX=jx
jw=1.06; box((JX,jy,.42),(jw,jd,.78),GL,.09); box((JX,jy,.06+(ZL-.06)/2),(jw-.08,jd-.08,ZL-.06),gold,.07); print("JX",JX)
bpy.ops.mesh.primitive_torus_add(major_radius=.14,minor_radius=.035,location=(JX,jy,.505)); bpy.context.object.data.materials.append(gold); bpy.ops.object.shade_smooth()
for s in(-1,1):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.085,depth=.12,location=(JX+s*.34,jy-.1,.86)); o=bpy.context.object; o.data.materials.append(copper); b=o.modifiers.new("b","BEVEL"); b.width=.02; b.segments=3
# ---------- light, camera ----------
def area(l,to,sz,p,col=(1,1,1)):
    d=bpy.data.lights.new("a","AREA"); d.size=sz; d.energy=p; d.color=col; o=bpy.data.objects.new("a",d); o.location=l; o.rotation_euler=(Vector(to)-Vector(l)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o)
area((-7,-9,9),(0,0,.5),4,1250,(1,.96,.9)); area((9,-6,7),(1,0,.5),6,420,(.92,.96,1)); area((0,7,7),(0,0,.8),7,420)
w=bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True; n=w.node_tree.nodes; bg=n["Background"]; bg.inputs[0].default_value=lin("F4F3EE"); bg.inputs[1].default_value=.72
cd=bpy.data.cameras.new("c"); cd.type="ORTHO"; cd.ortho_scale=12; co=bpy.data.objects.new("c",cd); S.collection.objects.link(co); S.camera=co
f=Vector((0,math.cos(E),-math.sin(E))); upv=Vector((0,math.sin(E),math.cos(E))); co.location=upv*((GY-675)/U)-f*20; co.rotation_euler=f.to_track_quat('-Z','Y').to_euler(); cd.clip_end=300
r=S.render; r.engine="CYCLES"; S.cycles.samples=SAMP; S.cycles.use_denoising=True; S.cycles.max_bounces=8; S.cycles.transparent_max_bounces=24; S.view_settings.view_transform="Standard"
t=w.node_tree; lp=t.nodes.new("ShaderNodeLightPath"); mx=t.nodes.new("ShaderNodeMix"); mx.inputs[2].default_value=.72; mx.inputs[3].default_value=1
t.links.new(lp.outputs["Is Camera Ray"],mx.inputs[0]); t.links.new(mx.outputs[0],bg.inputs[1])
r.resolution_x=3240; r.resolution_y=1350; r.resolution_percentage=PCT; r.filepath=OUT; bpy.ops.render.render(write_still=True)
