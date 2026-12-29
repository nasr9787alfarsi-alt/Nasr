"""Look development for The Last Cable: one shared world in real metres. Stills only.
Axes: car drives along x and faces -x; charging platform at the origin; the cable arrives from -x (solar field > storage hall > platform).
ASSETS = folder with the prepared free assets (see ../../ASSET-LICENCES.md)."""
import bpy,math,os,sys
import numpy as np
from mathutils import Vector,Matrix
A=os.environ["ASSETS"]; rng=np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
# ---------- helpers
def link(o): S.collection.objects.link(o); return o
def mesh(n,v,f,m,smooth=False):
    me=bpy.data.meshes.new(n); v=np.asarray(v,np.float32).reshape(-1,3); f=np.asarray(f,np.int32); k=f.shape[1]
    me.vertices.add(len(v)); me.vertices.foreach_set("co",v.ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index",f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start",np.arange(0,f.size,k)); me.polygons.foreach_set("use_smooth",[smooth]*len(f)); me.update(calc_edges=True); me.materials.append(m); return link(bpy.data.objects.new(n,me))
BF=np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]])
def boxes(L,m,bev=0,n="boxes",M=None): # L: (centre,size[,rot_y,rot_x])
    V=[]; c=np.array([[x,y,z] for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)])
    for b in L:
        v=c*np.array(b[1])
        if len(b)>2: R=np.array(Matrix.Rotation(b[2],3,"Y")@Matrix.Rotation(b[3] if len(b)>3 else 0,3,"X")); v=v@R.T
        V.append(v+np.array(b[0]))
    o=mesh(n,np.concatenate(V),(BF[None]+8*np.arange(len(L))[:,None,None]).reshape(-1,4),m)
    if bev: q=o.modifiers.new("b","BEVEL"); q.width=bev; q.segments=3; q.limit_method="ANGLE"; o.data.shade_smooth(); w=o.modifiers.new("w","WEIGHTED_NORMAL")
    if M is not None: o.matrix_world=M
    return o
def lathe(prof,m,n=192,c=(0,0,0),name="lathe",smooth=True): # prof: (r,z) list
    q=np.linspace(0,2*np.pi,n,endpoint=False); p=np.array(prof,float); v=np.stack([np.outer(p[:,0],np.cos(q))+c[0],np.outer(p[:,0],np.sin(q))+c[1],np.repeat(p[:,1:2],n,1)+c[2]],-1); k=len(p); i,j=np.meshgrid(np.arange(k-1),np.arange(n),indexing="ij"); j2=(j+1)%n
    o=mesh(name,v,np.stack([i*n+j,i*n+j2,(i+1)*n+j2,(i+1)*n+j],-1).reshape(-1,4),m,smooth)
    if smooth: o.data.set_sharp_from_angle(angle=math.radians(35))
    return o
def disc(r,z,m,c=(0,0)): return lathe([(1e-4,z),(r,z)],m,c=(c[0],c[1],0))
def sweep(p,a,b,r,k): # tube(s) around path p with frame a,b
    q=np.linspace(0,2*np.pi,k,endpoint=False); r=np.broadcast_to(r,(len(p),)); v=(p[:,None]+r[:,None,None]*(np.cos(q)[None,:,None]*a[:,None]+np.sin(q)[None,:,None]*b[:,None])).reshape(-1,3); n=len(p); i,j=np.meshgrid(np.arange(n-1),np.arange(k),indexing="ij"); j2=(j+1)%k
    return v,np.stack([i*k+j,i*k+j2,(i+1)*k+j2,(i+1)*k+j],-1).reshape(-1,4)
def frame(p,up=(0,0,1)):
    t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-12; a=np.cross(t,np.array(up,float)); a/=np.linalg.norm(a,axis=1)[:,None]+1e-12; return t,a,np.cross(a,t)
def merge(L):
    V=[];F=[];o=0
    for v,f in L: V.append(v); F.append(f+o); o+=len(v)
    return np.concatenate(V),np.concatenate(F)
# ---------- materials
def P(m): return next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED")
def mat(n,c,metal=0,rough=.5,coat=0,em=0,emc=None,bump=0,bs=60,var=0,**k):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=P(m) if any(x.type=="BSDF_PRINCIPLED" for x in m.node_tree.nodes) else m.node_tree.nodes.new("ShaderNodeBsdfPrincipled"); I=b.inputs
    I["Base Color"].default_value=(*c,1); I["Metallic"].default_value=metal; I["Roughness"].default_value=rough; I["Coat Weight"].default_value=coat; I["Coat Roughness"].default_value=.04
    if em: I["Emission Color"].default_value=(*(emc or c),1); I["Emission Strength"].default_value=em
    for a,v in k.items(): I[a.replace("_"," ")].default_value=v
    N=m.node_tree.nodes; K=m.node_tree.links.new
    if bump or var:
        g=N.new("ShaderNodeNewGeometry"); t=N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=bs; t.inputs["Detail"].default_value=5; K(g.outputs["Position"],t.inputs["Vector"])
        if bump: u=N.new("ShaderNodeBump"); u.inputs["Strength"].default_value=bump; u.inputs["Distance"].default_value=.002; K(t.outputs[0],u.inputs["Height"]); K(u.outputs[0],I["Normal"])
        if var: r=N.new("ShaderNodeMapRange"); r.inputs[3].default_value=max(.02,rough-var); r.inputs[4].default_value=rough+var; t2=N.new("ShaderNodeTexNoise"); t2.inputs["Scale"].default_value=bs*.05; t2.inputs["Detail"].default_value=6; K(g.outputs["Position"],t2.inputs["Vector"]); K(t2.outputs[0],r.inputs[0]); K(r.outputs[0],I["Roughness"])
    return m
def pane(n,tint,refl=.12,rough=.0): # architectural glass: clear face-on, mirror-like at an angle
    m=bpy.data.materials.new(n); m.use_nodes=True; N=m.node_tree.nodes; N.clear(); K=m.node_tree.links.new; o=N.new("ShaderNodeOutputMaterial"); x=N.new("ShaderNodeMixShader"); t=N.new("ShaderNodeBsdfTransparent"); t.inputs[0].default_value=(*tint,1); g=N.new("ShaderNodeBsdfGlossy"); g.inputs[0].default_value=(.92,.96,1,1); g.inputs["Roughness"].default_value=rough; f=N.new("ShaderNodeLayerWeight"); f.inputs[0].default_value=.35; r=N.new("ShaderNodeMapRange"); r.inputs[3].default_value=refl; r.inputs[4].default_value=1; K(f.outputs["Fresnel"],r.inputs[0]); K(r.outputs[0],x.inputs[0]); K(t.outputs[0],x.inputs[1]); K(g.outputs[0],x.inputs[2]); K(x.outputs[0],o.inputs[0]); return m
