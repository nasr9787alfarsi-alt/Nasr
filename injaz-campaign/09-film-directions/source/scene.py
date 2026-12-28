"""Copper Sky visual tests. PRELIMINARY: proportions only (coil outer radius = 10 units). Replace P with measured values.
usage: scene.py MODE OUT WIDTH SAMPLES [first last]   MODE = world | coils | gap | reveal | top"""
import bpy,math,sys,random
import numpy as np
from mathutils import Vector
P=dict(R_out=10.,R_in=4.6,turns=10,gap=3.0,          # ratio read from report Fig 3.11; gap is a PLACEHOLDER
       base_h=3.4,wheel_r=7.5,track=19.,wheel_y=(13.,-31.)) # vehicle is a PLACEHOLDER
MODE,OUT,WID,SPP=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); FR=[int(a) for a in sys.argv[5:7]]
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
FOG=[] ; random.seed(4); rng=np.random.default_rng(4)
def mat(n,col,metal=0,rough=.5,em=0,emc=None,trans=0,coat=0,bump=0,alpha=1,fog=True):
    m=bpy.data.materials.new(n); m.use_nodes=True; T=m.node_tree; N=T.nodes; b=N["Principled BSDF"]; I=b.inputs
    I["Base Color"].default_value=(*col,1); I["Metallic"].default_value=metal; I["Roughness"].default_value=rough; I["Transmission Weight"].default_value=trans; I["Coat Weight"].default_value=coat; I["Coat Roughness"].default_value=.12; I["Alpha"].default_value=alpha
    I["Emission Color"].default_value=(*(emc or col),1); I["Emission Strength"].default_value=em
    if bump:
        t=N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=bump; t.inputs["Detail"].default_value=6; c=N.new("ShaderNodeTexCoord"); T.links.new(c.outputs["Object"],t.inputs["Vector"])
        r=N.new("ShaderNodeMapRange"); r.inputs[3].default_value=max(.05,rough-.14); r.inputs[4].default_value=min(1,rough+.2); T.links.new(t.outputs[0],r.inputs[0]); T.links.new(r.outputs[0],I["Roughness"])
        u=N.new("ShaderNodeBump"); u.inputs["Strength"].default_value=.12; u.inputs["Distance"].default_value=.02; T.links.new(t.outputs[0],u.inputs["Height"]); T.links.new(u.outputs[0],I["Normal"])
    if fog: # aerial perspective: camera rays only, no volume noise
        o=N["Material Output"]; cd=N.new("ShaderNodeCameraData"); mu=N.new("ShaderNodeMath"); mu.operation="MULTIPLY"; ex=N.new("ShaderNodeMath"); ex.operation="EXPONENT"; su=N.new("ShaderNodeMath"); su.operation="SUBTRACT"; su.inputs[0].default_value=1
        mu.inputs[1].default_value=0; FOG.append(mu.inputs[1]); lp=N.new("ShaderNodeLightPath"); mm=N.new("ShaderNodeMath"); mm.operation="MULTIPLY"; e=N.new("ShaderNodeEmission"); e.inputs[0].default_value=(.36,.55,.78,1); e.inputs[1].default_value=.75; mx=N.new("ShaderNodeMixShader")
        L=T.links.new; L(cd.outputs["View Distance"],mu.inputs[0]); L(mu.outputs[0],ex.inputs[0]); L(ex.outputs[0],su.inputs[1]); L(su.outputs[0],mm.inputs[0]); L(lp.outputs["Is Camera Ray"],mm.inputs[1]); L(mm.outputs[0],mx.inputs[0]); L(b.outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0])
    return m
CU=mat("copper",(.88,.36,.155),1,.27,coat=.35,bump=9); BASE=mat("base",(.62,.62,.52),0,.45,trans=.0,bump=3); DARK=mat("dark",(.012,.016,.024),0,.55,bump=2)
KAP=mat("kapton",(.85,.40,.03),0,.25,coat=.6); LEAD=mat("lead",(.75,.55,.45),0,.4)
def mesh(n,v,f,m,smooth=True):
    me=bpy.data.meshes.new(n); v=np.asarray(v,np.float32); f=np.asarray(f,np.int32); k=f.shape[1]
    me.vertices.add(len(v)); me.vertices.foreach_set("co",v.ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index",f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start",np.arange(0,f.size,k)); me.polygons.foreach_set("use_smooth",[smooth]*len(f)); me.update(calc_edges=True); me.materials.append(m)
    o=bpy.data.objects.new(n,me); S.collection.objects.link(o); return o
