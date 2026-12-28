"""Clay idea-sketches (not final art). usage: sketch.py nest|shadow"""
import bpy, math, random, sys, re
from mathutils import Vector
MODE=sys.argv[-1]; random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
def mat(n,c,m=0,r=.5):
    x=bpy.data.materials.new(n); x.use_nodes=True; b=x.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*c,1); b.inputs["Metallic"].default_value=m; b.inputs["Roughness"].default_value=r; return x
paper=mat("paper",(.80,.83,.86),0,.9); navy=mat("navy",(.004,.022,.075),.25,.3); glass=mat("glass",(.01,.015,.03),.2,.08); silver=mat("silver",(.6,.63,.67),1,.3); rub=mat("rub",(.01,.01,.012),0,.6)
copper=mat("copper",(.93,.42,.19),1,.22); green=mat("green",(.03,.33,.002),0,.4); clay=mat("clay",(.86,.84,.80),0,.65); red=mat("red",(.6,.03,.02),0,.5); beak=mat("beak",(.8,.38,.05),0,.5)
straws=[mat(f"s{i}",c,0,.7) for i,c in enumerate(((.62,.43,.17),(.74,.55,.26),(.50,.33,.12)))]
def curve(p,r,m,cyc=False):
    c=bpy.data.curves.new("c","CURVE"); c.dimensions="3D"; c.bevel_depth=r; c.bevel_resolution=2; s=c.splines.new("POLY"); s.points.add(len(p)-1); s.use_cyclic_u=cyc
    for a,b in zip(s.points,p): a.co=(*b,1)
    c.materials.append(m); o=bpy.data.objects.new("c",c); col.objects.link(o); return o
def bez(d,n=10):
    t=re.findall(r"[MCLZ]|-?\d+\.?\d*",d); P=[];i=0;cur=None;cmd=None
    while i<len(t):
        if t[i].isalpha(): cmd=t[i]; i+=1; continue
        if cmd in"ML": cur=(float(t[i]),float(t[i+1])); P.append(cur); i+=2
        else:
            q=[cur]+[(float(t[i+2*k]),float(t[i+2*k+1])) for k in range(3)]; i+=6
            for k in range(1,n+1):
                u=k/n; v=1-u; P.append(tuple(v**3*q[0][j]+3*v*v*u*q[1][j]+3*v*u*u*q[2][j]+u**3*q[3][j] for j in(0,1)))
            cur=q[3]
    return P
