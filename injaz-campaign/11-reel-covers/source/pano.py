"""Reel-cover panorama for INFINITY VOLT: one continuous 3D scene, three 1080x1920 tiles wide.
usage: ASSETS=dir python3 pano.py OUT.png WIDTH SPP   (needs world.py and real.py from the film source)"""
import os,sys
CODE=os.environ.get("CODE"); OUT,WD,SP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); SH="0"
exec(open(CODE+"/world.py").read()); exec(open(CODE+"/real.py").read())
e_=lambda k,d:float(os.environ.get(k,d)); K1=415.4 # pixels per metre on the plane y=0; tile = 2.6 m
def group(fn,loc,rot=0,s=1):
    a=set(bpy.data.objects); fn(); e=link(bpy.data.objects.new("grp",None))
    for o in set(bpy.data.objects)-a-{e}:
        if not o.parent: o.parent=e
    e.location=loc; e.rotation_euler=(0,0,rot); e.scale=(s,s,s); return e
W=bpy.data.worlds.new("w"); S.world=W; bg=next(x for x in W.node_tree.nodes if x.type=="BACKGROUND"); bg.inputs[0].default_value=(.010,.030,.075,1); bg.inputs[1].default_value=.8
FL=mat("floor",(.006,.020,.052),0,.30,var=.07,bs=30,Specular_IOR_Level=.5); boxes([((0,20,-.5),(80,80,1))],FL)
boxes([((0,9.5,10),(80,.2,40))],mat("back",(.008,.032,.080),0,.8))
CXc,CYc=-3.46,5.35
# --- left: car, platform, transmitting coil
PX,PY=-2.76,.62; PS=1.10; PZ=.052
group(lambda:(platform(False,GREEN,.040),coil(-.040+CR+.002,a0=math.pi)),(PX,PY,PZ),math.pi/2,PS)
r=car(0,lights=14.); r.scale=(.95,)*3; r.rotation_euler=(0,0,math.radians(float(os.environ.get("YAW","-4")))); r.location=(CXc,CYc,r.location.z)
paint_finish()
# --- one cable: out of the coil, across the floor, five turns round the emblem, on to the sun
CRX=.025; Rr=.985; TNN=5; PCH=.0545
a0=RO*PS; th=np.linspace(0,1,700)
p0=np.array([PX+.02,PY-a0+.0,CRX-.002]); start=[]
def herm(p0,m0,p1,m1,n=900):
    w=np.linspace(0,1,n)[:,None]; return (2*w**3-3*w*w+1)*p0+(w**3-2*w*w+w)*m0+(-2*w**3+3*w*w)*p1+(w**3-w*w)*m1
ph=np.linspace(0,2*np.pi*TNN,TNN*1400); rad=Rr-PCH*ph/(2*np.pi); cz=Rr+CRX
ring=np.stack([rad*np.sin(ph),.10-.028*ph/(2*np.pi),cz-rad*np.cos(ph)],1)
zc=PZ+PS*(-.040+CR+.002); A0=np.array([PX,PY-(R0+PT*TN)*PS,zc])
g1=herm(A0,np.array([1.7,0,0]),ring[0],np.array([2.0,0,0])); g1=even(g1,.004); sx=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1)); hi=PZ+.012+CRX; rim=PX+1.24*PS+.03
g1[:,2]=zc+(hi-zc)*sx(PX+.05,PX+.34,g1[:,0])+(ring[0][2]-hi)*sx(rim,rim+.42,g1[:,0])
e=ring[-1]; zb=PZ+.80*(-.040+CR+.002); an=math.radians(258.5); Rb=(R0+PT*TN)*.80; B0=np.array([2.72+Rb*math.cos(an),.60+Rb*math.sin(an),zb]); g2=even(herm(e,np.array([1.5,-.35,0]),B0,np.array([1.5,-.30,0])),.004)
g2[:,2]=e[2]+(PZ+.010+CRX-e[2])*sx(e[0]+.05,1.55,g2[:,0])+(zb-PZ-.010-CRX)*sx(B0[0]-.30,B0[0]-.04,g2[:,0])
CRo=CR
cable(even(np.concatenate([g1[:-1],ring,g2[1:]]),.006),up=(0,1,.0001) if False else (.02,1,.03),r=CRX,ns=24,pitch=.42,trace=0)
# --- right: the road ahead. A second platform with its coil, the same car driving on towards a low skyline and the sun (rings of the posts)
LA=math.radians(-11.5); LS_=.80; LX0,LY0=2.72,.60; lane=lambda a,b=0,z=0:(LX0-math.sin(LA)*a+math.cos(LA)*b,LY0+math.cos(LA)*a+math.sin(LA)*b,z)
group(lambda:(platform(False,GREEN,.040),coil(-.040+CR+.002,a0=math.pi,sgn=-1)),lane(0,0,PZ),math.pi/2+LA,LS_)
group(lambda:(platform(False,GREEN,.040),coil(-.040+CR+.002,a0=math.pi)),lane(4.62,0,PZ),math.pi/2+LA,LS_)
bpy.context.view_layer.update(); CSC=.62; T2=Matrix.Translation(lane(e_("CA",3.75),0,PZ+.008))@Matrix.Rotation(math.pi+LA+math.radians(e_("CY",5)),4,"Z")@Matrix.Scale(CSC,4); inv=r.matrix_world.inverted()
for o in list(S.objects):
    t=o
    while t.parent: t=t.parent
    if t==r and o.type=="MESH" and not o.hide_render: q=bpy.data.objects.new("carb",o.data); link(q); [q.material_slots[k].__setattr__("link","OBJECT") or q.material_slots[k].__setattr__("material",o.material_slots[k].material) for k in range(len(o.material_slots)) if o.material_slots[k].link=="OBJECT"]; q.matrix_world=T2@inv@o.matrix_world