def tube(p,r,k=7): # swept tube along an (n,3) path
    t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; up=np.array([0,0,1.]); a=np.cross(t,up); l=np.linalg.norm(a,axis=1)[:,None]; a=np.where(l>1e-3,a/np.maximum(l,1e-6),[1,0,0]); b=np.cross(a,t)
    q=np.linspace(0,2*np.pi,k,endpoint=False); v=(p[:,None]+r*(np.cos(q)[None,:,None]*a[:,None]+np.sin(q)[None,:,None]*b[:,None])).reshape(-1,3); n=len(p); i,j=np.meshgrid(np.arange(n-1),np.arange(k),indexing="ij"); j2=(j+1)%k
    return v,np.stack([i*k+j,i*k+j2,(i+1)*k+j2,(i+1)*k+j],-1).reshape(-1,4)
def coil(z,flip=False,loc=(0,0)):
    pitch=(P["R_out"]-P["R_in"])/P["turns"]; wr=pitch*.47; ns=16; sr=wr*math.sin(math.pi/ns)/(1+math.sin(math.pi/ns)); cr=wr-sr
    th=np.linspace(0,2*np.pi*P["turns"],P["turns"]*520); r=P["R_in"]+wr+(P["R_out"]-P["R_in"]-2*wr)*th/th[-1]; r=r+.018*np.sin(th*3.1)+.012*np.sin(th*7.3+1); s=np.cumsum(r*np.gradient(th)); zz=.02*np.sin(th*2.3+2)
    V=[];F=[];o=0; twist=2*np.pi*s/2.4
    for i in range(ns):
        a=twist+2*np.pi*i/ns; rr=r+cr*np.cos(a); p=np.stack([rr*np.cos(th),rr*np.sin(th),zz+cr*np.sin(a)],1); v,f=tube(p,sr*1.06,7); V.append(v);F.append(f+o);o+=len(v)
    ob=mesh("coil",np.concatenate(V),np.concatenate(F),CU); ob.location=(loc[0],loc[1],z); ob.scale.z=-1 if flip else 1; return ob,wr
def lathe(prof,m,z=0,k=128,loc=(0,0)):
    q=np.linspace(0,2*np.pi,k,endpoint=False); v=np.array([[a*math.cos(t),a*math.sin(t),b] for a,b in prof for t in q]); n=len(prof); f=[[i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j] for i in range(n-1) for j in range(k)]; o=mesh("lathe",v,f,m); o.location=(loc[0],loc[1],z); return o
def box(c,s,m,b=.1,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=rot); o=bpy.context.object; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(m)
    if b: q=o.modifiers.new("b","BEVEL"); q.width=b; q.segments=3
    return o
def area(loc,target,size,power,col,sy=None):
    l=bpy.data.lights.new("a","AREA"); l.size=size; l.energy=power; l.color=col
    if sy: l.shape="RECTANGLE"; l.size_y=sy
    o=bpy.data.objects.new("a",l); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); S.collection.objects.link(o); return o
# ---------- magnetic field: coaxial filament loops (elliptic integrals by AGM), traced as field lines
def ellKE(m):
    a=np.ones_like(m); b=np.sqrt(1-m); c=np.sqrt(m); s=c*c/2; t=1.
    for _ in range(9): a,b,c=(a+b)/2,np.sqrt(a*b),(a-b)/2; s=s+t*c*c; t*=2
    K=np.pi/(2*a); return K,K*(1-s)
def Bfield(r,z):
    Br=np.zeros_like(r);Bz=np.zeros_like(r)
    for a in np.linspace(P["R_in"]+.3,P["R_out"]-.3,P["turns"]):
        q=(a+r)**2+z*z; m=np.clip(4*a*r/q,1e-9,.999999); K,E=ellKE(m); d=(a-r)**2+z*z+.02; Bz+=(K+E*(a*a-r*r-z*z)/d)/np.sqrt(q); Br+=z/np.maximum(r,1e-6)*(-K+E*(a*a+r*r+z*z)/d)/np.sqrt(q)
    return Br,Bz
def fieldlines(zt,zr,seeds):
    out=[]
    for r0 in seeds:
        r=np.array([r0]);z=np.array([.35]);L=[]
        for _ in range(4000):
            br,bz=Bfield(r,z); n=np.hypot(br,bz); r=r+.02*br/n; z=z+.02*bz/n; L.append((r[0],z[0],n[0]))
            if z[0]>zr-zt-.35 or z[0]<.3: break
        out.append(np.array(L))
    return out
GR=mat("grain",(.55,.80,.42),0,.5,em=.42,emc=(.42,1,.24),fog=False); DU=mat("dust",(.85,.75,.62),0,.6)
def grains(pts,rad,m,name):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); t=bpy.context.object; v=np.array([p.co[:] for p in t.data.vertices]); f=np.array([p.vertices[:] for p in t.data.polygons]); bpy.data.objects.remove(t)
    pts=np.asarray(pts); rad=np.asarray(rad); V=(pts[:,None]+v[None]*rad[:,None,None]).reshape(-1,3); F=(f[None]+(np.arange(len(pts))*len(v))[:,None,None]).reshape(-1,3); return mesh(name,V,F,m)