def slab(P,w,m,s,loc,bev,taper=None):
    n=len(P); V=[(x*s,sg*w/2,-y*s) for sg in(-1,1) for x,y in P]
    F=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    if taper: V=[(x,y*taper(z),z) for x,y,z in V]
    me=bpy.data.meshes.new("s"); me.from_pydata(V,[],F); me.materials.append(m); o=bpy.data.objects.new("s",me); o.location=loc; col.objects.link(o)
    b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=5; b.limit_method="ANGLE"; b.angle_limit=math.radians(50)
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40)); o.select_set(False); return o
def cyl(loc,r,d,m,rot=(math.pi/2,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,location=loc,rotation=rot,vertices=64); o=bpy.context.object; o.data.materials.append(m); b=o.modifiers.new("b","BEVEL"); b.width=.012; b.segments=3; bpy.ops.object.shade_smooth_by_angle(); return o
BODY="M18,-50 C10,-90 12,-118 22,-128 C60,-140 110,-160 160,-174 C215,-190 300,-196 350,-185 C400,-173 440,-147 472,-127 C532,-121 590,-108 615,-86 C630,-72 632,-50 626,-34 L600,-24 L560,-24 C560,-110 460,-110 460,-24 L180,-24 C180,-110 80,-110 80,-24 L40,-26 Z"
WIN="M122,-134 C180,-163 250,-178 318,-177 C366,-174 404,-152 434,-128 Z"
def car(x,y,z,s):
    k=s; w=290*k; t=lambda zz:1 if zz<125*k else 1-.32*min(1,(zz-125*k)/(66*k))
    slab(bez(BODY),w,navy,k,(x-320*k,y,z),7*k,t); slab(bez(WIN),w*1.012,glass,k,(x-320*k,y,z),2*k,t)
    for cx in(130,510):
        for sg in(-1,1): cyl((x+(cx-320)*k,y+sg*w*.43,z+44*k),44*k,48*k,rub); cyl((x+(cx-320)*k,y+sg*w*.445,z+44*k),31*k,46*k,silver)
bpy.ops.mesh.primitive_plane_add(size=80); bpy.context.object.data.materials.append(paper)
def nest(cx,cy,R,mats,n,r,h=.42):
    for i in range(n):
        u=random.random(); rr=R*(.62+.38*u); z=.05+h*u*random.uniform(.5,1); ph=random.random()*6.28; L=random.uniform(1.6,4.8); wob=random.uniform(.02,.07); f=random.randint(3,7)
        P=[]
        for k in range(46):
            a=ph+L*k/45; q=rr*(1+wob*math.sin(f*a+ph)); P.append((cx+q*math.cos(a),cy+q*.96*math.sin(a),max(r,z+.07*math.sin(f*a*.7+u*9))))
        curve(P,r*random.uniform(.8,1.3),random.choice(mats))
def leaf(x,y,z,s,rot):
    # the logo's leaf, made of photovoltaic cells
    prof=lambda u:.42*math.sin(math.pi*u**.85)*(1-.15*u)
    V=[];F=[]
    for i in range(25):
        u=i/24
        for j in(-1,-.5,0,.5,1): V.append((u*s,j*prof(u)*s,.10*s*math.sin(math.pi*u)-.10*s*abs(j)*prof(u)))
    for i in range(24):
        for j in range(4): a=i*5+j; F.append((a,a+1,a+6,a+5))
    me=bpy.data.meshes.new("l"); me.from_pydata(V,[],F); me.materials.append(navy); o=bpy.data.objects.new("l",me); o.location=(x,y,z); o.rotation_euler=rot; col.objects.link(o); q=o.modifiers.new("s","SOLIDIFY"); q.thickness=.02
    for i in range(3,23,3):
        u=i/24; a=curve([(u*s,j*prof(u)*s,.10*s*math.sin(math.pi*u)-.10*s*abs(j)*prof(u)+.012) for j in(-1,-.5,0,.5,1)],.004,silver); a.parent=o
    for j in(-.5,0,.5): a=curve([(i/24*s,j*prof(i/24)*s,.10*s*math.sin(math.pi*i/24)-.10*s*abs(j)*prof(i/24)+.012) for i in range(25)],.006 if j==0 else .004,green if j==0 else silver); a.parent=o
def light(rot,e,ang):
    l=bpy.data.lights.new("s","SUN"); l.energy=e; l.angle=math.radians(ang); o=bpy.data.objects.new("s",l); o.rotation_euler=[math.radians(a) for a in rot]; col.objects.link(o)
P3=4.2
if MODE=="nest":
    HEN="M-100,-20 C-150,-70 -160,-150 -196,-196 C-150,-190 -110,-170 -78,-128 C-40,-100 20,-104 52,-140 C70,-170 76,-206 104,-222 C136,-232 156,-206 152,-180 C150,-140 160,-100 138,-50 C120,-10 60,0 0,0 C-40,0 -80,-4 -100,-20 Z"
    x=-P3; k=.0068
    o=slab(bez(HEN),.80,clay,k,(x,0,.30),.20); 
    for i,(a,b) in enumerate(((96,236),(114,243),(131,236))): bpy.ops.mesh.primitive_uv_sphere_add(radius=.085,location=(x+a*k,0,.30+b*k)); bpy.context.object.data.materials.append(red); bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_cone_add(radius1=.07,depth=.2,location=(x+166*k,0,.30+192*k),rotation=(0,math.pi/2,0)); bpy.context.object.data.materials.append(beak)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.026,location=(x+130*k,-.27,.30+202*k)); bpy.context.object.data.materials.append(rub)
    nest(x,0,1.25,straws,330,.013); nest(0,0,1.25,[copper],330,.013); nest(P3,0,1.25,[copper],330,.013)
    # inside the middle nest the wire resolves into a true flat spiral coil
    curve([((.12+.62*t/600)*math.cos(t/600*50),(.12+.62*t/600)*math.sin(t/600*50),.10) for t in range(601)],.021,copper)
    leaf(1.02,.30,.52,.95,(0,-.55,.35))
    car(P3,0,.52,.0046)
    # one strand crosses all three: straw becomes copper
    for i in range(16):
        y=random.uniform(-1.1,-.75); f=random.uniform(.6,1.1)
        g=lambda X:(X,y+.16*math.sin(X*f+i),.02+.02*random.random())
        curve([g(-6.9+(4.7*q/40)) for q in range(41)],.011,random.choice(straws)); curve([g(-2.35+(9.4*q/80)) for q in range(81)],.011,copper)
    light((38,-28,0),3.2,9); cam=(0,-19,6.6); tgt=(0,0,.72); lens=54
