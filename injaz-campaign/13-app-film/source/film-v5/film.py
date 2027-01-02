"""One Moment (app film), scenes 1-11 as one unbroken shot. usage: CODE= ASSETS= python3 film.py OUTDIR WIDTH SPP frames(0,5 or a:b:c)"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
CODE=os.environ["CODE"]; OUT,WD,SP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); a=sys.argv[4]; FR=list(range(*map(int,a.split(":")))) if ":" in a else [int(q) for q in a.split(",")]; SH="0"; SHOT=0; STREET=False; TOP=True
exec(open(CODE+"/world.py").read()); exec(open(CODE+"/real.py").read()); a=open(CODE+"/anim3.py").read(); exec(a[a.index("def rig("):a.index("def drive(")])
HERE=os.path.dirname(os.path.abspath(__file__)); g=np.random.default_rng(12); rad=math.radians; src=open(HERE+"/app.py").read()
exec(src[src.index('CUF=mat('):src.index("def msg(")]); exec(src[src.index("def windows("):src.index("WIN=windows(")]); exec(src[src.index("def copycar("):src.index("def route(")])
bpy.context.preferences.edit.keyframe_new_interpolation_type="LINEAR"
from tm import W as TW,U as TU,NF
F0=150; RS=572; ARR=642; CY=10.; ENT=(15,45,75,105) # freeze frame and the four entries: shared with the sound
def ss(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def ss5(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*t*(t*(6*t-15)+10)
def tau(f): # world time: runs at full speed and stops dead on the freeze frame
    if f<=F0-2: return float(f)
    u=min(1.,(f-(F0-2))/2.); return F0-2+2*(u-u*u/2.)
ago=lambda f:(F0-1-tau(f))/24.
wt=lambda f:max(0.,f-RS-1.5) if f>RS+3 else (max(0,f-RS)**2)/6. # world time after the freeze ends
XA,XO,YS=10.4,16.4,-7.6
def along(f): # share of the way to the platform; leaves with the speed it had when time stopped
    x=min(1.,max(0.,(f-RS)/(ARR-RS))); m=1.0; return (x**3-2*x*x+x)*m+(3*x*x-2*x**3)
def onpath(s): return XA*(s*s*(3-2*s)),CY+(YS-CY)*s
def carpose(f): # x,y,yaw,z,distance rolled
    if f<=F0: return 0.,CY+V*ago(f),0.,0.,-V*ago(f)
    s=along(f); x,y=onpath(s); dx=XA*6*s*(1-s); yaw=math.atan2(dx,CY-YS); return x,y,yaw,.17*ss(.80,.93,s),20.6*s
def lerp(a,b,t): return a+(b-a)*t
# --- sky with a faint glow at the horizon
HZ=(.017,.050,.112); W=bpy.data.worlds.new("w"); S.world=W; N=W.node_tree.nodes; K=W.node_tree.links.new; bg=next(x for x in N if x.type=="BACKGROUND"); t=N.new("ShaderNodeTexCoord"); s_=N.new("ShaderNodeSeparateXYZ"); K(t.outputs["Generated"],s_.inputs[0]); r_=N.new("ShaderNodeValToRGB"); K(s_.outputs[2],r_.inputs[0]); e=r_.color_ramp.elements; e[0].color=(*HZ,1); e[1].color=(.0035,.010,.028,1); e[1].position=.55; SKY=e; K(r_.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.
# --- city on the glass
WIN=windows("win",.27,1.05); DK=mat("facade",(.012,.022,.040),.4,.35); EDG=mat("roof",(.040,.070,.115),.5,.4); RIM=mat("roofline",(0,0,0),0,.5,em=1.0,emc=(.10,.42,1)); SHOP=mat("shop",(0,0,0),0,.5,em=1.5,emc=(1,.58,.28)); UNIT=mat("unit",(.09,.11,.14),.6,.5); RIMC=mat("rimcu",(0,0,0),0,.5,em=1.1,emc=(1,.40,.14))
V=7.5; XB=[(-22,-15),(-14,-7.6),(7.6,14),(15,22)]; YB=[(-12,-7),(-6,-1),(4.5,9),(10,15),(16.5,22),(23,28.5),(35,40),(41,47)]
Bx=[(x0,x1,y0,y1) for x0,x1 in XB for y0,y1 in YB if not(x0>0 and y0<0)]
def tower(Bx,WIN,DK,EDG,RIM,SHOP,UNIT,RIMC):
    global g
    B_,R1,L1,LC,LG,SP_,UN=[],[],[],[],[],[],[]
    for i,(x0,x1,y0,y1) in enumerate(Bx):
        h=float(g.uniform(9,20) if abs(x0+x1)>28 or y0>30 else g.uniform(8,14)); 
        if abs(x0+x1)<8: h=20.+3*(x0>0)
        cx,cy=(x0+x1)/2,(y0+y1)/2; w,d=x1-x0-.6,y1-y0-.6; T=[(cx,cy,w,d,0,h)]
        if i%3==0 and h>10: k=float(g.uniform(.62,.75)); T=[(cx,cy,w,d,0,h*k),(cx+.12*w*(1 if i%2 else -1),cy,w*.7,d*.75,h*k,h)]
        for x,y,a,b,z0,z1 in T:
            B_.append(((x,y,(z0+z1)/2),(a,b,z1-z0))); R1.append(((x,y,z1+.12),(a+.24,b+.24,.24)))
            q=LC if i%7==2 else L1
            for yy in(y-b/2-.13,y+b/2+.13): q.append(((x,yy,z1+.20),(a+.3,.06,.07)))
            for xx in(x-a/2-.13,x+a/2+.13): q.append(((xx,y,z1+.20),(.06,b+.3,.07)))
            z=z0+1.25*3
            while z<z1-1: LG.append(((x,y,z),(a+.16,b+.16,.10))); z+=1.25*3
            if i%2:
                for xx in np.arange(x-a/2,x+a/2+.01,a/5): LG+=[((xx,y-b/2-.05,(z0+z1)/2),(.10,.14,z1-z0)),((xx,y+b/2+.05,(z0+z1)/2),(.10,.14,z1-z0))]
                for yy in np.arange(y-b/2,y+b/2+.01,b/4): LG+=[((x-a/2-.05,yy,(z0+z1)/2),(.14,.10,z1-z0)),((x+a/2+.05,yy,(z0+z1)/2),(.14,.10,z1-z0))]
            for _ in range(3): UN.append(((x+float(g.uniform(-.3,.3))*a,y+float(g.uniform(-.3,.3))*b,z1+.5),(float(g.uniform(.6,1.5)),float(g.uniform(.5,1.2)),float(g.uniform(.4,.9)))))
        SP_.append(((cx,cy,1.55),(w+.10,d+.10,.55)))
    o_=[boxes(B_,WIN,0,"city"),boxes(R1,EDG,.03,"roofs"),boxes(L1,RIM,0,"rims"),boxes(LC,RIMC,0,"rims"),boxes(LG,DK,0,"ledges"),boxes(SP_,SHOP,0,"shops"),boxes(UN,UNIT,.03,"units")]; return o_
MS=(WIN,DK,EDG,RIM,SHOP,UNIT,RIMC); tower(Bx,*MS)
RD=mat("road",(.009,.013,.022),0,.21,bump=.22,bs=160,var=.11,Specular_IOR_Level=.6); BLK=mat("blocks",(.020,.036,.060),.0,.45,var=.1,bs=20); LN=mat("lane",(.6,.7,.8),0,.4,em=.45,emc=(.7,.85,1)); KB=mat("kerb",(0,0,0),0,.5,em=1.0,emc=(.10,.42,1))
slab(47,64,3.,0,.4,RD,0,Matrix.Translation((0,17.5,-.05))@Matrix.Rotation(rad(-90),4,"X"),"roadslab")
ys=[(-13,-.2),(3.5,29.5),(34,48.6)]; boxes([((sx*15,(a+b)/2,0),(17,b-a,.18)) for sx in(-1,1) for a,b in ys],BLK,.03,"blocks")
boxes([((sx*6.45,(a+b)/2,.08),(.07,b-a,.05)) for sx in(-1,1) for a,b in ys if not(sx>0 and a<0)],KB,0,"kerbs"); boxes([((0,y,-.045),(.15,2.0,.012)) for y in np.arange(-12,48,4.) if not(-1<y<7 or 27<y<35)]+[((x,y,-.045),(.45,2.4,.012)) for y in(4.9,28.) for x in np.arange(-5.4,5.5,.95)],LN,0,"lanes")
PO=mat("pole",(.03,.035,.045),.7,.35); LH=mat("lamp",(1,.8,.6),0,.4,em=16,emc=(1,.60,.30))
for y in(-9,8,17,26,38):
    for sx in((-1,1) if y>-5 else(-1,)): boxes([((sx*6.95,y,2.6),(.10,.10,5.2)),((sx*6.2,y,5.2),(1.6,.09,.08))],PO,.01,"poles"); boxes([((sx*5.7,y,5.14),(.7,.09,.03))],LH,0,"lamps")
SL=[]
for y in(-6,3,12,21,30): q=area((0,y,8.5),(0,y,0),5,120,(.55,.72,1)); q.visible_glossy=False; SL.append(q)
for x,y,s in((-7.3,12.5,1),(7.3,12.5,1),(-7.3,21.5,1),(7.3,21.5,1),(21.6,-2.2,1),(-7.3,-9,1),(-7.3,37,1),(7.3,37,1)): tree("tree_small_02",x,y,.55*s,float(g.uniform(0,6)),.05)
XM=[m.copy() for m in MS]; RDX=RD.copy(); LNX=LN.copy(); KBX=KB.copy(); BKX=BLK.copy(); LHX=LH.copy(); EXT=tower([(x0,x1,y0,y1) for x0,x1 in XB+[(-34,-24),(24,34)] for y0,y1 in((50.5,57),(58,64),(66,72),(74,80),(82,90),(91,99),(101,109),(110,119))],*XM)
EXT+=[boxes([((0,90,-.25),(90,81,.40))],RDX,0,"xroad"),boxes([((sx*15,85,0),(17,72,.18)) for sx in(-1,1)],BKX,.03,"x"),boxes([((sx*6.45,85,.08),(.07,72,.05)) for sx in(-1,1)],KBX,0,"x"),boxes([((0,y,-.045),(.15,2.0,.012)) for y in np.arange(48,122,4.)],LNX,0,"x"),boxes([((sx*5.7,y,5.14),(.7,.09,.03)) for y in(47,56,65,74,83,92,101) for sx in(-1,1)],LHX,0,"x")]
XMAT=XM+[RDX,LNX,KBX,BKX,LHX]
for y in(39,48,57,66,75): q=area((0,y,8.5),(0,y,0),5,120,(.55,.72,1)); q.visible_glossy=False; SL.append(q)
ANIM=[] # (object, f -> (location, quaternion, scale)); two keys are set around every rendered frame, for motion blur
def em_of(m): return P(m).inputs["Emission Strength"],P(m).inputs["Emission Color"]
GA=mat("stationA",(0,0,0),0,.5,em=2.,emc=(1,.42,.16)); GB=mat("stationB",(0,0,0),0,.5,em=2.6,emc=(1,.40,.13))
w_=open(CODE+"/world.py").read(); w_=w_[w_.index("def platform("):]; w_=w_[:w_.index("\ndef ",5)]
for a_,b_ in(("def platform(","def padtop("),("Lx,Ly=2.75,1.22","Lx,Ly=1.78,1.22"),("for x in(.98,1.86) for","for x in(.98,) for"),("for x in(.06,.92,1.04,1.80,1.92,2.69)","for x in(.92,1.04,1.69)"),("s*2.32+dx","s*1.40+dx"),("for y in(-.55,.55)","for y in(-.80,.80)")): assert w_.count(a_)==1,a_; w_=w_.replace(a_,b_)
exec(w_)
COL=mat("collar2",(.030,.036,.046),.75,.34); BASE=mat("padbase",(.020,.027,.038),.35,.42)
def station2(x,y,m,s=1.15):
    n0=set(bpy.data.objects); group(lambda:(padtop(False,m,.040),coil(-.040+CR+.002,a0=math.pi)),(x,y,.16),math.pi/2,s)
    for pr,mm,nm in(([(1.05*s,.1625),(2.06*s,.1625)],BASE,"padfill"),([(2.00*s,.155),(2.00*s,.190),(2.012*s,.196),(2.022*s,.196),(2.022*s,.186),(2.138*s,.186),(2.138*s,.196),(2.235*s,.196),(2.27*s,.180),(2.30*s,.085)],COL,"padcollar"),([(2.022*s,.1915),(2.138*s,.1915)],m,"statering")): o=lathe(pr,mm,200,name=nm); o.location=(x,y,0)
    return [o for o in bpy.data.objects if o not in n0]
station2(XA,YS,GA); STB=station2(XO,YS,GB)
# 2. the pavement runs on under the camera in the closing scenes, so that its front edge never crosses the picture
PVX=BLK.copy(); PVE=boxes([((15.,-15.6,.0015),(17,30.8,.18))],PVX,0,"paveext")
# --- car, one more on the occupied platform, two parked
from mathutils import Quaternion
root=car(0,lights=14.); z0=root.location.z; root.rotation_euler=(0,0,0); W4=rig(root); paint_finish()
at=lambda x,y,z,r:Matrix.Translation((x,y,z))@Matrix.Rotation(r,4,"Z")
c0_=set(bpy.data.objects); copycar(root,at(XO,YS,z0+.17,0),True); STB+=[o for o in bpy.data.objects if o not in c0_]; copycar(root,at(4.7,30.5,z0,math.pi),True); copycar(root,at(-4.7,37.5,z0,0),True)
CARC=bpy.data.collections.new("carlight")
for o in bpy.data.objects:
    t=o
    while t.parent: t=t.parent
    if t==root and o.type=="MESH": CARC.objects.link(o)
def cq(f): return Quaternion((0,0,1),carpose(f)[2])
ANIM.append((root,lambda f:(Vector((carpose(f)[0],carpose(f)[1],z0+carpose(f)[3])),cq(f),None)))
for w,q,s_ in W4:
    ax=(w.matrix_world.to_3x3()@Vector((1,0,0))).x; ANIM.append((w,lambda f,q=q,k=(1 if ax>0 else -1):(None,q@Quaternion((1,0,0),k*(-1)*-carpose(f)[4]/.372),None)))
for p,t_,sz,pw,c,sy in(((-4.5,-5,3.2),(0,0,.6),2.6,260,(.8,.9,1),.8),((4.5,-3,3.4),(0,0,.6),2.4,190,(1,.80,.60),.7),((0,1,5.5),(0,0,.6),3.4,240,(.6,.8,1),1.2)):
    l=area(p,t_,sz,pw,c,sy); l.light_linking.receiver_collection=CARC; ANIM.append((l,lambda f,b=Vector(p):(b+Vector((carpose(f)[0],carpose(f)[1],0)),None,None)))
PL=[area((XA-4,YS-5,4.5),(XA,YS,.5),2.6,260,(.8,.9,1),.8),area((XO+3,YS-4,4.5),(XO,YS,.5),2.6,300,(1,.8,.62),.8),area((13.4,YS+3,7),(13.4,YS,0),5,360,(.55,.75,1),2)]
for l in PL: l.visible_glossy=False
# --- rain: a 15 m tall tile, twice; falls, hangs in the air, falls again
n=5400; p=np.c_[g.uniform(-9,20,n),g.uniform(-20,72,n),g.uniform(0,15,n)]; p=np.concatenate([p,p+[0,0,15]]); rn=boxes([(tuple(q),(.009,.009,float(h_))) for q,h_ in zip(p,np.tile(g.uniform(.045,.10,n),2))],mat("rain",(.7,.85,1),0,.05,em=.7,emc=(.65,.82,1)),0,"rain"); rn.visible_shadow=False
def rainz(f): return 9.*(ago(f)+15.) if f<F0+1 else 9.*15.-9.*wt(f)/24.
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
KF=np.array([ # frame, distance, azimuth, elevation, look x,y,z, roll (while the car drives, y follows it). Equal neighbours = the camera holds still.
[-30,13.7,-5,-7.5,0,9,2.75,0],[60,13.7,-3,-7.5,0,9,2.85,0],[148,13.4,-1,-6,0,9,3.0,0], # rides with the car
[166,12.9,9,0,-.05,8.5,2.9,-3],[180,14.2,14,9,0,7.8,2.7,-4],[197,30,11,30,0,3,2,-3],[213,78,0,42,0,-9,1,-1.2],[230,136,-7,55,0,-18,0,0],[248,138,-5,56,0,-18.5,0,0], # frozen world: a slow lean, then the climb
[266,59,-9,42,5,5,1,2],[304,57.5,-9,42,5,5,1,2], # hold: location
[326,22.4,0,15,13.4,-7.6,2.9,0],[382,21.8,0,14,13.4,-7.6,2.85,0], # hold: availability
[403,11.7,0,7,10.4,-7.5,3.15,0],[446,11.3,0,7,10.4,-7.5,3.15,0], # hold: cost
[472,18,-40,59,0,9.4,1,0],[508,17.5,32,60,0,9.4,1,0], # the one orbit: time
[536,115,2,61,0,-25.5,0,0],[561,112.5,0,61.5,0,-25.8,0,0], # hold: the application
[582,40,10,33,4.5,-5,1,2],[602,14.5,15,7,7.4,-4,1.5,1],[630,12.4,8,2,10.3,-7.4,1.7,0],[652,13.8,5,-3,10.4,-7.5,3.3,0],[690,15.,2,-6,10.4,-7.5,4.6,0],[744,14.8,-1.5,-7,10.4,-7.5,5.35,0],[786,14.5,0,-7,10.4,-7.5,5.35,0],[812,15.5,0,-7,10.4,-7.5,5,0],[960,15.8,0,-7,10.4,-7.5,5,0]],float)
fs=np.arange(-30,960); C={i:gaussian_filter1d(PchipInterpolator(KF[:,0],np.log(KF[:,i]) if i==1 else KF[:,i],extrapolate=True)(fs),3.0,mode="nearest") for i in range(1,8)}
cv=lambda i,f:float(np.interp(f,fs,C[i])); LD=lambda f:cv(1,f)
def campose(f):
    d,az,el=math.exp(cv(1,f)),rad(cv(2,f)),rad(cv(3,f)); lk=Vector((cv(4,f),cv(5,f)+(V*ago(f) if f<=F0 else 0),cv(6,f))); p_=lk+d*Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el))); return p_,((lk-p_).to_track_quat("-Z","Y").to_matrix()@Matrix.Rotation(rad(cv(7,f)),3,"Z")).to_quaternion()
def face(f,k=.85): return (cv(2,f),-cv(3,f)*k,0)
# --- the questions: dark glass in a copper edge; the edge itself can bend from a panel into a ring
R3=lambda r:(Matrix.Rotation(rad(r[0]),3,"Z")@Matrix.Rotation(rad(r[1]),3,"X")@Matrix.Rotation(rad(r[2]),3,"Y"))
COP,GRN=(1,.30,.075),(.10,1,.045)
def rrect(w,h,rc,n=160):
    q=np.concatenate([np.linspace(a,a+math.pi/2,40) for a in(0,math.pi/2,math.pi,1.5*math.pi)]); X=np.repeat([1,-1,-1,1],40)*(w/2-rc)+rc*np.cos(q); Z=np.repeat([1,1,-1,-1],40)*(h/2-rc)+rc*np.sin(q); P_=np.stack([X,0*X,Z],1); P_=np.r_[P_,P_[:1]]; s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P_,axis=0),axis=1))]; u=np.linspace(0,s_[-1],n,endpoint=False); k=np.argmin(abs(np.arctan2(P_[:,2],P_[:,0]))); u=(u+s_[k])%s_[-1]; return np.stack([np.interp(u,s_,P_[:,i]) for i in range(3)],1)
def bendframe(m,h,r=.0065): # one tube, two shapes
    n=160; a=rrect(1.040,h+.040,h*.30,n); t=np.linspace(0,2*np.pi,n,endpoint=False); b=np.stack([.47*np.cos(t),0*t,.47*np.sin(t)],1); k=8; q=np.linspace(0,2*np.pi,k,endpoint=False)
    def tube(p): T_=np.roll(p,-1,0)-np.roll(p,1,0); T_/=np.linalg.norm(T_,axis=1)[:,None]; N_=np.cross(T_,[0,1,0]); return (p[:,None]+r*(np.cos(q)[None,:,None]*N_[:,None]+np.sin(q)[None,:,None]*np.array([0,1,0.]))).reshape(-1,3)
    i,j=np.meshgrid(np.arange(n),np.arange(k),indexing="ij"); i2,j2=(i+1)%n,(j+1)%k; o=mesh("bend",tube(a),np.stack([i*k+j,i*k+j2,i2*k+j2,i2*k+j],-1).reshape(-1,4),m,True); o.shape_key_add(name="B"); s_=o.shape_key_add(name="ring"); s_.data.foreach_set("co",tube(b).astype(np.float32).ravel()); return o,s_
def fadeable(o):
    nt=o.data.materials[0].node_tree; x=next(n for n in nt.nodes if n.type=="MIX_SHADER"); i=next(n for n in nt.nodes if n.type=="TEX_IMAGE"); m=nt.nodes.new("ShaderNodeMath"); m.operation="MULTIPLY"; m.inputs[1].default_value=1; nt.links.new(i.outputs[1],m.inputs[0]); nt.links.new(m.outputs[0],x.inputs[0]); return m.inputs[1]
GP=mat("pglass",(.008,.022,.050),.0,.10,coat=1.); nt_=GP.node_tree; o_=next(x for x in nt_.nodes if x.type=="OUTPUT_MATERIAL"); t=nt_.nodes.new("ShaderNodeBsdfTransparent"); t.inputs[0].default_value=(.42,.60,.85,1); x=nt_.nodes.new("ShaderNodeMixShader"); x.inputs[0].default_value=.70; s0=o_.inputs[0].links[0].from_socket; nt_.links.new(t.outputs[0],x.inputs[1]); nt_.links.new(s0,x.inputs[2]); nt_.links.new(x.outputs[0],o_.inputs[0])
def tubeframe(m,w,h,rc,r,y): # a closed metal bar around the glass
    n=160; p=rrect(w,h,rc,n); k=10; q=np.linspace(0,2*np.pi,k,endpoint=False); T_=np.roll(p,-1,0)-np.roll(p,1,0); T_/=np.linalg.norm(T_,axis=1)[:,None]; N_=np.cross(T_,[0,1,0]); v=(p[:,None]+r*np.cos(q)[None,:,None]*N_[:,None]+np.sign(np.sin(q))[None,:,None]*np.abs(np.sin(q))[None,:,None]**.5*r*1.9*np.array([0,1,0.])).reshape(-1,3)+[0,y,0]
    i,j=np.meshgrid(np.arange(n),np.arange(k),indexing="ij"); i2,j2=(i+1)%n,(j+1)%k; return mesh("pframe",v,np.stack([i*k+j,i*k+j2,i2*k+j2,i2*k+j],-1).reshape(-1,4),m,True)
class Panel:
    def __init__(z,tex,st=2.8,h=320/1100,col=COP,back=None):
        I=Matrix.Identity(4); z.h=h; z.fm=mat("edge",(0,0,0),0,.5,em=3.2,emc=col); z.cuf=CUF.copy(); z.e=link(bpy.data.objects.new("panel",None)); w=1.
        z.edge=tubeframe(z.fm,1.030,h+.030,h*.30,.0042,-.006); z.edge.name="pedge"; z.body=[z.edge,tubeframe(z.cuf,1.046,h+.046,h*.31,.0125,.030),slab(1.030,h+.030,h*.293,0,.062,GP,.010,I)]
        z.pic=pic(f"t/{tex}.png",1,h,-.004,I,st); z.tm=z.pic.data.materials[0].node_tree.nodes; z.st=st; z.body.append(z.pic); z.bk=None; z.al=[fadeable(z.pic)]
        if back: z.bk=pic(f"t/{back}.png",1,h,-.066,Matrix.Rotation(math.pi,4,"X"),st); z.body.append(z.bk); z.al.append(fadeable(z.bk)); z.body.append(tubeframe(z.fm,1.030,h+.030,h*.30,.0042,.068))
        l=bpy.data.lights.new("ql","AREA"); l.color=col; l.shape="RECTANGLE"; l.size=.8; l.size_y=.2; z.l=l; q=link(bpy.data.objects.new("ql",l)); q.location=(0,-.10,-.20); q.rotation_euler=(rad(-18),0,0); q.visible_camera=False; q.visible_glossy=False; z.lo=q
        z.bend=None
        for x in z.body+[q]: x.parent=z.e
        ANIM.append((z.e,z.at))
    def bendable(z): z.bend,z.sk=bendframe(z.fm,z.h); z.bend.parent=z.e
    def at(z,f): p,w,r=z.fn(f); return Vector(p),R3(r).to_quaternion() if not isinstance(r,Quaternion) else r,(max(w,1e-3),)*3
    def text(z,s,b=0):
        for q,v in zip(z.al,(s,b)): q.default_value=v
    def colour(z,t,e=3.2):
        c=[lerp(a,b,t) for a,b in zip(COP,GRN)]; a,b=em_of(z.fm); a.default_value=e; b.default_value=(*c,1); z.l.color=c; P(z.cuf).inputs["Base Color"].default_value=(*[lerp(a,b,t) for a,b in zip((.62,.30,.16),(.06,.30,.05))],1)
    def show(z,on):
        for x in z.body+[z.lo]+([z.bend] if z.bend else []): x.hide_render=not on
def track(K): # states joined by eased moves: (frame, position, width, (yaw, pitch, roll))
    def fn(f):
        if f<=K[0][0]: a=K[0]; return a[1],a[2],a[3]
        for a,b in zip(K[:-1],K[1:]):
            if f<=b[0]: t=ss(a[0],b[0],f); return tuple(lerp(i,j,t) for i,j in zip(a[1],b[1])),math.exp(lerp(math.log(a[2]),math.log(b[2]),t)),tuple(lerp(i,j,t) for i,j in zip(a[3],b[3]))
        a=K[-1]; return a[1],a[2],a[3]
    return fn
Q={"q1":((-1.12,-2.6,6.22),2.85,(4,0,-2),(-5.5,-10.5,7.4),(ENT[0]-7,ENT[0]+16),(-12.5,21,29),17.5,(5,-40,-4)),
   "q2":((1.40,-3.0,4.98),2.6,(-10,0,2),(10.5,3.0,4.6),(ENT[1]-7,ENT[1]+15),(11,34,33),17.5,(-5,-40,-3)),
   "q3":((-1.18,-3.6,3.80),2.45,(8,0,-2),(-10.5,-1.0,3.4),(ENT[2]-7,ENT[2]+14),(-11.5,-8,20),16.5,(6,-40,3)),
   "q4":((1.46,-4.6,2.61),2.35,(-8,0,2),(4.8,-12.0,.7),(ENT[3]-7,ENT[3]+13),(12.5,3,22),16.5,(-7,-40,4))}
VV=lambda f:min(1.,max(0.,(LD(f)-LD(182))/(LD(246)-LD(182))))
END={"q1":[(249,(21.7,-33,1.),.4,(0,-60,0)),(262,(0,CY,1.4),6.6,(90,-90,0))],"q2":[(246,None,0,0),(306,(13.4,YS+.1,2.2),.3,(0,-20,0)),(325,(13.4,YS+.2,4.7),8.8,face(325))],"q3":[(246,None,0,0),(390,(XA,YS+.1,2.9),.16,(26,46,0)),(402,(XA,YS+.1,3.45),5.15,(8,-4,0)),(404,(XA,YS+.1,3.45),5.15,(8,-4,0)),(420,(XA,YS+.1,3.45),5.15,(4,-184,0)),(446,(XA,YS+.1,3.45),5.1,(-4,-186,0)),(454,(XA,YS+.1,2.9),.16,(-20,-225,0))],"q4":[(246,None,0,0),(440,(-9,24,18),9,(0,-50,0)),(444,(-9,24,18),9,(0,-50,0)),(467,(0,CY,.9),7.2,(90,-90,0))]}
ICON=lambda k:(lambda px:((px/1100-.5)*50,-33.4+(.5-FY/800)*36.36,.6))(dict(q1=931,q2=677,q3=423,q4=169)[k])
FY=415
def street(k,i):
    o1,w1,r1,o0,(a0,a1),p2,w2,r2=Q[k]; tr=track([(246 if e[1] is None and False else (246 if k=="q1" else END[k][0][0]),p2,w2,r2)]+[e for e in END[k] if e[1] is not None])
    def fn(f):
        if f>246: return tr(f)
        g0=211+2.5*i; go=ss(g0,g0+15,f)
        u=1-(1-ss(a0,a1,f))**1.6; v=VV(f); b=Vector(o0).lerp(Vector(o1),u); w1_=w1
        if k=="q1": hh=1-ss(ENT[1]-8,ENT[1]+14,f); b=b.lerp(Vector((.1,-2.8,3.55)),hh*u); w1_=w1+1.20*hh
        b=b+Vector((0,CY+(V*ago(f) if f<=F0 else 0),.05*math.sin(tau(f)*.16+i*1.7))); sp=1-u; ro=[lerp(r1[j],r2[j],v) for j in(0,1,2)]
        b=b.lerp(Vector(p2),v)
        if f>a1-8:
            wd=w1_*(w2/w1_)**v; p_,q_=campose(f); M_=q_.to_matrix(); c_=M_.transposed()@(b-p_); dz=-c_.z; hw=dz*.5*9/16; hh_=dz*.5; lim=max(0,hw*.86-wd*.53); k_=ss(a1-8,a1+4,f); so=lambda x:hw*.05*math.log1p(math.exp(min(50,x/(hw*.05)))); dx=so(-lim-c_.x)-so(c_.x-lim); dy=-so(c_.y+wd*.17-hh_*.84); b=b+M_@Vector((dx*k_,dy*k_,0))
        b=b.lerp(Vector(ICON(k)),go)+Vector((0,0,7*math.sin(math.pi*go)))
        return tuple(b),w1_*(w2/w1_)**v*(1-.80*go**1.5)*(1-ss(g0+13,g0+18,f)),(ro[0]*(1-go)+(38*sp if k!="q1" else -30*sp),lerp(ro[1]-14*sp,-70,go),ro[2]*(1-go)+12*sp)
    return fn
PN={}
for i,k in enumerate(Q): PN[k]=Panel(k,back="c00" if k=="q3" else None); PN[k].fn=street(k,i)
PN["q1"].bendable(); PN["q4"].bendable()
# answers
PN["a1"]=Panel("a1",col=GRN); PN["a1"].fn=track([(277,(XA,YS,1.),.3,(-10,-34,0)),(288,(4.4,-15.2,3.2),16.5,(-10,-36,2)),(308,(4.4,-15.2,3.2),16.5,(-10,-36,2)),(319,(XA,YS,1.),.2,(-6,-20,0))])
HW=4.4; f_=face(330); PN["h1"]=Panel("h1",h=320/550.); PN["h2"]=Panel("h2",h=320/550.)
PN["h1"].fn=track([(330,(13.4-HW/2,YS+.2,4.7),HW,f_),(345,(XA,YS,3.75),4.5,(5,-6,0)),(384,(XA,YS,3.75),4.5,(5,-6,0)),(397,(XA,YS,.2),.2,(5,-80,0))])
PN["h2"].fn=track([(330,(13.4+HW/2,YS+.2,4.7),HW,f_),(345,(XO,YS,3.75),4.5,(-5,-6,0)),(384,(XO,YS,3.75),4.5,(-5,-6,0)),(397,(XO,YS,.2),.2,(-5,-80,0))])
PN["a4"]=Panel("m00",col=GRN)
def a4(f):
    az,s=rad(cv(2,f)),ss(468,481,f)*(1-ss(513,523,f)); return (5.3*s*math.sin(az),CY-.6-5.3*s*math.cos(az),1.0+.9*s),max(.05,6.5*s),face(f,.8)
PN["a4"].fn=a4
def seq(img,pre,i): img.image=SEQ[(pre,i)]
SEQ={(p_,i):bpy.data.images.load(f"{HERE}/t/{p_}{i:02d}.png") for p_ in"cm" for i in range(26)}
# route on the ground, drawn from the car to the platform
u=np.linspace(.13,.86,140); q=np.array([onpath(a) for a in u]); t=np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; nn=np.c_[-t[:,1],t[:,0]]; RT=mat("route",(0,0,0),0,.5,em=2.6,emc=GRN); vz=np.where(q[:,0]>6.2,.125,.0)
L_=[]
for a_,b_ in((-.20,.20),(-.86,-.79),(.79,.86)): v=np.concatenate([np.c_[q+a_*nn,vz],np.c_[q+b_*nn,vz]]); i=np.arange(139); L_.append((v,np.stack([i,140+i,141+i,i+1],1)))
ro_=mesh("route",*merge(L_),RT)
N=RT.node_tree.nodes; K=RT.node_tree.links.new; ou=next(x for x in N if x.type=="OUTPUT_MATERIAL"); ge=N.new("ShaderNodeNewGeometry"); sp=N.new("ShaderNodeSeparateXYZ"); K(ge.outputs["Position"],sp.inputs[0]); gt=N.new("ShaderNodeMath"); gt.operation="GREATER_THAN"; K(sp.outputs[1],gt.inputs[0]); RC=gt.inputs[1]; t=N.new("ShaderNodeBsdfTransparent"); x=N.new("ShaderNodeMixShader"); s0=ou.inputs[0].links[0].from_socket; K(gt.outputs[0],x.inputs[0]); K(t.outputs[0],x.inputs[1]); K(s0,x.inputs[2]); K(x.outputs[0],ou.inputs[0])
PINM=mat("pin",(.05,.5,.03),0,.25,coat=1,em=1.6,emc=GRN); PIN=lathe([(1e-3,0),(.10,.9),(.62,2.2),(.85,2.9),(.72,3.55),(.35,3.95),(1e-3,4.05)],PINM,48,name="pin"); ANIM.append((PIN,lambda f:(Vector((XA,YS,.4+6*(1-ss(272,282,f)))),None,(max(1e-3,1.25*ss(272,279,f)*(1-ss(308,320,f))),)*3)))
PWM=mat("pin2",(.30,.50,.75),0,.3,coat=1,em=1.5,emc=(.45,.72,1)); PW=[]
for k_,(x_,y_) in enumerate(((-3.9,24.5),(3.4,34.),(-4.2,43.))):
    o=PIN.copy(); o.data=PIN.data.copy(); o.data.materials.clear(); o.data.materials.append(PWM); link(o); PW.append(o); ANIM.append((o,lambda f,x_=x_,y_=y_,d=2.5*k_:(Vector((x_,y_,.1+5*(1-ss(262+d,271+d,f)))),None,(max(1e-3,1.15*ss(262+d,269+d,f)*(1-.3*ss(280,288,f))*(1-ss(306,318,f))),)*3)))
# time dial: 72 marks around the car
DT=[]; GRE0=em_of(GRE)[0].default_value
for k in range(72): a=math.pi/2-2*math.pi*k/72; DT.append(boxes([((4.25,0,.0),(.62 if k%6==0 else .36,.11,.05))],GRE,0,"tick",at(0,CY,.02,a)))
DIM=mat("dim",(.05,.12,.16),.2,.4,em=.35,emc=(.2,.5,.8))
# the closing ring: twisted copper, first glowing green on the ground
CR_=mat("ringcu",(.86,.41,.22),1,.22,em=.1,emc=(1,.36,.14)); ph=np.linspace(0,2*np.pi,900); st_=[]
for j in range(3): tw=ph*46+j*2*np.pi/3; r_=3.+.09*np.cos(tw); q=np.stack([r_*np.cos(ph),.09*np.sin(tw),r_*np.sin(ph)],1); t,a,b=frame(q,(0,1,.0001)); st_.append(sweep(q,a,b,.088,10))
RG=mesh("ring",*merge(st_),CR_,True); co=np.zeros(len(RG.data.vertices)*3,np.float32); RG.data.vertices.foreach_get("co",co); co=co.reshape(-1,3); an=np.arctan2(co[:,2],co[:,0]); R_=np.stack([3*np.cos(an),0*an,3*np.sin(an)],1); HW_,HH_,HY,HZ_=3.56,7.4,-11.3,4.75; q_=rrect(HW_+.02,HH_+.02,.62,900); q_=np.roll(q_,-int(np.argmin(np.where(q_[:,0]>0,abs(q_[:,2]),9))),0); u_=(an%(2*np.pi))/(2*np.pi)*900; PHX=np.stack([np.interp(u_,np.arange(901),np.r_[q_[:,i],q_[:1,i]]) for i in range(3)],1); RG.shape_key_add(name="B"); RGT=RG.shape_key_add(name="thin"); RGT.data.foreach_set("co",(PHX+(co-R_)*.45).astype(np.float32).ravel())
def ringat(f): t=ss5(784,812,f); return Vector((XA,lerp(HY-.17+.34,YS-.2,t),lerp(HZ_,8.15,t))),R3((0,7*t,0)).to_quaternion(),(lerp(1,.70,t),)*3
ANIM.append((RG,ringat))
RL=[area((XA-5,YS-6,10),(XA,YS,8),3,1,(1,.93,.85)),area((XA+5,YS-5,6.5),(XA,YS,8),2.4,1,(.6,.8,1)),area((XA,YS-5,13),(XA,YS,8),3,1,(1,.9,.8))]
RGC=bpy.data.collections.new("ringlight"); RGC.objects.link(RG)
for l in RL: l.light_linking.receiver_collection=RGC
# --- the phone and the surface it lies on
PT_=Matrix.Translation((0,0,-.55))@Matrix.Rotation(rad(-90),4,"X"); PHF=mat("phoneframe",(.85,.42,.24),1,.26,em=.12,emc=(1,.36,.14)); slab(55,113,9.4,-.35,5.5,PHF,1.1,PT_@Matrix.Translation((0,.45,0)),"phone"); boxes([((27.7,14,-3.2),(.7,12,1.6)),((-27.7,20,-3.2),(.7,7,1.6)),((-27.7,10,-3.2),(.7,7,1.6))],PHF,.3,"btn")
PHD=mat("phonedark",(.004,.005,.007),.3,.35); PHL=mat("phoneline",(.34,.17,.10),.6,.45); yf=-56.95
boxes([((0,yf-.02,-3.4),(8.6,.5,2.1))],PHD,.5,"btn"); boxes([((sx*(8+1.9*i),yf-.02,-3.4),(.95,.5,.95)) for sx in(-1,1) for i in range(5)],PHD,.2,"btn"); boxes([((sx*27.48,y_,-3.55),(.16,.45,3.5)) for sx in(-1,1) for y_ in(-44,45)],PHL,0,"btn")
GL=mat("phoneglass",(.004,.010,.022),0,.17,coat=1,em=1,emc=(.0045,.0145,.034)); slab(53,111,8.5,-.40,.3,GL,0,PT_); ISL=mat("island",(.001,.001,.002),0,.2); slab(13,3.2,1.6,-.44,.1,ISL,0,Matrix.Translation((0,52.2,-.55))@Matrix.Rotation(rad(-90),4,"X"))
UI=Matrix.Translation((0,-33.4,-.2))@Matrix.Rotation(rad(-90),4,"X"); UP=[pic(f"t/{k}.png",50,50*800/1100,-.10,UI,1.2) for k in("ui0","uif")]; um=[next(x for x in o.data.materials[0].node_tree.nodes if x.type=="EMISSION") for o in UP]; ua=[fadeable(o) for o in UP]
boxes([((0,0,-8),(1600,1600,2))],mat("table",(.010,.026,.055),0,.38,var=.05,bs=.05),0,"table")
PH=[o for o in bpy.data.objects if o.name.split(".")[0] in("phone","btn","table") or o in UP or (o.type=="MESH" and o.data.materials and o.data.materials[0] in(GL,ISL))]
LT=[area((-55,-20,60),(-5,5,0),34,1,(.50,.72,1)),area((52,46,40),(5,10,0),24,1,(1,.58,.30)),area((0,-85,34),(0,-30,0),26,1,(.70,.85,1)),area((0,75,46),(0,30,0),40,1,(.25,.50,1))]; LP=(66000,52000,42000,50000)
for l in LT: l.visible_glossy=False
GS=area((0,73.6,44.6),(0,28.6,-1.4),40,1,(.25,.50,1)); GS.visible_diffuse=False
FC=bpy.data.collections.new("phoneframe_"); [FC.objects.link(o) for o in bpy.data.objects if o.type=="MESH" and o.data.materials and o.data.materials[0]==PHF]
GC=bpy.data.collections.new("phoneglass_"); [GC.objects.link(o) for o in bpy.data.objects if o.type=="MESH" and o.data.materials and o.data.materials[0]==GL]
FL=[area((-14,-130,16),(0,-56,-3),46,1,(1,.90,.80),9),area((60,-118,22),(20,-50,-3),30,1,(.62,.80,1),9),area((-46,30,92),(0,-38,0),9,1,(.62,.82,1),70)]; FLP=(60000,30000,2600)
for l,k in zip(FL,(FC,FC,GC)): l.light_linking.receiver_collection=k; l.visible_diffuse=False
HP=link(bpy.data.objects.new("hero",None)); I_=Matrix.Identity(4); HF_=mat("heroframe",(.85,.42,.24),1,.20); HG=mat("heroglass",(.002,.004,.008),0,.06,coat=1); HB=mat("heroback",(.010,.030,.070),.25,.42); HL=mat("herolens",(.002,.003,.006),0,.04,coat=1); HN=mat("heroline",(.34,.17,.10),.6,.45)
def cyl(x,z_,r,y0,y1,m): o=slab(2*r,2*r,r*.999,y0,y1,m,.012,Matrix.Translation((x,0,z_)),"hl"); return o
hp=[slab(HW_,HH_,.62,0,.34,HF_,.075,I_,"hero1"),slab(HW_-.09,HH_-.09,.58,-.014,.05,HG,.012,I_,"hero2"),slab(HW_-.09,HH_-.09,.58,.30,.356,HB,.012,I_,"hero3"),slab(1.50,1.62,.38,.35,.43,HB,.03,Matrix.Translation((.84,0,2.68)),"hero4")]
for x_,z_ in((.50,3.04),(.50,2.32),(1.17,2.68)): hp+=[cyl(x_,z_,.30,.42,.50,HF_),cyl(x_,z_,.245,.43,.512,HL)]
hp+=[boxes([((HW_/2+.012,.17,1.1),(.05,.13,1.0)),((-HW_/2-.012,.17,1.6),(.05,.13,.6)),((-HW_/2-.012,.17,.75),(.05,.13,.6))],HF_,.02,"hbtn"),boxes([((0,.17,-HH_/2),(.62,.13,.04)),]+[((sx*(.62+.15*i),.17,-HH_/2),(.07,.07,.04)) for sx in(-1,1) for i in range(5)],HG,.02,"hport"),boxes([((sx*(HW_/2+.001),.17,zz),(.012,.345,.035)) for sx in(-1,1) for zz in(-2.9,2.9)],HN,0,"hline")]
HS=pic("t/hero.png",HW_-.17,(HW_-.17)*2296/1080,-.0175,I_,1.6,"hero_ui"); HA=fadeable(HS); hp.append(HS)
for o in hp: o.parent=HP
YK=np.array([(600,-204),(646,-200),(680,-178),(700,-140),(722,-65),(740,-15),(756,0),(900,0)],float); yx=np.arange(600,900.1,.5); yy=gaussian_filter1d(PchipInterpolator(YK[:,0],YK[:,1])(yx),8,mode="nearest")
def hero(f): return Vector((XA,HY+.17,lerp(-4.6,HZ_,ss5(645,699,f)))),R3((float(np.interp(f,yx,yy)),0,0)).to_quaternion(),None
# turn about the middle of its thickness
for o in hp: o.location.y-=.17
ANIM.append((HP,hero))
HDS=[]
for m in(HF_,HG,HB,HL,HN):
    N=m.node_tree.nodes; K=m.node_tree.links.new; ou=next(x for x in N if x.type=="OUTPUT_MATERIAL"); t=N.new("ShaderNodeBsdfTransparent"); x=N.new("ShaderNodeMixShader"); K(ou.inputs[0].links[0].from_socket,x.inputs[1]); K(t.outputs[0],x.inputs[2]); x.inputs[0].default_value=0; HDS.append(x.inputs[0]); K(x.outputs[0],ou.inputs[0])
HC=bpy.data.collections.new("herolit"); [HC.objects.link(o) for o in hp]
HLT=[area((XA-7,HY-5,8),(XA,HY,4.2),1.6,1,(.72,.86,1),8),area((XA+7.5,HY-3,5),(XA,HY,4.2),1.4,1,(1,.90,.80),8),area((XA+1,HY-7,12),(XA,HY,5),5,1,(.80,.90,1),2),area((XA-3,HY+6,9),(XA,HY,5),3,1,(1,.72,.50),3)]; HLP=(900,800,500,700)
HE=bpy.data.collections.new("heroedge"); [HE.objects.link(o) for o in hp if o.data.materials[0]==HF_]; HLT.append(area((XA-6,HY-6,9),(XA,HY,4.5),2.6,1,(.66,.82,1),9)); HLP=HLP+(1100,)
for i_,l in enumerate(HLT): l.light_linking.receiver_collection=HE if i_<2 else HC
SLIT=mat("slit",(0,0,0),0,.5,em=0,emc=(1,.40,.13)); q_=rrect(HW_+.5,.95,.40,200); q2_=rrect(HW_+.38,.83,.34,200); i=np.arange(200); k_=(i+1)%200; slo=mesh("slit",np.concatenate([np.c_[q_[:,0],q_[:,2],0*i],np.c_[q2_[:,0],q2_[:,2],0*i]]),np.stack([i,k_,200+k_,200+i],1),SLIT); slo.location=(XA,HY+.17,.13); slo.rotation_euler=(0,0,rad(-206)); SLP=(XA,HY,.6); SLL=area((XA,HY+.17,.16),(XA,HY+.17,5),3.2,1,(1,.50,.22),.6)
# a soft box that travels with the camera: one clean reflection across the glass panels
PGC=bpy.data.collections.new("panelglass"); [PGC.objects.link(o) for z in PN.values() for o in z.body if o is not z.pic and o is not z.bk]
PBX=area((0,0,0),(0,1,0),1,1,(.75,.88,1),1); PBX.light_linking.receiver_collection=PGC; PBX.visible_diffuse=False; PBX.data.shape="RECTANGLE"; PBX.rotation_mode="QUATERNION"
def boxat(f): p_,q_=campose(f); D_=math.exp(LD(f)); M_=q_.to_matrix(); return p_+M_@Vector((-.55*D_,.50*D_,.25*D_)),(M_@Vector((.45,-.45,-.77))).to_track_quat("-Z","Y"),None
ANIM.append((PBX,boxat))
# --- haze: every surface fades towards the night air with distance, only in the street
DIS=[]
for m in XMAT:
    N=m.node_tree.nodes; K=m.node_tree.links.new; ou=next(x for x in N if x.type=="OUTPUT_MATERIAL"); t=N.new("ShaderNodeBsdfTransparent"); x=N.new("ShaderNodeMixShader"); K(ou.inputs[0].links[0].from_socket,x.inputs[1]); K(t.outputs[0],x.inputs[2]); x.inputs[0].default_value=0; DIS.append(x.inputs[0]); m["ext"]=1
N=PVX.node_tree.nodes; K=PVX.node_tree.links.new; ou=next(x for x in N if x.type=="OUTPUT_MATERIAL"); t=N.new("ShaderNodeBsdfTransparent"); x=N.new("ShaderNodeMixShader"); K(ou.inputs[0].links[0].from_socket,x.inputs[1]); K(t.outputs[0],x.inputs[2]); PVF=x.inputs[0]
FOG=[]; FAR=[]; FE=[]
for m in bpy.data.materials:
    if not m.node_tree: continue
    N=m.node_tree.nodes; K=m.node_tree.links.new; ou=next((x for x in N if x.type=="OUTPUT_MATERIAL"),None)
    if not ou or not ou.inputs[0].links or m.name.startswith("t/") or m.name.split(".")[0] in("edge","ringcu","pglass","heroframe","heroglass","heroback","herolens","heroline","slit") or m.name in("rain",): continue
    s0=ou.inputs[0].links[0].from_socket; c=N.new("ShaderNodeCameraData"); r=N.new("ShaderNodeMapRange"); r.inputs[1].default_value=13; r.inputs[2].default_value=58; FAR.append(r.inputs[2]); r.inputs[3].default_value=0; r.inputs[4].default_value=1.; K(c.outputs["View Distance"],r.inputs[0]); lp=N.new("ShaderNodeLightPath"); q=N.new("ShaderNodeMath"); q.operation="MULTIPLY"; K(r.outputs[0],q.inputs[0]); K(lp.outputs["Is Camera Ray"],q.inputs[1]); q2=N.new("ShaderNodeMath"); q2.operation="MULTIPLY"; K(q.outputs[0],q2.inputs[0]); FOG.append(q2.inputs[1]); em=N.new("ShaderNodeEmission"); em.inputs[0].default_value=(*HZ,1); FE.append(em.inputs[0]); x=N.new("ShaderNodeMixShader"); K(q2.outputs[0],x.inputs[0]); K(s0,x.inputs[1]); K(em.outputs[0],x.inputs[2]); K(x.outputs[0],ou.inputs[0]); m.cycles.emission_sampling=m.cycles.emission_sampling
c=bpy.data.cameras.new("c"); cam=link(bpy.data.objects.new("c",c)); S.camera=cam; c.sensor_fit="VERTICAL"; c.sensor_height=24; c.lens=24; c.clip_start=.05; c.clip_end=3000; ANIM.append((cam,lambda f:(*campose(f),None)))
for o,_ in ANIM: o.rotation_mode="QUATERNION"
import json; ME={}
for n_f in range(860,NF):
    f=TW(n_f); p_,q_=campose(f); M_=q_.to_matrix().transposed(); o_,_,sc=ringat(f); v=M_@(o_-p_); ME[n_f]=(.5+v.x/-v.z*c.lens/24*16/9,.5-v.y/-v.z*c.lens/24,(3.-.178)*sc[0]/-v.z*c.lens/24*16/9)
json.dump(ME,open(HERE+"/meta.json","w"))
if os.environ.get("META"): print({k:[round(x,3) for x in ME[k]] for k in(915,960,1007)}); sys.exit()
if os.environ.get("CARDS"): exec(open(HERE+"/cards.py").read(),globals()); sys.exit()
S.render.engine="CYCLES"; y_=S.cycles; y_.samples=SP; y_.use_adaptive_sampling=True; y_.adaptive_threshold=.03; y_.use_denoising=True; y_.max_bounces=5; y_.glossy_bounces=3; y_.transparent_max_bounces=48; y_.sample_clamp_indirect=3; y_.caustics_reflective=False; y_.caustics_refractive=False
S.render.use_persistent_data=True; S.render.use_motion_blur=True; S.render.motion_blur_shutter=.42; S.render.resolution_x=WD; S.render.resolution_y=WD*16//9; S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Medium High Contrast"; S.render.image_settings.file_format="PNG"; os.makedirs(OUT,exist_ok=True); import time
for n in FR:
    f=TW(n); o=f"{OUT}/{n:04d}.png"
    if os.path.exists(o): continue
    t0=time.time(); S.frame_set(n)
    for o,fn in ANIM:
        o.animation_data_clear(); pq=None
        for d in(-.5,.5):
            ff=TW(n+d) if n else 0; l_,q_,s_=fn(ff)
            if l_ is not None: o.location=l_; o.keyframe_insert("location",frame=n+d)
            if q_ is not None:
                q_=q_.copy()
                if pq and q_.dot(pq)<0: q_.negate()
                pq=q_; o.rotation_quaternion=q_; o.keyframe_insert("rotation_quaternion",frame=n+d)
            if s_ is not None: o.scale=s_; o.keyframe_insert("scale",frame=n+d)
    rn.animation_data_clear(); b_=15*math.floor(rainz(f)/15)
    for d in(-.5,.5): rn.location=(0,0,rainz(TW(n+d))-b_-15); rn.keyframe_insert("location",frame=n+d)
    D=math.exp(LD(f)); c.clip_start=2.2 if f<186 else min(6.,max(2.2,D*.28)); far=ss(math.log(24),math.log(100),LD(f)); end=ss(700,790,f)
    rn.hide_render=D>50; rn.location.z=rn.location.z
    for q in DIS: q.default_value=ss(F0+4,F0+34,f)
    for q in EXT: q.hide_render=f>=F0+34
    pv=ss(311,324,f)*(1-ss(474,484,f))+ss(579,591,f); PVE.hide_render=pv<=0; PVF.default_value=1-pv
    for q in STB: q.hide_render=f>=588 # the occupied place has done its job; it is out of the picture when it goes
    for q in PH: q.hide_render=f<194
    for q in SL: q.data.energy=120*(1-.85*far)*(1-.6*end)
    for q in FOG: q.default_value=1-ss(math.log(22),math.log(58),LD(f))
    NV=(.0062,.0195,.048); hz=[lerp(i,j,end) for i,j in zip(HZ,NV)]
    for q in FE: q.default_value=(*hz,1)
    SKY[0].color=(*hz,1); SKY[1].color=(*[lerp(i,j,end) for i,j in zip((.0035,.010,.028),NV)],1); P(rn.data.materials[0]).inputs["Emission Strength"].default_value=.55*(1-.62*end)*(1-.45*ss(680,715,f)*(1-ss(788,805,f)))*(1-.35*ss(188,204,f)*(1-ss(560,590,f)))
    for q in FAR: q.default_value=lerp(58,21,end)
    for l,p_ in zip(LT,LP): l.data.energy=p_*max(far,.22*(1-end)*ss(F0+4,206,f))
    um[0].inputs[1].default_value=(.02+1.18*ss(206,230,f))*(1-ss(246,260,f)); um[1].inputs[1].default_value=(.05+1.15*ss(518,536,f))*(1-ss(588,603,f)); UP[0].hide_render=f<194 or f>=322; UP[1].hide_render=not 508<=f<604
    ua[0].default_value=ss(212,224,f)*(1-ss(248,256,f)); ua[1].default_value=ss(520,530,f)*(1-ss(562,569,f)); GS.data.energy=LP[3]*max(far,.22*(1-end))*ss(math.log(30),math.log(57),LD(f)); c_=ss(200,214,f)*(1-ss(250,262,f))+ss(514,528,f)*(1-ss(564,580,f))
    for l,p_ in zip(FL,FLP): l.data.energy=p_*c_
    P(GL).inputs["Emission Strength"].default_value=.15+.85*ss(196,222,f)
    FC_=ss(404,418,f)*(1-ss(448,458,f)); FT=ss(470,482,f)*(1-ss(512,524,f)) # cost and time: the figure is the brightest thing in the frame
    # questions become answers
    z=PN["q1"]; z.show(f<230 or 249<f<330); t=ss(256,268,f); z.colour(t); z.text(1-ss(252,260,f)); z.sk.value=t; z.bend.hide_render=not 256<=f<330
    for x in z.body+[z.lo]: x.hide_render=x.hide_render or f>=258
    z=PN["q2"]; z.show(f<232 or 306<f<330); z.text(1-ss(323,330,f)); z.colour(0)
    z=PN["q3"]; z.show(f<235 or 390<f<454); [setattr(x,"visible_glossy",not 300<=f<404) for x in z.body]; t=ss(406,416,f); z.colour(t); z.text(1. if f<412 else 0,1. if f>=409 else 0); seq(next(x for x in z.bk.data.materials[0].node_tree.nodes if x.type=="TEX_IMAGE"),"c",int(min(25,max(0,(f-411)*2.1))))
    z=PN["q4"]; z.show(f<237 or 400<f<586); t=ss(461,473,f); z.colour(ss(466,480,f),3.2*(1-ss(574,585,f))*(1-.80*FT)); z.text(1-ss(456,464,f)); z.sk.value=t; z.bend.hide_render=not 461<=f<586
    for x in z.body+[z.lo]: x.hide_render=x.hide_render or f>=463
    PN["a1"].show(277<f<319); PN["h1"].show(330<=f<397); PN["h2"].show(330<=f<397); PN["h1"].colour(ss(332,340,f)); PN["h1"].text(ss(331,338,f)); PN["h2"].colour(0); PN["h2"].text(ss(331,338,f))
    z=PN["a4"]; z.show(468<f<523); seq(next(x for x in z.tm if x.type=="TEX_IMAGE"),"m",int(min(25,max(0,(f-470)*2.1))))
    for z in PN.values(): z.l.energy=min(9*max(z.fn(f)[1],.01)**2,2600)*(1 if f<250 else .6)
    a,b=em_of(GA); t=ss(334,342,f); a.default_value=lerp(.5,3.,max(t,ss(278,284,f)*(1-ss(306,318,f))))*(1-.88*FC_); b.default_value=(*[lerp(i,j,max(t,ss(278,284,f)*(1-ss(306,318,f)))) for i,j in zip((.45,.62,.85),GRN)],1)
    RC.default_value=lerp(8.5,-6,ss(262,280,f)); ro_.hide_render=f<264; P(RT).inputs["Emission Strength"].default_value=2.0*(1-ss(632,650,f))*(1-.45*ss(596,606,f))*(1-.86*max(FC_,FT))
    lit=72*ss(468,484,f)*35/60; em_of(GRE)[0].default_value=GRE0*(1-.72*FT)
    for k,o in enumerate(DT): o.hide_render=not 470<=f<574; o.data.materials[0]=GRE if k<lit else DIM
    RGT.value=1-ss5(784,808,f); RG.hide_render=f<778; P(CR_).inputs["Emission Strength"].default_value=.10
    for l,p_ in zip(RL,(700,420,420)): l.data.energy=p_*ss(770,790,f)
    for q in PW: q.hide_render=not 262<f<319
    S.render.motion_blur_shutter=.34-.12*ss(196,206,f)*(1-ss(250,258,f))-.12*ss(646,660,f)
    c.clip_start+=(8.2-c.clip_start)*ss(690,704,f)*(1-ss(788,800,f))
    hv=f>646 and f<800
    for o in hp: o.hide_render=not hv
    dz=ss(782,796,f); HA.default_value=ss(721,733,f)*(1-ss(778,790,f))
    for x in HDS: x.default_value=dz
    a=ss(646,672,f)*(1-ss(774,790,f)); [setattr(l.data,"energy",p_*a*(1 if i_ in(0,1,4) else (1-ss(708,714,f)*(1-ss(728,740,f)))*(1-ss(766,777,f)))) for i_,(l,p_) in enumerate(zip(HLT,HLP))]; P(HG).inputs["Roughness"].default_value=.06+.24*(1-ss(728,742,f)); sl=ss(640,652,f)*(1-ss(694,712,f)); P(SLIT).inputs["Emission Strength"].default_value=.55*sl; SLL.data.energy=45*sl; slo.hide_render=True
    PBX.data.size=.10*D; PBX.data.size_y=1.1*D; PBX.data.energy=.9*D*D*(1 if f<600 else 0)
    for l in bpy.data.lights: l.energy=max(l.energy,.01) # a lamp at exactly zero is dropped and not picked up again
    exec(os.environ.get("KILL",""))
    if os.environ.get("DRY"): continue
    S.render.filepath=o_ if False else f"{OUT}/{n:04d}.png"; bpy.ops.render.render(write_still=True); print("FR",n,round(f,1),round(time.time()-t0,1),flush=True)