def field(zt,nline=30,dens=.16,size=.028):
    pts=[];rad=[]
    L=fieldlines(zt,zt+P["gap"],[1.3,2.5,3.5,4.4])
    for l in L:
        B=l[:,2]/max(x[:,2].max() for x in L); step=max(1,int(dens/.02))
        for k in range(nline):
            ph=2*np.pi*k/nline+l[0,0]
            for i in range(rng.integers(0,step),len(l),step): pts.append(((l[i,0])*math.cos(ph)+rng.normal(0,.015),l[i,0]*math.sin(ph)+rng.normal(0,.015),zt+l[i,1])); rad.append(size*(.45+.75*B[i])*rng.uniform(.75,1.2))
    return grains(pts,rad,GR,"field")
# ---------- shared set
S.render.engine="CYCLES"; C=S.cycles; C.samples=SPP; C.use_denoising=True; C.denoiser="OPENIMAGEDENOISE"; C.use_adaptive_sampling=True; C.adaptive_threshold=.02; C.max_bounces=7; C.glossy_bounces=5; C.diffuse_bounces=2; C.transmission_bounces=6; C.sample_clamp_indirect=4; C.caustics_reflective=False; C.caustics_refractive=False
S.render.use_persistent_data=True; S.render.resolution_x=WID; S.render.resolution_y=WID*16//9; S.render.fps=24; S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Medium High Contrast"
W=bpy.data.worlds.new("w"); S.world=W; W.use_nodes=True; wt=W.node_tree; bg=wt.nodes["Background"]; tc=wt.nodes.new("ShaderNodeTexCoord"); sx=wt.nodes.new("ShaderNodeSeparateXYZ"); cr=wt.nodes.new("ShaderNodeValToRGB"); mr=wt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value=-1; mr.inputs[2].default_value=1
for a,b in((tc.outputs["Generated"],sx.inputs[0]),(sx.outputs["Z"],mr.inputs[0]),(mr.outputs[0],cr.inputs[0]),(cr.outputs[0],bg.inputs[0])): wt.links.new(a,b)
E=cr.color_ramp.elements
def sky(stops):
    while len(E)>1: E.remove(E[-1])
    E[0].position=stops[0][0]; E[0].color=(*stops[0][1],1)
    for p,c in stops[1:]: e=E.new(p); e.color=(*c,1)
HORIZON=[(0,(.003,.006,.013)),(.40,(.004,.010,.024)),(.485,(.05,.12,.24)),(.503,(.75,.9,1.0)),(.53,(.22,.42,.70)),(.62,(.03,.075,.16)),(1,(.004,.012,.03))]
STUDIO=[(0,(.002,.005,.012)),(.45,(.004,.012,.028)),(.56,(.012,.034,.075)),(.8,(.02,.05,.10)),(1,(.03,.06,.12))]
cam=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",cam); S.collection.objects.link(co); S.camera=co; cam.sensor_fit="VERTICAL"; cam.sensor_height=36; cam.clip_start=.004; cam.clip_end=2000; cam.dof.use_dof=True
def aim(p,t,lens,focus,k,roll=0):
    co.location=p; q=(Vector(t)-Vector(p)).to_track_quat("-Z","Y").to_euler(); co.rotation_euler=q
    if roll: co.rotation_euler.rotate_axis("Z",roll)
    cam.lens=lens; cam.dof.focus_distance=focus; cam.dof.aperture_fstop=max(.0001,lens/1000/(2*k*focus))
def fog(d):
    for f in FOG: f.default_value=-d
def dust(n,z0,z1,smin=.004,smax=.014,rmax=11):
    r=rmax*np.sqrt(rng.random(n)); a=rng.random(n)*2*np.pi; return grains(np.stack([r*np.cos(a),r*np.sin(a),z0+(z1-z0)*rng.random(n)**2.2],1),rng.uniform(smin,smax,n),DU,"dust")
def leads(z,side,m=LEAD):
    for y in(-.5,.5):
        x=np.linspace(P["R_in"]+.3 if y<0 else P["R_out"]-.3,P["R_out"]+9,90); p=np.stack([side*x,y+.35*np.sin((x-9)*.45)*(x>9),np.full_like(x,z)+.0*x],1); v,f=tube(p,.13,10); mesh("lead",v,f,CU)
    box((side*(P["R_in"]+P["R_out"])/2,0,z),(P["R_out"]-P["R_in"]+.4,2.0,.62),KAP,.12)
wr=(P["R_out"]-P["R_in"])/P["turns"]*.47; G=P["gap"]
def base(): # white/translucent stand seen in report Fig 5.1
    lathe([(0,-wr-.02),(10.6,-wr-.02),(10.9,-wr-.12),(11.2,-wr-.5),(13.6,-P["base_h"]+.6),(14.4,-P["base_h"]+.25),(14.5,-P["base_h"])],BASE)
def go(path,f=None):
    if f is not None: S.frame_set(f)
    S.render.filepath=path; bpy.ops.render.render(write_still=True)