else:
    # panel really stands there; so does the car. The cable is real only to the light.
    bpy.ops.mesh.primitive_cube_add(size=1,location=(-4.7,.6,1.05),rotation=(math.radians(50),0,math.radians(-14))); o=bpy.context.object; o.scale=(2.1,1.35,.05); o.data.materials.append(navy)
    for i in range(1,6): 
        q=curve([(-.5+i/6,-.5,.62),(-.5+i/6,.5,.62)],.004,silver); q.parent=o; 
    for j in range(1,4): q=curve([(-.5,-.5+j/4,.62),(.5,-.5+j/4,.62)],.004,silver); q.parent=o
    cyl((-4.7,.72,.5),.045,1.0,silver,(0,0,0)); car(4.35,.6,0,.0050)
    z=.34; W=.036; G=[]
    sp=lambda cx,cy,a0,d:[(cx-.30+(.09+.80*t/500)*math.cos(a0+d*t/500*43.98),cy-.20+(.09+.80*t/500)*math.sin(a0+d*t/500*43.98),z) for t in range(500,-1,-1)]
    A=sp(-.99,-.55,math.pi,1); B=sp(.99,-.55,0,1)
    def link(p,q,b): return [(p[0]+(q[0]-p[0])*u,p[1]+(q[1]-p[1])*u+b*math.sin(math.pi*u*2),z) for u in[i/60 for i in range(60)]]
    if MODE=='shadow': G.append(curve(link((-5.0,.4),(-2.18,-.75),-.38)+A,W,rub)); G.append(curve(link((3.05,.05),(1.58,-.75),.12)+B,W,rub))
    for o in G: o.visible_camera=False
    light((52,-34,0),4.2,1.6); cam=(0,-15,11.2); tgt=(0,-.05,.35); lens=49
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.82,.88,.95,1); w.node_tree.nodes["Background"].inputs[1].default_value=.55 if MODE=="nest" else .42
c=bpy.data.cameras.new("c"); c.lens=lens; co=bpy.data.objects.new("c",c); co.location=cam; co.rotation_euler=(Vector(tgt)-Vector(cam)).to_track_quat("-Z","Y").to_euler(); col.objects.link(co); sc.camera=co
r=sc.render; r.engine="CYCLES"; sc.cycles.samples=26; sc.cycles.use_denoising=True; r.threads_mode="FIXED"; r.threads=2; r.resolution_x=1620; r.resolution_y=675; sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; sc.view_settings.exposure=.35
import os; r.filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)),MODE+".png"); bpy.ops.render.render(write_still=True)
