"""Transparent hero element: TX coil (below water) + RX coil (car side) + physically traced field.
Field = Biot-Savart of two coaxial loops, lines traced with RK4, so the shape is real."""
import bpy, math, numpy as np, random, sys
random.seed(4); np.random.seed(4)
S=int(sys.argv[-1]) if sys.argv[-1].isdigit() else 64
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
H=.62  # half gap, exaggerated for legibility
R=1.0
def mat(n,base,metal,rough,em=None,es=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*base,1); b.inputs["Metallic"].default_value=metal; b.inputs["Roughness"].default_value=rough
    if em: b.inputs["Emission Color"].default_value=(*em,1); b.inputs["Emission Strength"].default_value=es
    return m
GREEN=(.06,.75,.01)
cop=mat("wire",(.95,.50,.27),1,.24); ferr=mat("ferrite",(.022,.032,.05),.3,.38); alu=mat("alu",(.55,.6,.66),1,.28)
f1=mat("fil",(.2,.6,.08),1,.3,GREEN,1.6); f2=mat("fil2",(.75,.8,.85),1,.25,GREEN,.35)
def curve(pts,r,m,taper=False):
    c=bpy.data.curves.new("c","CURVE"); c.dimensions="3D"; c.bevel_depth=r; c.bevel_resolution=3
    s=c.splines.new("POLY"); s.points.add(len(pts)-1)
    for i,p in enumerate(pts):
        s.points[i].co=(*p,1)
        if taper: s.points[i].radius=max(.12,max(0,math.sin(math.pi*i/(len(pts)-1)))**.5)
    o=bpy.data.objects.new("c",c); c.materials.append(m); sc.collection.objects.link(o)
def disc(z,r,h,m):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=(0,0,z),vertices=160); o=bpy.context.object
    o.data.materials.append(m); b=o.modifiers.new("b","BEVEL"); b.width=.012; b.segments=3
    bpy.ops.object.shade_smooth_by_angle()
def spiral(z,layers=1):
    n=13; pts=[]
    for i in range(n*96+1):
        t=i/96; r=.42+(1.08-.42)*t/n; a=2*math.pi*t; pts.append((r*math.cos(a),r*math.sin(a),z))
    curve(pts,.0215,cop)
for sg in(-1,1):
    disc(sg*(H+.075),1.2,.05,ferr); disc(sg*(H+.13),1.27,.055,alu); spiral(sg*(H+.022))
# field
th=np.linspace(0,2*np.pi,72,endpoint=False); dl=np.stack([-np.sin(th),np.cos(th),0*th],1)*(2*np.pi/72)
src=[];d=[]
for z in(-H,H):
    for r in(.5,.75,1.0): src.append(np.stack([r*np.cos(th),r*np.sin(th),0*th+z],1)); d.append(dl*r*(1 if z<0 else .72))
src=np.concatenate(src); d=np.concatenate(d)
def B(p):
    v=p-src; q=np.linalg.norm(v,axis=1)[:,None]**3+6e-2; b=np.cross(d,v/q).sum(0); return b/np.linalg.norm(b)
def trace(p,h=.03,n=900):
    out=[]
    for s in(-1,1):
        q=np.array(p,float); L=[]
        for _ in range(n):
            k=B(q); q=q+s*h*B(q+s*h/2*k); L.append(q.copy())
            if np.linalg.norm(q)>3.6 or (len(L)>30 and np.linalg.norm(q-p)<.04): break
        out.append(L)
        if len(L)>30 and np.linalg.norm(q-p)<.06: return np.array(L)
    return np.array(out[0][::-1]+[p]+out[1])
base=[(r,trace((r,0,0))) for r in np.linspace(.06,.93,20)]
for r,ln in base:
    ln=ln[::2]; closed=np.linalg.norm(ln[0]-ln[-1])<.2; k=int(6+30*r)
    for j in range(k):
        a=2*math.pi*(j+random.random()*.8)/k; ca,sa=math.cos(a),math.sin(a)
        L=ln*(1+random.uniform(-.02,.02)); P=np.stack([L[:,0]*ca-L[:,1]*sa,L[:,0]*sa+L[:,1]*ca,L[:,2]],1)
        # filings: broken, tapered strands following the line
        if closed: P=np.roll(P,random.randrange(len(P)),axis=0)
        lim=H+.02+.55*np.clip((np.hypot(P[:,0],P[:,1])-1.25)/.7,0,1); keep=(np.abs(P[:,2])<lim)&(np.hypot(P[:,0],P[:,1])<2.7)
        i=random.randint(0,6)
        while i<len(P)-6:
            n=random.randint(22,90); seg=P[i:i+n][keep[i:i+n]]
            if len(seg)>1 and np.linalg.norm(np.diff(seg,axis=0),axis=1).max()>.2: i+=max(3,n//3); continue
            if len(seg)>5: curve(seg.tolist(),random.choice((.0025,.0035,.006)),f1 if random.random()<.5 else f2,True)
            i+=n+random.randint(1,5)
# lights
def area(loc,rot,size,e,col=(1,1,1)):
    l=bpy.data.lights.new("a","AREA"); l.energy=e; l.size=size; l.color=col; o=bpy.data.objects.new("a",l); o.location=loc; o.rotation_euler=rot; sc.collection.objects.link(o)
area((-4,-3,3),(math.radians(50),0,math.radians(-52)),3,260,(.85,.93,1)); area((4,-2,-2.5),(math.radians(120),0,math.radians(60)),2.5,260,(.7,.85,1)); area((0,4,1.5),(math.radians(-75),0,0),3,300)
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.02,.045,.09,1)
cam=bpy.data.cameras.new("c"); cam.lens=38; co=bpy.data.objects.new("c",cam); sc.collection.objects.link(co); sc.camera=co
el=0.0; D=5.6; co.location=(0,-D*math.cos(el),D*math.sin(el)); co.rotation_euler=(math.pi/2-el,0,0)
sc.render.engine="CYCLES"; sc.cycles.samples=S; sc.cycles.use_denoising=True; sc.cycles.device="CPU"
sc.render.film_transparent=True; sc.render.resolution_x=1200; sc.render.resolution_y=1000; sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"
sc.render.filepath=__file__.replace("coils.py","coils.png"); bpy.ops.render.render(write_still=True)
