"""Reel-cover panorama for INFINITY VOLT: one continuous 3D scene, three 1080x1920 tiles wide.
usage: ASSETS=dir python3 pano.py OUT.png WIDTH SPP   (needs world.py and real.py from the film source)"""
import os,sys
CODE=os.environ.get("CODE"); OUT,WD,SP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); SH="0"
exec(open(CODE+"/world.py").read()); exec(open(CODE+"/real.py").read())
K1=415.4 # pixels per metre on the plane y=0; tile = 2.6 m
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
e=ring[-1]; B0=np.array([2.80,1.75,CRX+.002]); g2=herm(e,np.array([1.5,-.35,-.05]),B0,np.array([.9,2.6,-.05])); g2[:,2]=np.maximum(g2[:,2],CRX+.002)
CRo=CR
cable(even(np.concatenate([g1[:-1],ring,g2[1:]]),.006),up=(0,1,.0001) if False else (.02,1,.03),r=CRX,ns=24,pitch=.42,trace=0)
# --- right: the sun as the rings of the posts, rising out of the floor
SX,SY,SZ=2.95,1.6,.42; YEL=mat("sun",(1,.40,.01),0,.5,em=float(os.environ.get("SUN","1.35")),emc=(1,.27,.0))
def ann(r0,r1,m): 
    o=lathe([(max(r0,1e-4),0),(r1,0)],m,256,name="sun"); o.rotation_euler=(math.pi/2,0,0); o.location=(SX,SY,SZ); return o
p=.0690; ann(0,.50,YEL)
for k in range(12): c=.50+p*(k+1); w=p*(.62*(1-k/12.)**.9+.05); ann(c-w/2,c+w/2,YEL)
# --- smartphone standing in front of the copper ring (generic body; the picture on the screen is added in comp.py)
PHW,PHH,PHY=.93,1.95,-.36
def slab(w,h,rc,y0,y1,m,bev,name="phone",cz=PHH/2):
    q=np.concatenate([np.linspace(a,a+math.pi/2,24) for a in(0,math.pi/2,math.pi,1.5*math.pi)]); cx=np.repeat([1,-1,-1,1],24)*(w/2-rc); cy=np.repeat([1,1,-1,-1],24)*(h/2-rc); X_=cx+rc*np.cos(q); Z_=cy+rc*np.sin(q)+cz; n=len(q)
    me=bpy.data.meshes.new(name); me.from_pydata([(a,y0,b) for a,b in zip(X_,Z_)]+[(a,y1,b) for a,b in zip(X_,Z_)],[],[list(range(n)),list(range(2*n-1,n-1,-1))]+[[(i+1)%n,i,n+i,n+(i+1)%n] for i in range(n)]); me.materials.append(m); me.update(); o=link(bpy.data.objects.new(name,me))
    if bev: q=o.modifiers.new("b","BEVEL"); q.width=bev; q.segments=4; q.limit_method="ANGLE"; q.angle_limit=math.radians(40); o.data.shade_smooth(); o.modifiers.new("w","WEIGHTED_NORMAL")
    return o
slab(PHW,PHH,.135,PHY,PHY+.10,mat("phoneframe",(.62,.36,.22),1,.24),.016)
slab(PHW-.030,PHH-.030,.121,PHY-.003,PHY+.01,mat("phoneglass",(.004,.006,.010),0,.05,coat=1),0)
slab(PHW-.072,PHH-.072,.100,PHY-.0045,PHY-.002,mat("phonescreen",(0,0,0),0,.4,em=1.0,emc=(1,1,1)),0)
for z,h in((1.42,.20),(1.16,.13)): boxes([((PHW/2+.004,PHY+.05,z),(.012,.035,h))],mat("phonebtn",(.62,.36,.22),1,.3),.005,"phone")
# --- three thin rings of the field above the coil
for i,(z,q) in enumerate(((.20,.60),(.36,.50),(.50,.38))):
    m=mat("field%d"%i,(0,0,0),0,.5,em=2.2-.5*i,emc=(.20,1,.12)); th=np.linspace(0,2*np.pi,721); c_=np.stack([PX+q*PS*np.cos(th),PY+q*PS*np.sin(th),np.full(721,z)],1); t_,a_,b_=frame(c_); mesh("fieldring",*sweep(c_,a_,b_,.0075-.0015*i,10),m,True)