P(bpy.data.materials["Brakelight"]).inputs["Emission Strength"].default_value=5
SX,SY,SZ=4.22,8.6,e_("SZ",.10); YEL=mat("sun",(0,0,0),0,.5,em=1.2,emc=(1,.27,.0))
def ann(r0,r1,m):
    o=lathe([(max(r0,1e-4),0),(r1,0)],m,256,name="sun"); o.rotation_euler=(math.pi/2,0,0); o.location=(SX,SY,SZ); return o
SK=.90; p=.0690*SK; ann(0,.56*SK,YEL)
for k in range(7): c=.56*SK+p*(k+1); w=p*(.62*(1-k/7.)**.9+.05); ann(c-w/2,c+w/2,YEL)
CGL=mat("cityglass",(.010,.026,.062),.35,.16,coat=.6); CED=mat("cityedge",(.10,.15,.23),.6,.3); CWN=mat("citywarm",(0,0,0),0,.5,em=1.5,emc=(1,.62,.28)); CGN=mat("citygreen",(0,0,0),0,.5,em=.9,emc=(.2,1,.12)); gc=np.random.default_rng(4)
for i,(x,yb,w,h_) in enumerate(((1.82,8.6,.20,.47),(2.10,8.2,.30,.29),(2.48,8.6,.19,.62),(2.80,8.1,.28,.37),(3.16,8.5,.20,.52),(3.44,8.0,.24,.25),(5.00,8.0,.24,.24),(5.30,8.4,.20,.47),(5.62,8.1,.26,.66),(6.02,8.5,.22,.40),(6.34,8.2,.24,.74))):
    M_=Matrix.Translation((x,yb,0))@Matrix.Rotation(math.radians(-10+5*(i%3)),4,"Z"); sb=h_*(.80 if i%2==0 else 1)
    boxes([((0,.12,sb/2),(w,.24,sb))]+([((-w*.14,.12,h_/2),(w*.62,.20,h_))] if i%2==0 else []),CGL,.012,"city",M_)
    boxes([((0,.12,sb+.004),(w+.010,.25,.008))]+([((-w*.14,.12,h_+.004),(w*.62+.010,.21,.008))] if i%2==0 else []),CED,.002,"city",M_)
    L_=[]; k_=.045
    while k_<sb-.03:
        a=-w/2+.015
        while a<w/2-.03:
            q=float(gc.uniform(.03,.10)); q=min(q,w/2-.015-a)
            if gc.random()<.42: L_.append(((a+q/2,-.002,k_),(q-.006,.002,.008)))
            a+=q
        k_+=.038
    if L_: boxes(L_,CWN,0,"city",M_)
    if i in(1,6,9): boxes([((0,.0,sb+.012),(w,.02,.008))],CGN,0,"city",M_)
# --- smartphone floating in front of the copper ring, tilted in three axes (generic body; the picture on the screen is added in comp.py)
PHW,PHH=.665,1.385; e_=lambda k,d:float(os.environ.get(k,d)); PHM=Matrix.Translation((e_("PX",-.27),e_("PY",-.62),e_("PZ",1.13)))@Matrix.Rotation(math.radians(e_("YAW2",27)),4,"Z")@Matrix.Rotation(math.radians(e_("PIT",-9)),4,"X")@Matrix.Rotation(math.radians(e_("ROLL",15)),4,"Y")
def slab(w,h,rc,y0,y1,m,bev,name="phone"):
    q=np.concatenate([np.linspace(a,a+math.pi/2,24) for a in(0,math.pi/2,math.pi,1.5*math.pi)]); cx=np.repeat([1,-1,-1,1],24)*(w/2-rc); cy=np.repeat([1,1,-1,-1],24)*(h/2-rc); X_=cx+rc*np.cos(q); Z_=cy+rc*np.sin(q); n=len(q)
    me=bpy.data.meshes.new(name); me.from_pydata([(a,y0,b) for a,b in zip(X_,Z_)]+[(a,y1,b) for a,b in zip(X_,Z_)],[],[list(range(n)),list(range(2*n-1,n-1,-1))]+[[(i+1)%n,i,n+i,n+(i+1)%n] for i in range(n)]); me.materials.append(m); me.update(); o=link(bpy.data.objects.new(name,me)); o.matrix_world=PHM
    if bev: q=o.modifiers.new("b","BEVEL"); q.width=bev; q.segments=5; q.limit_method="ANGLE"; q.angle_limit=math.radians(40); o.data.shade_smooth(); o.modifiers.new("w","WEIGHTED_NORMAL")
    return o