def tiles(n,c1,c2,joint,w,h,rough,mort=.004,off=0.,bump=.5): # large-format stone, every slab slightly different
    m=mat(n,c1,0,rough); N=m.node_tree.nodes; K=m.node_tree.links.new; I=P(m).inputs; g=N.new("ShaderNodeNewGeometry"); b=N.new("ShaderNodeTexBrick"); b.offset=off; b.inputs["Color1"].default_value=(*c1,1); b.inputs["Color2"].default_value=(*c2,1); b.inputs["Mortar"].default_value=(*joint,1); b.inputs["Scale"].default_value=1; b.inputs["Mortar Size"].default_value=mort; b.inputs["Mortar Smooth"].default_value=.1; b.inputs["Brick Width"].default_value=w; b.inputs["Row Height"].default_value=h; K(g.outputs["Position"],b.inputs["Vector"])
    t=N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=140; t.inputs["Detail"].default_value=4; K(g.outputs["Position"],t.inputs["Vector"]); t2=N.new("ShaderNodeTexNoise"); t2.inputs["Scale"].default_value=.9; t2.inputs["Detail"].default_value=7; K(g.outputs["Position"],t2.inputs["Vector"])
    x=N.new("ShaderNodeMix"); x.data_type="RGBA"; x.blend_type="OVERLAY"; x.inputs[0].default_value=.22; K(b.outputs["Color"],x.inputs[6]); K(t.outputs[0],x.inputs[7]); y=N.new("ShaderNodeMix"); y.data_type="RGBA"; y.blend_type="OVERLAY"; y.inputs[0].default_value=.28; K(x.outputs[2],y.inputs[6]); K(t2.outputs[0],y.inputs[7]); K(y.outputs[2],I["Base Color"])
    r=N.new("ShaderNodeMapRange"); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; r.inputs[3].default_value=rough-.12; r.inputs[4].default_value=rough+.12; K(t2.outputs[0],r.inputs[0]); K(r.outputs[0],I["Roughness"]); u=N.new("ShaderNodeBump"); u.invert=True; u.inputs["Strength"].default_value=bump; u.inputs["Distance"].default_value=.004; K(b.outputs["Fac"],u.inputs["Height"]); K(u.outputs[0],I["Normal"]); return m
STONE=tiles("stone",(.43,.405,.365),(.35,.33,.30),(.10,.10,.095),1.2,.6,.40,mort=.0035,off=.5); GRAN=tiles("granite",(.085,.09,.10),(.065,.07,.08),(.02,.02,.022),1.2,.6,.33); GRAPH=mat("graphite",(.028,.033,.042),.25,.34,bump=.25,bs=900,var=.07); STEEL=mat("steel",(.62,.63,.65),1,.26,var=.05); ALU=mat("alu",(.50,.52,.54),1,.36); DARK=mat("dark",(.012,.014,.018),.4,.42); WHITE=mat("white",(.74,.74,.73),0,.45,bump=.1,bs=200); BLACKG=mat("blackglass",(.006,.008,.012),0,.05,coat=1)
CU=mat("copper",(.90,.43,.23),1,.27); CUD=mat("copperdeep",(.42,.15,.07),1,.42); GOLD=mat("trace",(.1,.05,.02),0,.5,em=1.5,emc=(1,.62,.26)); WL=mat("whitelight",(.9,.95,1),0,.5,em=5,emc=(.86,.93,1)); GREEN=mat("green",(.2,.6,.2),0,.5,em=2.0,emc=(.42,1,.34)); WARM=mat("warm",(1,.85,.65),0,.5,em=3.5,emc=(1,.80,.56))
LAWN=mat("lawn",(.05,.085,.022),0,.9,var=.05,bs=20); SOIL=mat("soil",(.05,.035,.025),0,.95)
# ---------- light
def daylight(az,el=32,sun=6.2,sky=.74,hdr="kloofendal_48d_partly_cloudy_puresky",exposure=0.,col=(1,.86,.70),turn=0): # real sky for reflections; its own sun is clamped and replaced by one warm sun we can aim
    im=bpy.data.images.load(f"{A}/as/{hdr}.exr"); W=bpy.data.worlds.new("w"); S.world=W; N=W.node_tree.nodes; K=W.node_tree.links.new; bg=next((x for x in N if x.type=="BACKGROUND"),None) or N.new("ShaderNodeBackground"); ou=next((x for x in N if x.type=="OUTPUT_WORLD"),None) or N.new("ShaderNodeOutputWorld"); K(bg.outputs[0],ou.inputs[0]); e=N.new("ShaderNodeTexEnvironment"); e.image=im; m=N.new("ShaderNodeMapping"); c=N.new("ShaderNodeTexCoord"); m.inputs["Rotation"].default_value[2]=math.radians(turn); K(c.outputs["Generated"],m.inputs[0]); K(m.outputs[0],e.inputs[0])
    d=N.new("ShaderNodeMix"); d.data_type="RGBA"; d.blend_type="DARKEN"; d.inputs[0].default_value=1; d.inputs[7].default_value=(3,3,3,1); K(e.outputs[0],d.inputs[6]); K(d.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=sky; S.view_settings.exposure=exposure
    l=bpy.data.lights.new("sun","SUN"); l.energy=sun; l.color=col; l.angle=.012; o=link(bpy.data.objects.new("sun",l)); a,b=math.radians(az),math.radians(el); o.rotation_euler=Vector((math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b))).to_track_quat("Z","Y").to_euler()
def area(p,t,size,power,col=(1,1,1),sy=None):
    l=bpy.data.lights.new("a","AREA"); l.energy=power; l.color=col; l.size=size
    if sy: l.shape="RECTANGLE"; l.size_y=sy
    o=link(bpy.data.objects.new("a",l)); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat("-Z","Y").to_euler(); o.visible_camera=False; return o
def camera(p,t,lens,focus=None,f=5.6,roll=0): # lens values match the film (24 mm tall sensor)
    c=bpy.data.cameras.new("c"); o=link(bpy.data.objects.new("c",c)); S.camera=o; c.sensor_fit="VERTICAL"; c.sensor_height=24; c.lens=lens; c.clip_start=.01; c.clip_end=3000; o.location=p; o.rotation_euler=((Vector(t)-Vector(p)).to_track_quat("-Z","Y").to_matrix()@Matrix.Rotation(roll,3,"Z")).to_euler()
    if focus: c.dof.use_dof=True; c.dof.focus_distance=focus; c.dof.aperture_fstop=f
    return o
def render(out,w=540,spp=48):
    S.render.engine="CYCLES"; y=S.cycles; y.samples=spp; y.use_adaptive_sampling=True; y.adaptive_threshold=.02; y.use_denoising=True; y.max_bounces=8; y.transparent_max_bounces=160 if SH=="5" else 24; y.transmission_bounces=6; y.glossy_bounces=5; y.diffuse_bounces=3; y.sample_clamp_indirect=6; y.caustics_reflective=False; y.caustics_refractive=False; S.render.resolution_x=w; S.render.resolution_y=w*16//9; S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Medium High Contrast"; S.render.use_persistent_data=False; S.render.filepath=out; S.render.image_settings.file_format="PNG"; bpy.ops.render.render(write_still=True)
# ---------- free assets
def append(f):
    with bpy.data.libraries.load(f"{A}/bl/{f}.blend") as (a,b): b.objects=list(a.objects)
    return [o for o in b.objects if o]
def inst(src,x,y,z=0,s=1,r=0,sz=None): o=bpy.data.objects.new(src.name,src.data); link(o); o.location=(x,y,z); o.scale=(s,s,sz or s); o.rotation_euler=(0,0,r); return o
TREES={}
def tree(k,x,y,s,r,z=0):
    if k not in TREES:
        TREES[k]=append(k)[0]
        for m in TREES[k].data.materials:
            if "lea" in m.name or k=="tree_small_02" and "branch" in m.name: # let sunlight pass through the leaves
                N=m.node_tree.nodes; K=m.node_tree.links.new; I=P(m).inputs["Base Color"]
                if I.links: q=I.links[0].from_socket; g=N.new("ShaderNodeMix"); g.data_type="RGBA"; g.blend_type="MULTIPLY"; g.clamp_result=False; g.inputs[0].default_value=1; g.inputs[7].default_value=(2.3,2.2,1.5,1); K(q,g.inputs[6]); K(g.outputs[2],I)
    return inst(TREES[k],x,y,z,s,r)