# --- light
area((-3.0,8.2,2.0),(-3.0,20,2.0),6,75,(.10,.34,1),2.6); area((.4,8.6,1.2),(.4,20,1.2),5,45,(.10,.34,1),2.2)
area((5.0,8.6,.5),(5.0,20,.4),4.2,36,(1,.27,.03),1.0)
area((CXc-3.6,CYc-3.5,3.4),(CXc,CYc-1,.6),2.6,210,(.90,.95,1),.9); area((CXc+2.9,CYc-2.6,2.6),(CXc,CYc-1,.6),2.2,120,(1,.96,.9),.6); area((CXc,CYc+1.4,4.2),(CXc,CYc-.6,.8),3.2,260,(.62,.80,1),1.1); area((CXc,CYc-7,.9),(CXc,CYc,.5),4,55,(.7,.85,1),.35)
area((-2.6,-3.0,3.4),(PX,PY,0),2.0,95,(1,.93,.85)); area((-1.2,-4.2,3.4),(0,0,1),2.2,120,(1,.93,.84)); area((1.7,-2.2,3.0),(0,0,1.1),1.2,75,(1,.70,.38)); area((0,2.4,3.2),(0,0,1.4),2.4,80,(.45,.68,1),.5)
# --- camera: level, shifted down, so the emblem ring stays a true circle
D,Z=12.,3.7; c=bpy.data.cameras.new("c"); o=link(bpy.data.objects.new("c",c)); S.camera=o; o.location=(0,-D,Z); o.rotation_euler=(math.pi/2,0,0); c.sensor_fit="HORIZONTAL"; c.sensor_width=36; c.lens=36*D/(3240/K1); FY=1390
c.shift_y=-((960+ (Z*K1-FY))/3240); c.clip_end=500
S.render.engine="CYCLES"; y=S.cycles; y.samples=SP; y.use_adaptive_sampling=True; y.adaptive_threshold=.015; y.use_denoising=True; y.max_bounces=8; y.transparent_max_bounces=24; y.sample_clamp_indirect=5; y.caustics_reflective=False; y.caustics_refractive=False
S.render.resolution_x=WD; S.render.resolution_y=WD*1920//3240; S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Medium High Contrast"; S.render.filepath=OUT; S.render.image_settings.file_format="PNG"
if os.environ.get("MASK"):
    w_=mat("mw_",(0,0,0),em=1,emc=(1,1,1)); k_=mat("mk_",(0,0,0))
    for o in list(S.objects):
        if o.type=="LIGHT": o.hide_render=True
        elif o.type=="MESH":
            t=o; 
            while t.parent and t.parent.name!="grp": t=t.parent
            f=w_ if (o.name.split(".")[0] in("cable","cablecore","coil","coilcore","collar","light","fieldring","phone") or t.name=="car" or (t.parent is None and t.name.startswith("car"))) else k_
            if not o.data.materials: o.data.materials.append(f)
            for i in range(len(o.material_slots)): o.material_slots[i].material=f
    W.node_tree.nodes; bg.inputs[1].default_value=0; S.view_settings.view_transform="Standard"; S.view_settings.look="None"; y.use_denoising=False; y.max_bounces=0; y.samples=8
if os.environ.get("CROP"): x0,x1,y0,y1=map(float,os.environ["CROP"].split(",")); S.render.use_border=True; S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=x0,x1,1-y1,1-y0
bpy.ops.render.render(write_still=True)