FRM=mat("phoneframe",(.70,.42,.27),1,.20); slab(PHW,PHH,.105,0,.075,FRM,.020)
slab(PHW-.026,PHH-.026,.094,-.003,.01,mat("phoneglass",(.003,.005,.009),0,.04,coat=1),0)
slab(PHW-.058,PHH-.058,.078,-.0045,-.002,mat("phonescreen",(.0,.0,.0),0,.03,coat=1),0,"screen")
for z,h in((.34,.16),(.12,.11),(-.02,.11)): boxes([((PHW/2+.003,.0375,z),(.012,.026,h))],FRM,.004,"phone",PHM)
# --- energy lines: one travelling wave from the platform, round the phone, on to the sun; green turning to the yellow of the right-hand cover
WM=mat("energy",(0,0,0),0,.5,em=1.,emc=(.2,1,.12)); N_=WM.node_tree.nodes; K_=WM.node_tree.links.new; g_=N_.new("ShaderNodeSeparateXYZ"); K_(N_.new("ShaderNodeNewGeometry").outputs["Position"],g_.inputs[0]); m_=N_.new("ShaderNodeMapRange"); m_.inputs[1].default_value=-2.2; m_.inputs[2].default_value=2.6; K_(g_.outputs[0],m_.inputs[0]); r_=N_.new("ShaderNodeValToRGB"); K_(m_.outputs[0],r_.inputs[0]); r_.color_ramp.elements[0].color=(.10,1,.03,1); r_.color_ramp.elements[0].position=.60; r_.color_ramp.elements[1].color=(1,.30,.0,1); r_.color_ramp.elements[1].position=.88; K_(r_.outputs[0],P(WM).inputs["Emission Color"]); P(WM).inputs["Emission Strength"].default_value=1.25
tt=np.linspace(0,1,2600); xx=-2.35+5.25*tt; win=np.exp(-((xx+.05)/1.05)**2); bz=.50+(.98-.50)*np.clip((xx+2.35)/2.3,0,1)**1.2-.82*np.clip((xx-.9)/2.0,0,1)**1.3
for i,(dp,am,rr) in enumerate(((0,.66,.0095),(.42,.58,.0062),(.84,.50,.0042),(1.26,.43,.0030))):
    ph_=2*np.pi*(xx-.05)/2.15+1.75+dp; a_=am*(win+.10); q_=np.stack([xx,-.17+.95*np.clip(xx/2.9,0,1)+1.35*np.clip(-xx/2.35,0,1),bz+a_*np.sin(ph_)],1); q_[:,2]=np.maximum(q_[:,2],.05)
    t_,a1,b1=frame(q_); mesh("energy",*sweep(q_,a1,b1,rr*np.clip(tt/.25,0,1)**.8*np.clip((1-tt)/.35,0,1)**.8+1e-4,10),WM,True).visible_glossy=False
# --- three thin rings of the field above the coil
for i,(z,q) in enumerate(((.20,.60),(.36,.50),(.50,.38))):
    m=mat("field%d"%i,(0,0,0),0,.5,em=2.2-.5*i,emc=(.20,1,.12)); th=np.linspace(0,2*np.pi,721); c_=np.stack([PX+q*PS*np.cos(th),PY+q*PS*np.sin(th),np.full(721,z)],1); t_,a_,b_=frame(c_); mesh("fieldring",*sweep(c_,a_,b_,.0075-.0015*i,10),m,True)