CLIPZ=[]
def car(x=0,spin=0.,clip=None,lights=6.,brake=1.2):
    O=append("car"); root=link(bpy.data.objects.new("car",None))
    for o in O: link(o)
    D={o.name.split(".")[0]:o for o in O}
    for s in"LR": D["WheelFront"+s].rotation_quaternion=D["WheelRear"+s].rotation_quaternion
    for n in("License Plate","InteriorSteeringEmblem"): D[n].hide_render=True
    for im in bpy.data.images:
        if im.name.startswith("Tireside_N"): # flatten the embossed logos on the tyre wall
            w,h=im.size; q=np.empty(w*h*4,np.float32); im.pixels.foreach_get(q); q=q.reshape(h,w,4); a=slice(int(.33*h),int(.68*h)); flat=np.array([.502,.502,1,1],np.float32); q[a,:int(.10*w)]=flat; q[a,int(.925*w):]=flat; im.pixels.foreach_set(q.ravel()); im.update()
        if im.name.startswith("Tireside_C"): im.pixels.foreach_set(np.tile(np.array([.115,.115,.115,1],np.float32),im.size[0]*im.size[1])); im.update()
        if im.name.startswith("Dash_E"): im.pixels.foreach_set(np.tile(np.array([0,0,0,1],np.float32),im.size[0]*im.size[1])); im.update() # petrol-car gauges removed
        if "Khronos" in im.name: im.pixels.foreach_set(np.tile(np.array([0,0,0,1],np.float32),im.size[0]*im.size[1])); im.update() # the Khronos logo is not part of the licence: removed
    def paint(n,c,me,ro,coat=1,flat=True):
        m=bpy.data.materials[n]; I=P(m).inputs
        for s_ in("Base Color",)+(("Normal",) if flat else ()):
            for l in list(I[s_].links): m.node_tree.links.remove(l)
        I["Base Color"].default_value=(*c,1); I["Metallic"].default_value=me; I["Roughness"].default_value=ro; I["Coat Weight"].default_value=coat; I["Coat Roughness"].default_value=.015
    paint("Paint 1 Carmine",(.66,.69,.72),.55,.30); paint("Paint 2 Carmine",(.012,.016,.024),.3,.22); paint("Interior 3 Carmine",(.40,.38,.35),0,.55,0,False); paint("Brake",(.62,.27,.13),.8,.3,.5) # pearl silver, near-black glass and trim: the identity of the film's first car
    for n,c,e in(("Headlight",(.86,.93,1),lights),("Brakelight",(1,.03,.02),brake)):
        I=P(bpy.data.materials[n]).inputs; [bpy.data.materials[n].node_tree.links.remove(l) for l in list(I["Emission Color"].links)]; I["Emission Color"].default_value=(*c,1); I["Emission Strength"].default_value=e
    bpy.context.view_layer.update()
    zmin=min((o.matrix_world@v.co).z for o in O if o.type=="MESH" and o.parent and o.parent.name.startswith("WheelRearL") and len(o.data.polygons)==504 for v in o.data.vertices)
    for o in O:
        if not o.parent: o.parent=root
    root.rotation_euler=(0,0,-math.pi/2); root.location=(x,0,-zmin+.001); print("tyre bottom",zmin)
    if clip: # visual section: inside the box the body is not drawn, everything else stays solid and opaque
        lo,hi=clip
        for m in {s.material for o in O if o.type=="MESH" and not o.parent.name.startswith("Wheel") for s in o.material_slots if s.material}:
            N=m.node_tree.nodes; K=m.node_tree.links.new; ou=next(q for q in N if q.type=="OUTPUT_MATERIAL"); l=ou.inputs[0].links[0].from_socket; g=N.new("ShaderNodeNewGeometry"); sp=N.new("ShaderNodeSeparateXYZ"); K(g.outputs["Position"],sp.inputs[0]); cur=None
            for i in range(3):
                for op,v in(("GREATER_THAN",lo[i]),("LESS_THAN",hi[i])):
                    q=N.new("ShaderNodeMath"); q.operation=op; K(sp.outputs[i],q.inputs[0]); q.inputs[1].default_value=v; (CLIPZ.append(q) if (i,op)==(2,"LESS_THAN") else 0)
                    if cur: z=N.new("ShaderNodeMath"); z.operation="MULTIPLY"; K(cur,z.inputs[0]); K(q.outputs[0],z.inputs[1]); cur=z.outputs[0]
                    else: cur=q.outputs[0]
            t=N.new("ShaderNodeBsdfTransparent"); x_=N.new("ShaderNodeMixShader"); K(cur,x_.inputs[0]); K(l,x_.inputs[1]); K(t.outputs[0],x_.inputs[2]); K(x_.outputs[0],ou.inputs[0])
    return root
# ---------- the cable: one product from first shot to last. 38 mm bundle of fine copper strands with a faint light between them
CR=.019
def cable(p,up=(0,0,1),r=CR,ns=26,pitch=.34,name="cable",k=6,trace=3,ferr=()): # p: evenly spaced path
    t,a,b=frame(p,up); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]); sr=r*math.sin(math.pi/ns)/(1+math.sin(math.pi/ns))*1.10; R=r-sr; ph=2*np.pi*s/pitch; L=[];G=[]
    for i in range(ns):
        q=ph+2*np.pi*i/ns; c=p+(np.cos(q)*R)[:,None]*a+(np.sin(q)*R)[:,None]*b; L.append(sweep(c,a,b,sr,k))
    for i in range(trace):
        q=ph+2*np.pi*(int(i*ns/trace)+.5)/ns; c=p+(np.cos(q)*(R+sr*.18))[:,None]*a+(np.sin(q)*(R+sr*.18))[:,None]*b; G.append(sweep(c,a,b,sr*.34,5))
    mesh(name,*merge(L),CU,True); mesh(name+"core",*sweep(p,a,b,R*.93,14),CUD,True)
    if trace: mesh(name+"trace",*merge(G),GOLD,True)
def even(p,d):
    p=np.asarray(p,float); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]); u=np.arange(0,s[-1],d); return np.stack([np.interp(u,s,p[:,i]) for i in range(3)],1)
R0,PT,TN=.262,.0415,8 # inner radius, pitch, turns
def spiral(n,z,a0=0.,d=.0035,sgn=1): th=np.linspace(0,2*np.pi*n,int(n*900)); r=R0+PT*th/(2*np.pi); return np.stack([r*np.cos(a0+sgn*th),r*np.sin(a0+sgn*th),np.full_like(th,z)],1)
RO=R0+PT*TN+CR
# ---------- charging platform: flush in the paving, steel frame, ceramic deck, copper tray under a flat cover
def platform(cover=True,ring=WL,recess=.075,section=False):
    Lx,Ly=2.75,1.22; H=.62 if section else .30; TR=RO+.045
    q=np.linspace(0,2*np.pi,256,endpoint=False); sq=np.stack([np.clip(np.cos(q)*9,-1,1)*Lx,np.clip(np.sin(q)*9,-1,1)*Ly],1) # deck with a true circular opening
    k=np.minimum(Lx/np.maximum(abs(np.cos(q)),1e-9),Ly/np.maximum(abs(np.sin(q)),1e-9)); ou=np.stack([np.cos(q)*k,np.sin(q)*k],1); ca=math.atan2(Ly,Lx)
    for c in(ca,math.pi-ca,math.pi+ca,2*math.pi-ca): i=int(round(c/(2*math.pi)*256))%256; ou[i]=(math.copysign(Lx,math.cos(c)),math.copysign(Ly,math.sin(c)))
    inn=np.stack([np.cos(q)*TR,np.sin(q)*TR],1); z=.006; v=np.concatenate([np.c_[inn,np.full(256,z)],np.c_[ou,np.full(256,z)]]); i=np.arange(256); j=(i+1)%256; mesh("deck",v,np.stack([i,256+i,256+j,j],1),GRAPH)
    e=.022; boxes([((0,s*(Ly+e/2),-.02),(2*Lx+2*e,e,.06)) for s in(-1,1)]+[((s*(Lx+e/2),0,-.02),(e,2*Ly,.06)) for s in(-1,1)],STEEL,.003,"rim")
    for s in(-1,1): boxes([((0,s*(Ly-.10),.0065),(2*Lx-.34,.012,.004))],ring,0,"guide"); boxes([((x,s*(Ly-.10),.0062),(.06,.05,.003)) for x in(-Lx+.12,Lx-.12)],STEEL,.001)
    g=.004; boxes([((x,s*(Ly/2+TR/2),.0063),(g,Ly-TR-.02 if abs(x)<TR else Ly*2,.0012)) for x in(0,) for s in(-1,1)]+[((s*x,0,.0063),(g,2*Ly,.0012)) for x in(.98,1.86) for s in(-1,1)],DARK) # panel joints
    boxes([((s*2.32+dx,y,.0064),(.012,.16,.0016)) for s in(-1,1) for dx in np.arange(-.12,.13,.03) for y in(-.55,.55)],DARK) # drainage and air slots
    q8=[(sx*x,sy*(Ly-.045)) for x in(.06,.92,1.04,1.80,1.92,2.69) for sx in(-1,1) for sy in(-1,1)]
    for x,y in q8: lathe([(1e-4,.0085),(.008,.0085),(.010,.006)],STEEL,24,(x,y,0),"bolt")
    lathe([(TR-.012,.006),(TR-.012,.010),(TR+.030,.010),(TR+.034,.006)],STEEL,256,name="collar"); lathe([(TR-.012,.010),(TR-.012,-recess)],ALU,256,name="wall")
    lathe([(TR+.045,.0075),(TR+.055,.0075)],ring,256,name="light")
    disc(TR,-recess,FER)
    boxes([((math.cos(a)*(R0+RO)/2,math.sin(a)*(R0+RO)/2,-recess+.0045),(RO-R0+.03,.004,.002)) for a in()] or [((0,0,-recess-.05),(.01,.01,.01))],DARK)
    if cover:
        lathe([(1e-4,.0105),(TR-.020,.0105),(TR-.016,.008)],CERAM,256,name="cover")
        for r in(.10,.262,.62): lathe([(r,.0112),(r+.0035,.0112)],ALU if r!=.62 else ring,256,name="inlay")
        for k_ in range(24): a=k_*math.pi/12; boxes([((0,0,0),(.11,.0025,.0012))],ALU,0,"tick",Matrix.Rotation(a,4,"Z")@Matrix.Translation((.53,0,.0110)))
def ferr(): # ferrite tiles
    m=tiles("ferrite",(.020,.021,.024),(.026,.027,.030),(.004,.004,.005),.10,.10,.48,mort=.0025); return m
FER=ferr(); CERAM=mat("ceramic",(.032,.040,.054),.1,.20,coat=.6,bump=.12,bs=700)
def coil(z,turns=TN,a0=0.,up=1,name="coil",sgn=1,ns=22,trace=0): p=even(spiral(turns,z,a0,sgn=sgn),.0045); cable(p,(0,0,up),ns=ns,pitch=.22,name=name,trace=trace); return p
# ---------- campus
def pvpanels(L,name="pv"): # L: (M) one module 1.13 x 2.05 m, cell grid modelled as busbars on dark cells
    cells=PVC(); V=boxes([((0,0,0),(1.10,2.02,.006))],cells,0,name+"g"); F=boxes([((sx*.558,0,0),(.022,2.05,.038)) for sx in(-1,1)]+[((0,sy*1.018,0),(1.13,.022,.038)) for sy in(-1,1)],ALU,.002,name+"f")
    for o in(V,F):
        for M in L: i=link(bpy.data.objects.new(o.name,o.data)); [setattr(i.modifiers.new("b","BEVEL"),"width",.002)] if o is F else 0; i.matrix_world=M
        o.hide_render=True
_pv=None
def PVC(): # monocrystalline cells: object coordinates, half-cut cells, fine silver busbars
    global _pv
    if _pv: return _pv
    m=mat("pvcell",(.006,.012,.032),0,.32,coat=.35); N=m.node_tree.nodes; K=m.node_tree.links.new; c=N.new("ShaderNodeTexCoord"); 
    def br(w,h,mo,c1,c2,mc):
        b=N.new("ShaderNodeTexBrick"); b.offset=0; mp=N.new("ShaderNodeMapping"); mp.inputs["Location"].default_value=(.546,1.005,0); K(c.outputs["Object"],mp.inputs[0]); K(mp.outputs[0],b.inputs["Vector"]); b.inputs["Scale"].default_value=1; b.inputs["Brick Width"].default_value=w; b.inputs["Row Height"].default_value=h; b.inputs["Mortar Size"].default_value=mo; b.inputs["Mortar Smooth"].default_value=0
        for n,v in(("Color1",c1),("Color2",c2),("Mortar",mc)): b.inputs[n].default_value=(*v,1)
        return b
    a=br(.182,.0915,.0022,(.006,.016,.060),(.009,.024,.085),(.30,.33,.38)); f=br(.0182,9,.0007,(0,0,0),(0,0,0),(1,1,1)); x=N.new("ShaderNodeMix"); x.data_type="RGBA"; K(f.outputs["Color"],x.inputs[0]); K(a.outputs["Color"],x.inputs[6]); x.inputs[7].default_value=(.22,.26,.33,1); K(x.outputs[2],P(m).inputs["Base Color"]); _pv=m; return m
def solar_table(x,y,cols=4,tilt=24,z=1.0,rot=0.): # ground-mounted table of 2 x cols modules on steel legs, facing local -y
    t=math.radians(tilt); M0=Matrix.Translation((x,y,0))@Matrix.Rotation(rot,4,"Z"); B=M0@Matrix.Translation((0,0,z))@Matrix.Rotation(t,4,"X"); pvpanels([B@Matrix.Translation(((i-(cols-1)/2)*1.15,j*1.035,0)) for i in range(cols) for j in(-1,1)])
    w=cols*1.15; boxes([((0,j,-.055),(w,.05,.07)) for j in(-1.5,-.5,.5,1.5)],ALU,0,"rail",B); boxes([((sx*(w/2-.7),0,-.12),(.07,3.6,.09)) for sx in(-1,1)],STEEL,0,"beam",B); L=[]
    for sx in(-1,1):
        for yy in(-1.05,1.05): h=z+math.sin(t)*yy-.13; L+=[((sx*(w/2-.7),yy*math.cos(t),h/2),(.09,.09,h)),((sx*(w/2-.7),yy*math.cos(t),.02),(.24,.24,.04))]
    boxes(L,STEEL,.004,"legs",M0)