# --- light
area((-3.0,8.2,2.0),(-3.0,20,2.0),6,75,(.10,.34,1),2.6); area((.4,8.6,1.2),(.4,20,1.2),5,45,(.10,.34,1),2.2)
area((4.3,8.9,.6),(4.3,20,.5),4.6,75,(1,.27,.03),1.0)
area((CXc-3.6,CYc-3.5,3.4),(CXc,CYc-1,.6),2.6,210,(.90,.95,1),.9); area((CXc+2.9,CYc-2.6,2.6),(CXc,CYc-1,.6),2.2,120,(1,.96,.9),.6); area((CXc,CYc+1.4,4.2),(CXc,CYc-.6,.8),3.2,260,(.62,.80,1),1.1); area((CXc,CYc-7,.9),(CXc,CYc,.5),4,55,(.7,.85,1),.35)
area((-2.6,-3.0,3.4),(PX,PY,0),2.0,95,(1,.93,.85)); area((-1.2,-4.2,3.4),(0,0,1),2.2,120,(1,.93,.84)); area((1.7,-2.2,3.0),(0,0,1.1),1.2,75,(1,.70,.38)); area((0,2.4,3.2),(0,0,1.4),2.4,80,(.45,.68,1),.5)
# phone: a long soft strip that draws one diagonal reflection across the glass, and an edge light for the frame
pc=PHM.translation; nn=(PHM.to_3x3()@Vector((0,-1,0))).normalized(); dv=(pc-Vector((0,-12,3.7))).normalized(); rv=dv-2*dv.dot(nn)*nn; sd=PHM.to_3x3()@Vector((1,0,.0)); lp=pc+rv*3.2+sd*e_("LX",-1.25); q=area(lp,pc,.75,e_("LP",9),(.86,.93,1),4.0); q.rotation_euler=(q.rotation_euler.to_matrix()@Matrix.Rotation(math.radians(e_("LR",35)),3,"Z")).to_euler()
area((-1.7,-1.9,2.3),(-.1,-.6,1.1),.5,26,(1,.90,.78),1.6)
area((5.4,3.2,2.6),lane(4.6,0,.4),1.6,70,(1,.80,.60),.6); area((1.7,2.2,2.3),lane(4.4,0,.4),1.3,42,(.65,.82,1),.6); area(lane(4.8,0,3.6),lane(4.7,0,.3),1.8,60,(.75,.88,1),.8); area((2.7,-2.2,3.0),lane(0),1.6,60,(1,.92,.84))
# --- camera: level, shifted down, so the emblem ring stays a true circle
D,Z=12.,3.7; c=bpy.data.cameras.new("c"); o=link(bpy.data.objects.new("c",c)); S.camera=o; o.location=(0,-D,Z); o.rotation_euler=(math.pi/2,0,0); c.sensor_fit="HORIZONTAL"; c.sensor_width=36; c.lens=36*D/(3240/K1); FY=1390
c.shift_y=-((960+ (Z*K1-FY))/3240); c.clip_end=500
S.render.engine="CYCLES"; y=S.cycles; y.samples=SP; y.use_adaptive_sampling=True; y.adaptive_threshold=.015; y.use_denoising=True; y.max_bounces=8; y.transparent_max_bounces=24; y.sample_clamp_indirect=5; y.caustics_reflective=False; y.caustics_refractive=False
S.render.resolution_x=WD; S.render.resolution_y=WD*1920//3240; S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Medium High Contrast"; S.render.filepath=OUT; S.render.image_settings.file_format="PNG"
if os.environ.get("MASK"):
    def flat(n,c):
        m=bpy.data.materials.new(n); m.use_nodes=True; N=m.node_tree.nodes; N.clear(); e=N.new("ShaderNodeEmission"); e.inputs[0].default_value=(*c,1); u=N.new("ShaderNodeOutputMaterial"); m.node_tree.links.new(e.outputs[0],u.inputs[0]); m.cycles.emission_sampling="NONE"; return m
    w_=flat("mw_",(1,1,1)); k_=flat("mk_",(0,0,0))
    for o in list(S.objects):
        if o.type=="LIGHT": o.hide_render=True
        elif o.type=="MESH":
            t=o; 
            while t.parent and not t.parent.name.startswith("grp"): t=t.parent
            f=w_ if (o.name.split(".")[0] in("cable","cablecore","coil","coilcore","collar","light","fieldring","phone","energy","carb") or t.name=="car" or (t.parent is None and t.name.startswith("car"))) else k_
            if not o.data.materials: o.data.materials.append(f)
            for i in range(len(o.material_slots)): o.material_slots[i].material=f
    m=flat("ms_",(1,0,0)); bpy.data.objects["screen"].material_slots[0].material=m
    b_=flat("mb_",(0,0,1))
    for o in S.objects:
        if o.name.split(".")[0]=="sun" and o.type=="MESH": o.material_slots[0].material=b_
    bg.inputs[1].default_value=0; S.view_settings.view_transform="Standard"; S.view_settings.look="None"; y.use_denoising=False; y.max_bounces=0; y.samples=SP; y.use_adaptive_sampling=False
if os.environ.get("CROP"): x0,x1,y0,y1=map(float,os.environ["CROP"].split(",")); S.render.use_border=True; S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=x0,x1,1-y1,1-y0
bpy.ops.render.render(write_still=True)