def building(M,w,d,fl,fh=4.3,seed=1,solar=True): # curtain wall facing local -y, real floors and light behind the glass
    g=np.random.default_rng(seed); O=[]; h=fl*fh; bay=1.6; n=int(w/bay); w=n*bay; GL=GLASS
    O.append(boxes([((0,d/2,k*fh+fh-.22),(w,d-.5,.36)) for k in range(fl)]+[((0,d-.3,h/2),(w,.5,h))]+[((s*(w/2-.15),d/2,h/2),(.3,d-.5,h)) for s in(-1,1)],WHITE)) # slabs, back and side walls
    O.append(boxes([((x,3.4,h/2),(.5,.5,h)) for x in np.arange(-w/2+4,w/2-2,8)],WHITE)); O.append(boxes([((x,7.5,k*fh+1.9),(g.uniform(2,6),.2,3.4)) for k in range(fl) for x in np.arange(-w/2+4,w/2-3,7.3) if g.random()<.75],INNER))
    O.append(boxes([((x,y,k*fh+fh-.45),(3.6,.10,.03)) for k in range(fl) for x in np.arange(-w/2+3,w/2-2,4.8) for y in(2.2,4.6) if g.random()<.85],WARM))
    V=[];F=[]
    for k in range(fl):
        for i in range(n): # each pane is a separate plate, tilted by a hair, so reflections break up as on a real facade
            x=-w/2+i*bay; a,b=g.normal(0,.0035,2); y0=0; c=[(x+.03,y0-a-b,k*fh+.05),(x+bay-.03,y0+a-b,k*fh+.05),(x+bay-.03,y0+a+b,k*fh+fh-.75),(x+.03,y0-a+b,k*fh+fh-.75)]; F.append([len(V)+q for q in range(4)]); V+=c
    O.append(mesh("panes",V,F,GL)); O.append(boxes([((-w/2+i*bay,-.04,h/2),(.055,.20,h)) for i in range(n+1)]+[((0,-.02,k*fh+.03),(w,.12,.06)) for k in range(fl)],FRAMEM))
    O.append(boxes([((0,-.02,k*fh+fh-.36),(w,.10,.70)) for k in range(fl)],SPAN)) # solar glass spandrels
    O.append(boxes([((0,-.75,k*fh+fh+.0),(w+1.2,1.7,.16)) for k in range(fl)],WHITE,.02)) # sun shelves
    O.append(boxes([((-w/2+i*bay*2+bay,-.9,k*fh+fh/2-.05),(.05,.42,fh-.25)) for k in range(1,fl) for i in range(n//2) if (i//4+k)%3],FINM)) # vertical fins in groups
    O.append(boxes([((0,d/2-.6,h+.25),(w+2.4,d+2.6,.5))],WHITE,.03))
    if solar: O.append(boxes([((x,y,h+1.15),(2.2,3.6,.05),0,math.radians(16)) for x in np.arange(-w/2+2,w/2-1,2.4) for y in np.arange(2,d-2,4.4)],SPAN)); O.append(boxes([((x,y,h+.75),(.08,.08,.8)) for x in np.arange(-w/2+2,w/2-1,4.8) for y in np.arange(2,d-2,4.4)],STEEL))
    bpy.context.view_layer.update()
    for o in O: o.matrix_world=M@o.matrix_world
GLASS=pane("pane",(.50,.60,.62),.20); FRAMEM=mat("frame",(.10,.105,.115),.8,.38); SPAN=mat("span",(.008,.018,.05),.4,.12,coat=1); FINM=mat("fin",(.60,.56,.50),.9,.38); INNER=mat("inner",(.42,.33,.24),0,.6)
_g={}
def grass(x0,x1,y0,y1,dens=9000,h=.055): # real blades, one 1.5 m patch reused
    if "g" not in _g:
        n=int(dens*2.25); p=rng.uniform(-.75,.75,(n,2)); a=rng.uniform(0,2*np.pi,n); hh=h*rng.uniform(.5,1.25,n); w=.0022; d=np.stack([np.cos(a),np.sin(a)],1); l=rng.normal(0,.022,(n,2)); v=np.zeros((n,3,3)); v[:,0,:2]=p-d*w; v[:,1,:2]=p+d*w; v[:,2,:2]=p+l; v[:,2,2]=hh; o=mesh("blades",v,np.arange(3*n).reshape(-1,3),BLADE); o.hide_render=True; _g["g"]=o
    boxes([(((x0+x1)/2,(y0+y1)/2,.02),(x1-x0,y1-y0,.10))],LAWN); c=.07; boxes([(((x0+x1)/2,y,.03),(x1-x0+2*c,c,.14)) for y in(y0-c/2,y1+c/2)]+[((x,(y0+y1)/2,.03),(c,y1-y0,.14)) for x in(x0-c/2,x1+c/2)],CONCR,.006)
    for x in np.arange(x0+.75,x1-.74,1.5):
        for y in np.arange(y0+.75,y1-.74,1.5): inst(_g["g"],x,y,.07,1,rng.integers(4)*math.pi/2)
BLADE=mat("blade",(.075,.15,.028),0,.55,Transmission_Weight=0.); CONCR=mat("concr",(.52,.51,.49),0,.6,bump=.3,bs=250); LEAF=mat("leaf",(.045,.10,.022),0,.42)
def hedge(x0,x1,y,h=.75,w=.6,z=.05,along="x"): # clipped hedge
    if "h" not in _g:
        n=15000; p=rng.uniform(-.5,.5,(n,3)); ax=rng.integers(0,3,n); sg=rng.choice([-1,1],n); p[np.arange(n),ax]=sg*(.5-rng.random(n)**2*.12); p=p*np.array([1.0,1,1]); nr=rng.normal(size=(n,3)); nr[np.arange(n),ax]+=sg*1.2; nr/=np.linalg.norm(nr,axis=1)[:,None]; a=np.cross(nr,rng.normal(size=(n,3))); a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(nr,a); s=.021*rng.uniform(.7,1.3,n)[:,None]; P0=p*np.array([1,w,h]); v=np.stack([P0-a*s,P0+b*s*.55,P0+a*s,P0-b*s*.55],1); o=mesh("hedge",v,np.arange(4*n).reshape(-1,4),LEAF); o.hide_render=True; _g["h"]=o; _g["hc"]=boxes([((0,0,0),(1.0,w*.86,h*.88))],mat("hcore",(.012,.025,.008),0,.9)); _g["hc"].hide_render=True
    for q in np.arange(x0+.5,x1,.98):
        for k in("h","hc"): inst(_g[k],*((q,y) if along=="x" else (y,q)),z+h/2,1,0 if along=="x" else math.pi/2)
def paving(): 
    boxes([((0,0,-.35),(900,900,.7))],STONE,0,"ground")
def paving_open(Lx=2.75,Ly=1.22): # paving with a true opening for the platform
    a,b=Lx+.02,Ly+.02; X=450.; mesh("ground",[(-X,-X,0),(X,-X,0),(X,-b,0),(-X,-b,0),(-X,b,0),(X,b,0),(X,X,0),(-X,X,0),(-a,-b,0),(-a,b,0),(a,-b,0),(a,b,0)],[(0,1,2,3),(4,5,6,7),(3,8,9,4),(10,2,5,11)],STONE)
def post(x,y,r=0): # slim station post with one status light
    M=Matrix.Translation((x,y,0))@Matrix.Rotation(r,4,"Z"); boxes([((0,0,.62),(.26,.10,1.24))],WHITE,.02,"post",M); boxes([((0,-.052,.86),(.20,.006,.56))],BLACKG,.004,"postg",M); boxes([((0,-.056,.70),(.12,.003,.008))],GREEN,0,"postl",M); boxes([((0,0,.015),(.36,.20,.03))],STEEL,.004,"postb",M)

# ---------- storage hall: x from HX0 to HX1, corridor along x
HX0,HX1=-45.,-12.
PITCH=2.62; BACK=Matrix.Translation((0,.075,0))
def cabinet(x,sd,level=.62): # battery energy-storage unit: heavy steel housing, 3 x 2 large modules with their cells and copper links in view, one battery-shaped level gauge
    M=Matrix.Translation((x,sd*1.28,0))@Matrix.Rotation(0 if sd>0 else math.pi,4,"Z") # front faces local -y
    W=2.46; boxes([((s*(W/2-.055),.44,1.17),(.11,.92,2.26)) for s in(-1,1)]+[((0,.44,z),(W,.92,.13)) for z in(.17,2.235)]+[((0,.58,1.2),(W-.1,.64,2.0)),((.575,.40,1.2),(.07,.80,2.0))],CAB,.016,"cab",M); boxes([((0,.47,.05),(W-.08,.84,.10))],DARK,.004,"plinth",M)
    boxes([((s*(W/2-.055),-.024,z),(.034,.014,.034)) for s in(-1,1) for z in(.3,.9,1.5,2.1)],STEEL,.004,"bolt",M)
    B=lambda L,m,b,n: boxes(L,m,b,n,M@BACK); body=[];lid=[];rib=[];foot=[];neg=[];pos=[];mark=[];bar=[];hv=[];col=[]; mw,mh=.76,.62
    boxes([((-.28,.40,1.165),(1.70,.80,.13)),((-.283,.40,1.2),(.075,.80,2.0)),((.575,.40,1.2),(.07,.80,2.0))],CAB,.012,"bays",M) # every battery block sits in its own closed bay
    boxes([((-.28,.255,z),(1.66,.01,.90)) for z in(.70,1.70)],BAYB,0,"bayback",M); boxes([((cx,.05,z),(.62,.03,.014)) for cx in(-.71,.135) for z in(1.093,2.163)],BAYL,0,"baylight",M)
    for cx in(-.71,.135):
        for z0 in(.245,1.24):
            body.append(((cx,.10,z0+mh/2),(mw,.30,mh))); lid.append(((cx,.10,z0+mh+.012),(mw+.016,.316,.05))); foot.append(((cx,.10,z0+.022),(mw+.016,.316,.044)))
            rib+=[((cx+d,-.054,z0+.195),(.052,.016,.23)) for d in np.linspace(-.29,.29,6)]
            for sx,L_ in((-1,neg),(1,pos)): col.append(((cx+sx*.235,.02,z0+mh+.048),(.135,.13,.03))); L_.append(((cx+sx*.235,.02,z0+mh+.088),(.075,.075,.07)))
            mark+=[((cx+.235,-.056,z0+.465),(.165,.012,.040)),((cx+.235,-.056,z0+.465),(.040,.012,.165)),((cx-.235,-.056,z0+.465),(.165,.012,.040))]
    for z0 in(.245,1.24): bar.append(((-.2875,.02,z0+mh+.132),(.47,.050,.018))); hv.append(((.135+.36,.02,z0+mh+.132),(.32,.034,.024)))
    B(body,CELL,.028,"body"); B(lid,LID,.012,"lid"); B(foot,LID,.008,"foot"); B(rib,CELL,.010,"rib"); B(col,DARK,.006,"collar"); B(neg,ALU,.012,"neg"); B(pos,REDP,.012,"pos"); B(mark,MARK,.003,"mark"); B(bar,CUF,.004,"bar"); B(hv,ORANGE,.008,"hv")
    boxes([((.86,.030,1.20),(.50,.05,1.93))],CABD,.012,"gdoor",M); boxes([((.86,.002,1.36),(.36,.022,.98)),((.86,.002,1.88),(.15,.022,.07))],STEEL,.018,"gframe",M); boxes([((.86,-.010,1.36),(.30,.008,.92))],BLACKG,.006,"gauge",M)
    n=8; bx=lambda k:((.86,-.0155,.965+k*.113),(.235,.003,.092)); boxes([bx(k) for k in range(n) if (k+.5)/n<=level],LEVEL,0,"lvl",M); boxes([bx(k) for k in range(n) if (k+.5)/n>level],LEVOFF,0,"lvo",M)
    boxes([((.86,-.005,.60),(.026,.034,.30))],STEEL,.006,"handle",M); o=mesh("hvsign",[(.78,-.0,.33),(.94,-.0,.33),(.86,-.0,.468)],[(0,1,2)],YEL); o.matrix_world=M
    boxes([((0,.50,2.36),(.40,.34,.16))],DARK,.01,"stub",M); boxes([((dx,.50,2.52),(.05,.10,.20)) for dx in(-.12,0,.12)],CUF,.004,"drop",M)
CELL=mat("cell",(.030,.088,.20),.1,.42,coat=.35,var=.05); ORANGE=mat("hvorange",(.62,.17,.03),0,.45,coat=.2); REDP=mat("positive",(.60,.035,.02),0,.4); MARK=mat("mark",(.80,.82,.84),0,.5); LID=mat("lid",(.42,.45,.48),.3,.4); BAYB=mat("bayback",(.20,.23,.27),.2,.6); BAYL=mat("baylight",(1,1,1),0,.5,em=3,emc=(1,.97,.92)); YEL=mat("hvyellow",(.85,.55,.03),0,.5)
CUF=mat("busbar",(.80,.40,.23),1,.27,var=.06)
CAB=mat("cab",(.050,.066,.092),.5,.38,var=.05); CABD=mat("cabdoor",(.40,.425,.45),.55,.36,coat=.15,var=.05); LEVEL=mat("level",(.1,.3,.1),0,.4,em=1.25,emc=(.52,1,.46)); LEVOFF=mat("leveloff",(.03,.05,.04),0,.3)
def hall(front=True,inside=True):
    L=HX1-HX0; xc=(HX0+HX1)/2; FL=tiles("hallfloor",(.17,.185,.205),(.15,.165,.185),(.05,.05,.055),2.0,1.2,.24,mort=.003,bump=.2); PW=mat("hallwall",(.70,.71,.71),0,.5,bump=.1,bs=150)
    boxes([((xc,0,.0005),(L,6.0,.004))],FL,0,"hallfloor"); boxes([((xc,s*2.75,1.8),(L,.3,3.6)) for s in(-1,1)]+[((xc,0,3.75),(L,5.8,.3))],PW,0,"hallshell")
    boxes([((xc,s*.62,.0035),(L,.03,.002)) for s in(-1,1)],STEEL,0,"track")
    for x in np.arange(HX0+2.2,HX1-1.4,PITCH):
        for s in(-1,1): cabinet(x,s)
    boxes([((xc,s*(1.66+k*.12),2.66),(L-1,.045,.11)) for s in(-1,1) for k in range(3)],CUF,.004,"busbars"); boxes([((x,s*1.78,2.60),(.10,.46,.05)) for x in np.arange(HX0+1.4,HX1,PITCH) for s in(-1,1)],DARK,.004,"insul"); boxes([((x,s*(1.78+q),3.1),(.02,.02,1.0)) for x in np.arange(HX0+1.4,HX1,PITCH) for s in(-1,1) for q in(-.2,.2)],STEEL,0,"hang")
    boxes([((x,0,3.50),(.16,5.2,.24)) for x in np.arange(HX0+1.4,HX1,3.24)],CONCR,.01,"beam")
    boxes([((x,s*.55,3.36),(2.3,.10,.04)) for x in np.arange(HX0+3.0,HX1-1,3.24) for s in(-1,1)],mat("ceil",(1,1,1),0,.5,em=7,emc=(1,.97,.93)),0,"lights")
    if inside:
        for x in np.arange(HX0+3.0,HX1-1,6.48): area((x,0,3.3),(x,0,0),3,70,(1,.97,.93),1.6)
    hall_fronts(((HX0,-1),(HX1,1)))
def hall_fronts(L_):
    for x,s_ in L_: # fronts: white portal, curtain wall with solar spandrels
        W=13.; H=7.6; O=[(x+s_*.0,s*(1.75+(W-1.75)/2),H/2) for s in(-1,1)]
        n=6; bw=(W-1.95)/n
        for s in(-1,1):
            V=[];F=[]
            for i in range(n):
                for k in range(3): a,b=rng.normal(0,.003,2); y0=s*(1.95+i*bw+.04); y1=s*(1.95+(i+1)*bw-.04); z0=.1+k*2.5; F.append([len(V)+q for q in range(4)]); V+=[(x+s_*(.05)-a-b,y0,z0),(x+s_*.05+a-b,y1,z0),(x+s_*.05+a+b,y1,z0+1.75),(x+s_*.05-a+b,y0,z0+1.75)]
            mesh("hp",V,F,GLASSD)
        boxes([((x+s_*.05,s*(1.95+i*bw),H/2),(.22,.07,H)) for s in(-1,1) for i in range(n+1)],FRAMEM,0,"hm"); boxes([((x+s_*.06,s*(1.95+(W-1.95)/2),.1+k*2.5+2.12),(.10,W-1.95,.70)) for s in(-1,1) for k in range(3)]+[((x+s_*.06,0,H/2+2.3),(.1,3.9,2.9))],SPAN,0,"hs")
        boxes([((x+s_*.45,s*1.75,1.85),(1.5,.40,3.7)) for s in(-1,1)]+[((x+s_*.45,0,3.72),(1.5,3.9,.40))],WHITE,.02,"portal"); boxes([((x+s_*.3,0,H+.2),(2.8,2*W+1.6,.45))],WHITE,.03,"roofedge")
        boxes([((x+s_*.45,s*1.54,1.75),(1.2,.02,3.4)) for s in(-1,1)],WL if 0 else WHITE,0,"reveal")
GLASSD=pane("paned",(.10,.13,.15),.24)
# ---------- field between the coils: a clear shell with a few thin, soft ripples that travel upwards
def field(z0,z1,r=.40,n=7,power=1.,base=.030):
    m=bpy.data.materials.new("field"); N=m.node_tree.nodes; N.clear(); K=m.node_tree.links.new; g=N.new("ShaderNodeNewGeometry"); sp=N.new("ShaderNodeSeparateXYZ"); K(g.outputs["Position"],sp.inputs[0]); r_=N.new("ShaderNodeMapRange"); r_.inputs[1].default_value=z0; r_.inputs[2].default_value=z1; K(sp.outputs[2],r_.inputs[0])
    def M(op,a,b=None):
        q=N.new("ShaderNodeMath"); q.operation=op
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: K(v,q.inputs[i])
        return q.outputs[0]
    h=r_.outputs[0]; an=M("ARCTAN2",sp.outputs[1],sp.outputs[0]); ph=M("ADD",M("POWER",h,.82),M("ADD",M("MULTIPLY",M("SINE",M("ADD",M("MULTIPLY",an,2),.6)),.007),M("MULTIPLY",M("SINE",M("ADD",M("MULTIPLY",an,5),2.)),.0025))); cs=M("ADD",M("MULTIPLY",M("COSINE",M("MULTIPLY",ph,2*math.pi*n)),.5),.5); w=M("ADD",M("POWER",cs,70.),M("MULTIPLY",M("POWER",cs,7.),.10)); lw=N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5; rim=M("ADD",M("MULTIPLY",M("POWER",lw.outputs["Facing"],1.6),.75),.22)
    env=M("POWER",M("SINE",M("MULTIPLY",M("ADD",M("MULTIPLY",h,.94),.03),math.pi)),.55); st=M("MULTIPLY",M("MULTIPLY",M("ADD",M("MULTIPLY",w,1.0*power),base),rim),env)
    e=N.new("ShaderNodeEmission"); e.inputs[0].default_value=(.45,1,.36,1); K(st,e.inputs[1]); t=N.new("ShaderNodeBsdfTransparent"); a=N.new("ShaderNodeAddShader"); K(e.outputs[0],a.inputs[0]); K(t.outputs[0],a.inputs[1]); o=N.new("ShaderNodeOutputMaterial"); K(a.outputs[0],o.inputs[0])
    q=np.linspace(0,1,160); lathe([(r+.075*math.sin(math.pi*x),z0+(z1-z0)*x) for x in q],m,256,name="field")

def waves(z0,z1,n=4,R0_=.50,R1_=.40): # wavefronts leaving the ground coil: soft domes, crisp on the leading (upper) face, fading behind; they rise towards the car
    for k in range(n):
        u=(k+.5)/n; zb=z0+(z1-z0)*(k+.12)/n; R=R0_+(R1_-R0_)*u; H=.080
        for j,(dz,st) in enumerate([(-.0035*q_,1. if q_==0 else .13*(1-q_/12)**1.4) for q_ in range(12)]):
            m=bpy.data.materials.new("wave"); N=m.node_tree.nodes; N.clear(); K=m.node_tree.links.new; g=N.new("ShaderNodeNewGeometry"); ln=N.new("ShaderNodeVectorMath"); ln.operation="LENGTH"; fl=N.new("ShaderNodeVectorMath"); fl.operation="MULTIPLY"; fl.inputs[1].default_value=(1/R,1/R,0); K(g.outputs["Position"],fl.inputs[0]); K(fl.outputs[0],ln.inputs[0])
            r=N.new("ShaderNodeMapRange"); r.interpolation_type="SMOOTHSTEP"; r.inputs[1].default_value=1.; r.inputs[2].default_value=.15; K(ln.outputs["Value"],r.inputs[0]); lw=N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5; p=N.new("ShaderNodeMath"); p.operation="POWER"; p.inputs[1].default_value=WP; K(lw.outputs["Facing"],p.inputs[0]); a=N.new("ShaderNodeMath"); a.operation="MULTIPLY"; K(p.outputs[0],a.inputs[0]); K(r.outputs[0],a.inputs[1]); b=N.new("ShaderNodeMath"); b.operation="MULTIPLY"; b.inputs[1].default_value=WS*st; K(a.outputs[0],b.inputs[0])
            e=N.new("ShaderNodeEmission"); e.inputs[0].default_value=(.45,1,.36,1); K(b.outputs[0],e.inputs[1]); t=N.new("ShaderNodeBsdfTransparent"); ad=N.new("ShaderNodeAddShader"); K(e.outputs[0],ad.inputs[0]); K(t.outputs[0],ad.inputs[1]); o=N.new("ShaderNodeOutputMaterial"); K(ad.outputs[0],o.inputs[0])
            q=np.linspace(1e-3,1,60); w=lathe([(R*x,zb+dz+H*(1-x*x)) for x in q],m,192,name="wave"); w.visible_shadow=False; w.visible_diffuse=False
WP,WS=13.,.62

# ---------- scene 3, rebuilt: a wide daylight hall with a few container-size battery units set at an angle, like machines on a floor, not cabinets in a row
def bess(x,y,rot,level=.62,flip=False): # 4.4 m wide, 2.75 m high, 2.1 m deep; front faces local -y
    M=Matrix.Translation((x,y,0))@Matrix.Rotation(rot,4,"Z"); W,H,D=4.4,2.55,2.1; z=.22; fx=-1 if flip else 1; b=lambda L,m,bev,n: boxes([((q[0][0]*fx,q[0][1],q[0][2]),q[1]) for q in L],m,bev,n,M)
    b([((0,D/2,.11),(W+.30,D+.30,.22))],CONCR,.02,"pad"); bx0,bx1=-W/2+.24,W/2-1.12; bw=bx1-bx0; cx=(bx0+bx1)/2; bh=H-.52
    # steel shell around one deep battery bay and a solid control end
    b([((-W/2+.12,D/2,z+H/2),(.24,D,H)),((W/2-.56,D/2,z+H/2),(1.12,D,H)),((cx,D/2,z+.13),(bw+.02,D,.26)),((cx,D/2,z+H-.13),(bw+.02,D,.26)),((cx,D/2+.45,z+H/2),(bw+.02,D-.9,H-.1))],SHELL,.035,"shell")
    b([((sx*(W/2-.05),sy,z+H/2),(.18,.18,H+.06)) for sx in(-1,1) for sy in(.05,D-.05)]+[((0,sy,zz),(W+.02,.14,.14)) for sy in(.03,D-.03) for zz in(z+.05,z+H-.03)],NAVYS,.02,"castings")
    b([((sx*(W/2+.012),D*(k+.5)/9,z+H/2),(.05,.10,H-.42)) for sx in(-1,1) for k in range(1,8)],SHELL,.015,"corrug")
    # four very large battery modules, two over two
    mw=(bw-.18)/2; mh=.70; body=[];lid=[];rib=[];pos=[];neg=[];mark=[];bar=[]
    for i in(0,1):
        X=bx0+.06+mw/2+i*(mw+.06)
        for z0 in(z+.30,z+.30+1.0):
            body.append(((X,.36,z0+mh/2),(mw,.52,mh))); lid+=[((X,.36,z0+mh),(mw+.012,.535,.07)),((X,.36,z0+.03),(mw+.012,.535,.06))]; rib+=[((X+d,.093,z0+.23),(.085,.022,.26)) for d in np.linspace(-mw*.38,mw*.38,6)]
            neg.append(((X-mw*.30,.24,z0+mh+.085),(.15,.15,.12))); pos.append(((X+mw*.30,.24,z0+mh+.085),(.15,.15,.12)))
            q=z0+.53; mark+=[((X+mw*.30,.092,q),(.20,.018,.050)),((X+mw*.30,.092,q),(.050,.018,.20)),((X-mw*.30,.092,q),(.20,.018,.050))]
    for z0 in(z+.30,z+1.30): bar.append(((cx,.24,z0+mh+.155),(mw*.40+.24,.09,.028)))
    b(body,CELL,.045,"body"); b(lid,LID,.018,"lid"); b(rib,CELL,.016,"rib"); b(neg,ALU,.02,"neg"); b(pos,REDP,.02,"pos"); b(mark,MARK,.004,"mark"); b(bar,CUF,.006,"bar"); b([((cx,.07,z+H-.275),(bw-.2,.05,.02))],BAYL,0,"baylight")
    # one large battery-shaped level on the solid end
    gx=W/2-.60; gz=z+1.42; b([((gx,-.012,gz),(.70,.05,1.30)),((gx,-.012,gz+.70),(.30,.05,.12))],NAVYS,.03,"gframe"); b([((gx,-.042,gz),(.58,.012,1.18))],BLACKG,.01,"gauge"); n=5; sg=lambda k:((gx,-.051,gz-.472+k*.236),(.48,.006,.196)); f=(level or 0)*n
    (b([sg(k) for k in range(n)],LVA,.004,"lvl") if level is None else (b([sg(k) for k in range(n) if k+.5<=f],LEVEL,.004,"lvl"),b([sg(k) for k in range(n) if k+.5>f],LEVOFF,.004,"lvo")))
    # roof: two cooling units with fans
    for rx in(-1.15,1.15):
        b([((rx,D/2,z+H+.17),(1.55,1.35,.30))],SHELL,.03,"cool"); b([((rx,D/2-.68,z+H+.17),(1.35,.02,.18))],DARK,.004,"grill")
        for q in(-.37,.37): o=lathe([(1e-4,.012),(.26,.012),(.28,.035),(.31,.035),(.31,-.01)],DARK,48,name="fan"); o.matrix_world=M@Matrix.Translation((rx+q,D/2,z+H+.32))
CEILN=mat("ceilnavy",(.17,.20,.245),0,.6); SHELL=mat("shell",(.66,.68,.69),.15,.38,coat=.15,var=.05); NAVYS=mat("navysteel",(.022,.040,.075),.4,.38)
def bess_hall(x0=-47.,door=False):
    x1=HX1; L=x1-x0; xc=(x0+x1)/2; Y=9.; H=7.2; FL=tiles("hallfloor2",(.125,.135,.15),(.11,.12,.135),(.04,.04,.045),3.0,3.0,.22,mort=.004,bump=.2); PW=mat("hallwall2",(.70,.71,.71),0,.5,bump=.1,bs=150)
    boxes([((xc,0,.0005),(L,2*Y,.004))],FL,0,"hallfloor"); boxes([((xc,s*Y,H/2),(L,.3,H)) for s in(-1,1)]+([((x0,s*(1.95+(Y-1.95)/2),H/2),(.3,Y-1.95,H)) for s in(-1,1)]+[((x0,0,3.7+(H-3.7)/2),(.3,3.9,H-3.7))] if door else [((x0,0,H/2),(.3,2*Y,H))]),PW,0,"walls"); boxes([((xc,s*(Y-.17),1.3),(L,.04,2.6)) for s in(-1,1)],NAVYS,0,"dado")
    sky=mat("skylight",(1,1,1),0,.5,em=1.5,emc=(.72,.86,1)); boxes([((xc,s*5.6,H),(L,6.4,.25)) for s in(-1,1)],CEILN,0,"ceil"); boxes([((xc,0,H+.5),(L,4.8,.02))],sky,0,"skylight") # one continuous roof light over the aisle
    boxes([((x,0,H-.12),(.12,2*Y,.34)) for x in np.arange(x0+1.2,x1,3.6)]+[((xc,s*2.4,H-.05),(L,.10,.40)) for s in(-1,1)],NAVYS,.01,"trusses")
    boxes([((xc,s*1.25,.0035),(L,.05,.002)) for s in(-1,1)],STEEL,0,"track")
    # glazed end with the opening to the platform
    boxes([((x1,s*(1.75+(Y-1.75)*k/5),H/2),(.14,.09,H)) for s in(-1,1) for k in range(6)]+[((x1,s*(1.75+(Y-1.75)/2),zz),(.12,Y-1.75,.09)) for s in(-1,1) for zz in(3.55,H-.05)],FRAMEM,0,"mull"); boxes([((x1,0,zz),(.12,3.5,.10)) for zz in(3.55,5.4)],FRAMEM,0,"mull2")
    V=[(x1,s*a,z_) for s in(-1,1) for a,z_ in((1.75,0),(Y,0),(Y,H),(1.75,H))]+[(x1,-1.75,3.6),(x1,1.75,3.6),(x1,1.75,H),(x1,-1.75,H)]; mesh("endglass",V,[(0,1,2,3),(4,5,6,7),(8,9,10,11)],GLASS)
    boxes([((x1,s*1.80,1.78),(.5,.16,3.56)) for s in(-1,1)]+[((x1,0,3.6),(.5,3.76,.16))],WHITE,.02,"portal")
    for x in np.arange(x0+4,x1,8.): area((x,0,H-.4),(x,0,0),4.4,95,(1,.96,.90),7)
    area((-45,0,5.2),(-32,0,1.0),4,280,(1,.93,.84)) # soft light on the fronts that face the lens
