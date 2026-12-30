"""Revised motion tests after the review of the first full animation. usage: ASSETS=dir python3 anim3.py SHOT(1-6) OUTDIR WIDTH SPP first last [step] [frames,list]
Each shot is keyed so that it passes through its approved still. Local frames at 24 fps, see LEN."""
import os,sys
SH,OD,WD,SP=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); F0,F1=int(sys.argv[5]),int(sys.argv[6]); ST=int(sys.argv[7]) if len(sys.argv)>7 else 1; FL=[int(a) for a in sys.argv[8].split(",")] if len(sys.argv)>8 else list(range(F0,F1,ST))
exec(open(__file__.replace("anim3.py","world.py")).read())
_s=open(__file__.replace("anim3.py","shots.py")).read(); U=.029; u=lambda p:np.array([x*U for x in p]); exec(_s[_s.index("T=lambda"):_s.index('if SH=="1"')].replace("def coil_tray(ring=WL)","def coil_tray(ring=WL)"))
exec(open(__file__.replace("anim3.py","real.py")).read())
# HND: extra frames at the end, for the blend into the next scene
LEN={"1":96,"2":88,"3":96,"4":112,"5":144,"6":120}; HND=0; NF=LEN[SH]; R_=range(-22,NF+24)
def ss(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def pch(K,t): # smooth path through (frame,value) keys, no overshoot
    x=np.array([k[0] for k in K],float); y=np.array([k[1] for k in K],float); h=np.diff(x); d=np.diff(y)/h; m=np.zeros(len(x))
    for i in range(1,len(x)-1): m[i]=0 if d[i-1]*d[i]<=0 else 2*d[i-1]*d[i]/(d[i-1]+d[i])
    t=min(max(t,x[0]),x[-1]); i=min(int(np.searchsorted(x,t,side="right"))-1,len(h)-1); v=(t-x[i])/h[i]
    return float((2*v**3-3*v*v+1)*y[i]+(v**3-2*v*v+v)*h[i]*m[i]+(-2*v**3+3*v*v)*y[i+1]+(v**3-v*v)*h[i]*m[i+1])
def gsm(a,sig): # heavy camera head: gaussian smoothing over time
    k=np.exp(-.5*(np.arange(-4*sig,4*sig+1)/sig)**2); k/=k.sum(); return np.stack([np.convolve(np.pad(a[:,i],4*sig,mode="edge"),k,"valid") for i in range(a.shape[1])],1)
def cams(K,sig=5): # K: (frame,pos,target,lens,focus,fstop)
    fr=list(R_); A=np.array([[pch([(k[0],v) for k in K for v in [(*k[1],*k[2],k[3],k[4],k[5])[j]]],f) for j in range(9)] for f in fr]); A=gsm(A,sig); o=camera(A[0,:3],A[0,3:6],A[0,6],A[0,7],A[0,8]); c=o.data; o.rotation_mode="QUATERNION"; pq=None
    for f,a in zip(fr,A):
        q=(Vector(a[3:6])-Vector(a[:3])).to_track_quat("-Z","Y")
        if pq and q.dot(pq)<0: q.negate()
        pq=q.copy(); o.location=a[:3]; o.rotation_quaternion=q; c.lens=a[6]; c.dof.focus_distance=a[7]; c.dof.aperture_fstop=a[8]
        o.keyframe_insert("location",frame=f); o.keyframe_insert("rotation_quaternion",frame=f); c.keyframe_insert("lens",frame=f); c.dof.keyframe_insert("focus_distance",frame=f); c.dof.keyframe_insert("aperture_fstop",frame=f)
exec(open(__file__.replace("anim3.py","journey.py")).read())
def key(s,g,p="default_value"): # animate a node socket (or any property) with g(frame)
    for f in R_: setattr(s,p,g(f)); s.keyframe_insert(p,frame=f)
def ems(m): return P(m).inputs["Emission Strength"]
def rig(root): # rolling wheels; brake calipers stay with the body
    bpy.context.view_layer.update(); W=[]
    for o in list(bpy.data.objects):
        n=o.name.split(".")[0]
        if n.endswith("BrakePad"): M=o.matrix_world.copy(); w=o.parent; o.parent=w.parent; bpy.context.view_layer.update(); o.matrix_world=M
    for n in("FrontL","FrontR","RearL","RearR"):
        w=next(o for o in bpy.data.objects if o.name.split(".")[0]=="Wheel"+n); w.rotation_mode="QUATERNION"; ax=(w.matrix_world.to_3x3()@Vector((1,0,0))).normalized(); W.append((w,w.rotation_quaternion.copy(),1 if ax.y<0 else -1))
    return W
def drive(root,W,xf,rad=.372): # xf(frame): position along x; the car faces -x. Small pitch with acceleration gives it weight
    from mathutils import Quaternion
    x0=xf(0); z0=root.location.z; ac=np.array([xf(f+2)-2*xf(f)+xf(f-2) for f in R_])/4*576; ac=np.convolve(np.pad(ac,4,mode="edge"),np.ones(9)/9,"valid")
    for f,a in zip(R_,ac):
        x=xf(f); root.location=(x,0,z0); root.rotation_euler=(max(-.006,min(.006,-a*.0011)),0,-math.pi/2); root.keyframe_insert("location",frame=f); root.keyframe_insert("rotation_euler",frame=f)
        for w,q,s in W: n_=q@Quaternion((1,0,0),s*(x0-x)/rad); w.rotation_quaternion=-n_ if f!=R_[0] and n_.dot(w.rotation_quaternion)<0 else n_; w.keyframe_insert("rotation_quaternion",frame=f)
def head(): # steel ferrule that closes the front end of the cable; its local +z points forward
    return lathe([(1e-4,.034),(.010,.034),(.0165,.028),(.0215,.018),(.0215,-.030),(.0200,-.034)],STEEL,48,name="ferrule")
def reveal(hf): # the cable exists only behind its head (x < head): shader cut, the geometry never changes
    for m in(CU,CUD,GOLD):
        N=m.node_tree.nodes; K=m.node_tree.links.new; ou=next(q for q in N if q.type=="OUTPUT_MATERIAL"); l=ou.inputs[0].links[0].from_socket; g=N.new("ShaderNodeNewGeometry"); sp=N.new("ShaderNodeSeparateXYZ"); K(g.outputs["Position"],sp.inputs[0]); q=N.new("ShaderNodeMath"); q.operation="GREATER_THAN"; K(sp.outputs[0],q.inputs[0]); key(q.inputs[1],hf); t=N.new("ShaderNodeBsdfTransparent"); x=N.new("ShaderNodeMixShader"); K(q.outputs[0],x.inputs[0]); K(l,x.inputs[1]); K(t.outputs[0],x.inputs[2]); K(x.outputs[0],ou.inputs[0])
def follow(o,path,hf): # ferrule rides on the path
    o.rotation_mode="QUATERNION"
    for f in R_:
        x=hf(f); i=min(max(int(np.searchsorted(path[:,0],x)),2),len(path)-3); p=[np.interp(x,path[:,0],path[:,j]) for j in range(3)]; t=Vector(path[i+2]-path[i-2]); o.location=p; o.rotation_quaternion=t.to_track_quat("Z","Y"); o.keyframe_insert("location",frame=f); o.keyframe_insert("rotation_quaternion",frame=f)
SUB=1; step=None
if SH=="1": # one hero car, always whole and large in the frame; matt surfaces in front of it, so nothing mirrors a second car
    for m in(GRAN,GRAPH,CERAM): P(m).inputs["Roughness"].default_value=.62 if not P(m).inputs["Roughness"].is_linked else 0; [m.node_tree.links.remove(l) for l in list(P(m).inputs["Roughness"].links)]; P(m).inputs["Roughness"].default_value=.62; P(m).inputs["Specular IOR Level"].default_value=.25; P(m).inputs["Coat Weight"].default_value=0
    RG=mat("ringA",(.9,.95,1),0,.5,em=5,emc=(.86,.93,1)); daylight(238,30); paving_open(); platform(cover="matt",ring=RG); campus_open(); r=car(6.); W=rig(r)
    key(ems(RG),lambda f:1.1+3.9*ss(52,84,f)); T1=80; drive(r,W,lambda f:4.95+4.5*max(0,1-max(f,-2)/T1)**2 if f>=0 else 4.95+4.5*(1-f/T1)**2)
    cams([(-1,(-2.5,-2.75,.82),(6.6,.10,.62),31,9.5,5.6),(0,(-2.5,-2.75,.82),(6.6,.10,.62),31,9.5,5.6),(48,(-2.75,-2.60,.92),(4.6,-.02,.50),30,6.6,5.6),(96,(-3.45,-2.20,1.32),(3.3,-.02,.26),28,6.4,5.6)],10)
if SH=="2": # starts on the cells of one panel, sun moving over the glass, then one crane move down to the cable that leaves the array
    daylight(222,34,sun=4.6,sky=.62); paving(); hall_fronts(((HX0,-1),)); bess_hall(-44.85,True); boxes([((-67,0,.002),(44,2.6,.010))],GRAN,0,"lane")
    for x in(-30.6,-24.6,-18.6):
        for s in(-1,1): bess(x,s*3.22,math.radians(-90+s*51),.10,flip=s<0)
    x=np.linspace(-78,-20,6000); f=np.clip((-47-x)/12,0,1); f=f*f*(3-2*f); pa=np.c_[x,lane(x),np.full(6000,CR+.007)]; cable(even(pa,.012),trace=3)
    for y in(4.0,8.9,13.8):
        for x in(-65.6,-60.2,-54.8):
            for s in(-1,1): solar_table(x,s*y,4,30,1.10,-math.pi/2)
    building(T(96,2,-math.pi/2),84,18,5,seed=2)
    hf=lambda f:HX_(film(f)); reveal(hf); follow(head(),pa,hf)
    cams([(-1,(-69.2,2.15,2.05),(-65.4,3.55,1.72),26,3.6,8),(0,(-69.2,2.15,2.05),(-65.4,3.55,1.72),26,3.6,8),(22,(-69.7,1.55,1.80),(-63.5,2.9,1.45),25,4.2,8),(54,(-70.0,.42,.98),(-54,.5,1.25),23,5.5,9),(88,(-68.9,.10,.62),(-46,0,1.55),22,6.5,10)],9)
if SH=="3":
    LVA=mat("lva",(.06,.12,.07),0,.4,em=1.25,emc=(.52,1,.46)); N=LVA.node_tree.nodes; K=LVA.node_tree.links.new; g=N.new("ShaderNodeNewGeometry"); sp=N.new("ShaderNodeSeparateXYZ"); K(g.outputs["Position"],sp.inputs[0]); mr=N.new("ShaderNodeMapRange"); K(sp.outputs[2],mr.inputs[0]); lv=lambda f:1.07+1.16*(.10+.74*ss(20,84,f)); key(mr.inputs[1],lambda f:lv(f)-.012); key(mr.inputs[2],lambda f:lv(f)+.012); mr.inputs[3].default_value=1.25; mr.inputs[4].default_value=0; K(mr.outputs[0],ems(LVA)) if 0 else LVA.node_tree.links.new(mr.outputs[0],ems(LVA))
    daylight(238,34,sky=.9); hall_fronts(((HX0,-1),)); bess_hall(-44.85,True); boxes([((-67,0,.002),(44,2.6,.010))],GRAN,0,"lane2"); paving_open(); coil_tray(); campus_open(); car(5.7)
    for x in(-30.6,-24.6,-18.6):
        for s in(-1,1): bess(x,s*3.22,math.radians(-90+s*51),None,flip=s<0)
    x=np.linspace(-78,-1.6,6400); pa=np.c_[x,lane(x),np.full(6400,CR+.007)]; cable(even(pa,.012),trace=3)
    hf=lambda f:HX_(film(f)); reveal(hf); follow(head(),pa,hf)
    cams([(-1,(-35.1,1.55,1.30),(-30.3,-3.0,1.52),19,5.0,8),(0,(-35.1,1.55,1.30),(-30.3,-3.0,1.52),19,5.0,8),(34,(-35.3,1.15,1.34),(-29.4,-2.3,1.48),18.5,5.0,8),(72,(-36.0,.25,1.42),(-26,-.30,1.30),18,6.5,8),(96,(-36.1,.0,1.44),(-24,0,1.26),18,7.5,8)],10) # starts face to face with one storage unit, then opens to the whole hall
if SH=="4": # the platform winds its own coil: the ferrule locks to the drum, the drum turns and draws the cable in, turn by turn. One cable, never cut
    SUB=int(os.environ.get("SUB",3)); daylight(238,34); paving_open(); coil_tray(); campus_open(); r=car(5.7); W=rig(r); drive(r,W,lambda f:X45(film(f))); z=-.040+CR+.002; zo=CR+.013; AP=np.array([-7.,-1.02]); D=.006
    LA=lambda n:2*np.pi*(R0*n+PT*n*n/2) # length wound after n turns
    turns=lambda f:pch([(22,0),(40,.55),(56,2.1),(72,4.7),(86,6.9),(102,8.),(112,8.)],f) if f>22 else 0.
    lead=lambda f:max(0.,(.028-HX_(film(f)))*1.0058) if f<22 else 0. # distance of the ferrule from its lock before winding
    gv=spiral(TN,-.0385,0.,sgn=-1)[::4]; _,aa,bb=frame(gv); GR=mesh("groove",*sweep(gv,aa,bb,.0022,6),ALU,True); CL=boxes([((R0,.055,z-.004),(.060,.030,.034))],STEEL,.004,"clip"); HB=[lathe([(1e-4,-.0395),(.007,-.0395),(.009,-.0405)],STEEL,24,(.17*math.cos(a),.17*math.sin(a),0),"bolt") for a in(0,2.094,4.189)]; HR=lathe([(R0-.055,-.0398),(R0-.049,-.0398)],ALU,256,name="hub")
    piv=link(bpy.data.objects.new("drum",None)); [setattr(o,"parent",piv) for o in [GR,CL]+HB]
    live=[]; FE=head(); FE.rotation_mode="QUATERNION"; FT=head(); FT.rotation_mode="QUATERNION"
    def path(f): # points from the ferrule backwards along the wound turns and out over the rim
        N_=turns(f); rc=R0+PT*N_; dA=np.hypot(*AP); pc=math.atan2(AP[1],AP[0])+math.acos(rc/dA); c=rc*np.array([math.cos(pc),math.sin(pc)]); d=AP-c; L=np.linalg.norm(d); d/=L
        s=np.arange(0,max(.03,LA(8.)-LA(N_)+.03),D); ro=RO+.045; b_=float(c@d); sr=-b_+math.sqrt(max(1e-6,b_*b_-rc*rc+ro*ro)); t=np.clip(s/sr,0,1); ln=np.c_[c[None]+d[None]*s[:,None],z+(zo-z)*t*t*(3-2*t)]; far=ln[:,0]<-7; ln[far,1]=lane(ln[far,0])
        if N_<=0: k=int(lead(f)/D); return ln[k:],0.,pc
        q=np.linspace(0,N_,max(3,int(LA(N_)/D*1.5))); a=pc+2*np.pi*(N_-q); rr=R0+PT*q; w=np.c_[rr*np.cos(a),rr*np.sin(a),np.full(len(q),z)]; p=np.concatenate([w,ln[1:]]); return even(p,D),N_,pc
    def step(f):
        for o in live: m=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
        live.clear(); p,N_,pc=path(f); T_,A_,B_=frame(p); n=len(p); s=np.arange(n)*D; ns=22; sr=CR*math.sin(math.pi/ns)/(1+math.sin(math.pi/ns))*1.10; R=CR-sr; ph=2*np.pi*s/.30
        def bundle(off,Rr,rr,k): c=p[None]+(np.cos(ph[None]+off[:,None])*Rr)[...,None]*A_[None]+(np.sin(ph[None]+off[:,None])*Rr)[...,None]*B_[None]; q=np.arange(k)*2*np.pi/k; v=c[:,:,None]+rr*(np.cos(q)[None,None,:,None]*A_[None,:,None]+np.sin(q)[None,None,:,None]*B_[None,:,None]); i,j=np.meshgrid(np.arange(n-1),np.arange(k),indexing="ij"); j2=(j+1)%k; F=np.stack([i*k+j,i*k+j2,(i+1)*k+j2,(i+1)*k+j],-1).reshape(-1,4); return v.reshape(-1,3),(F[None]+(np.arange(len(off))*n*k)[:,None,None]).reshape(-1,4)
        live.append(mesh("strands",*bundle(np.arange(ns)*2*np.pi/ns,R,sr,5),CU,True)); live.append(mesh("core",*sweep(p,A_,B_,R*.93,12),CUD,True)); live.append(mesh("trace",*bundle((np.array([0,7,14])+.5)*2*np.pi/ns,R+sr*.18,sr*.34,4),GOLD,True))
        piv.rotation_euler=(0,0,pc+2*np.pi*N_); FE.location=p[0]; FE.rotation_quaternion=Vector(p[0]-p[3]).to_track_quat("Z","Y"); FT.location=p[-1]; FT.rotation_quaternion=Vector(p[-1]-p[-4]).to_track_quat("Z","Y")
    cams([(-1,(-2.30,-.62,1.10),(.20,-.17,.06),23,2.4,5.6),(0,(-2.30,-.62,1.10),(.20,-.17,.06),23,2.4,5.6),(50,(-2.12,-.52,1.16),(.18,-.14,.05),23,2.2,5.6),(112,(-2.25,-.34,1.38),(.30,-.08,.10),23,2.4,5.6)],12)
if SH=="5":
    RG=mat("ringG",(.2,.6,.2),0,.5,em=2.,emc=(.86,.93,1)); RX=mat("ringR",(.2,.4,.2),0,.5,em=0.,emc=(.42,1,.34)); src=_s[_s.index('if SH=="5":'):_s.index('if SH=="6"')]; src="\n".join(l[4:] for l in src.split("\n")[1:]).replace("coil_tray(GREEN)","coil_tray(RG)").replace("RO+.046,zr-.0125)],GREEN","RO+.046,zr-.0125)],RX").replace("    car(0,","car(0,")
    i=src.index("car(0,clip"); src=src[:i]+"r=car(0,clip"+src[i+len("car(0,clip"):]; a=src.index("; ch=mat("); src=src[:a]+"; o_in=set(bpy.data.objects)"+src[a:]; i=src.index("waves(z0+CR,zr-CR)"); src=src[:i]+"o_out=set(bpy.data.objects); field(z0+CR,zr-CR,power=0.,base=.05)\n"+src[src.index("glow=area("):]
    ls=src.split("\n"); ls=[l for l in ls if not l.strip().startswith("area((-2.9") ]; src="\n".join(ls); exec(src)
    if not any(o.type=="LIGHT" and abs(o.location.x+2.9)<.01 for o in bpy.data.objects): area((-2.9,-2.2,.7),(-1.5,-.9,.4),1.0,60,(1,.96,.9))
    W=rig(r); bpy.context.view_layer.update()
    for o in o_out-o_in: # receiver, chassis tray and bulkheads travel with the car
        if o.parent is None: M=o.matrix_world.copy(); o.parent=r; o.matrix_parent_inverse=r.matrix_world.inverted(); o.matrix_world=M
    drive(r,W,lambda f:X45(film(f))); zc=lambda f:-.05+.76*ss(38,58,f) if f>=37 else -1.
    for q in CLIPZ: key(q.inputs[1],lambda f:min(.70,zc(f)))
    S1=P(RG).inputs["Emission Color"]; key(S1,lambda f:tuple(a+(b-a)*ss(42,56,f) for a,b in zip((.86,.93,1,1),(.42,1,.34,1)))); key(ems(RX),lambda f:(1.3+1.5*max(0,math.cos((f-108)/18*2*math.pi))**3)*ss(100,110,f)) # the receiver answers each arriving wavefront
    fm=bpy.data.materials["field"]; fe=next(n for n in fm.node_tree.nodes if n.type=="EMISSION"); l=fe.inputs[1].links[0].from_socket; q=fm.node_tree.nodes.new("ShaderNodeMath"); q.operation="MULTIPLY"; fm.node_tree.links.new(l,q.inputs[0]); fm.node_tree.links.new(q.outputs[0],fe.inputs[1]); key(q.inputs[1],lambda f:ss(60,104,f)*.8)
    # wavefronts: born at the ground coil one after another, rise at an even pace, end at the receiver
    PER,LIFE=18.,50.; za,zb=z0+CR,zr-CR; H=.080
    for k in range(4):
        em=[]; e=link(bpy.data.objects.new("wv",None)); o0=set(bpy.data.objects)
        for q_ in range(9):
            st=1. if q_==0 else .17*(1-q_/9)**1.4; m=bpy.data.materials.new("wave"); N=m.node_tree.nodes; N.clear(); K=m.node_tree.links.new; g=N.new("ShaderNodeTexCoord"); ln=N.new("ShaderNodeVectorMath"); ln.operation="LENGTH"; fl=N.new("ShaderNodeVectorMath"); fl.operation="MULTIPLY"; fl.inputs[1].default_value=(1,1,0); K(g.outputs["Object"],fl.inputs[0]); K(fl.outputs[0],ln.inputs[0]); rr=N.new("ShaderNodeMapRange"); rr.interpolation_type="SMOOTHSTEP"; rr.inputs[1].default_value=1.; rr.inputs[2].default_value=.15; K(ln.outputs["Value"],rr.inputs[0]); lw=N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5; p_=N.new("ShaderNodeMath"); p_.operation="POWER"; p_.inputs[1].default_value=float(os.environ.get('WX','4')); K(lw.outputs["Facing"],p_.inputs[0]); a=N.new("ShaderNodeMath"); a.operation="MULTIPLY"; K(p_.outputs[0],a.inputs[0]); K(rr.outputs[0],a.inputs[1]); b=N.new("ShaderNodeMath"); b.operation="MULTIPLY"; K(a.outputs[0],b.inputs[0]); em.append((b,st))
            ec=N.new("ShaderNodeEmission"); ec.inputs[0].default_value=(.10,1,.06,1); K(b.outputs[0],ec.inputs[1]); t=N.new("ShaderNodeBsdfTransparent"); ad=N.new("ShaderNodeAddShader"); K(ec.outputs[0],ad.inputs[0]); K(t.outputs[0],ad.inputs[1]); ou=N.new("ShaderNodeOutputMaterial"); K(ad.outputs[0],ou.inputs[0]); x=np.linspace(1e-3,1,50); w=lathe([(a_,-.0045*q_+H*(1-a_*a_)) for a_ in x],m,160,name="wave"); w.visible_shadow=False; w.visible_diffuse=False; w.parent=e
        def ph(f): n=(f-58-k*PER)/(4*PER); return ((n%1.)*4*PER/LIFE if n>=0 else -1)
        for f in R_:
            h_=ph(f); on=0<=h_<=1; e.location=(0,0,za-.05+(zb-za+.03)*max(0,min(1,h_))); R=.50-.10*max(0,min(1,h_)); e.scale=(R,R,1); [e.keyframe_insert(c,frame=f) for c in("location","scale")]; s=WS*float(os.environ.get('WG','4'))*(ss(0,.10,h_)*(1-ss(.90,1,h_)) if on else 0)
            for b,st in em: b.inputs[1].default_value=s*st; b.inputs[1].keyframe_insert("default_value",frame=f)
        for a in [e.animation_data.action]:
            pass
    cams([(-1,(-1.30,-4.6,.95),(-.25,0,.46),18,4.4,9),(0,(-1.30,-4.6,.95),(-.25,0,.46),18,4.4,9),(18,(-1.0,-4.1,.84),(-.20,0,.44),17.6,4.0,9),(62,(-.10,-2.16,.40),(-.02,0,.335),15.4,1.9,11),(144,(.05,-2.02,.40),(.0,0,.335),15.4,1.8,11)],9)
if SH=="6": # seen from behind: the car pulls away into the campus and uncovers the platform while one crane move rises above the coil
    RG=mat("ringG",(.2,.6,.2),0,.5,em=3.,emc=(.42,1,.34)); daylight(238,30); paving_open(); coil_tray(RG); coil(-.040+CR+.002,sgn=-1); campus_open(); building(T(-70,6,math.pi/2),90,18,5,seed=3); boxes([((-40.28,0,.001),(75,2.50,.012))],GRAN,0,"lane"); r=car(0,brake=2.5); W=rig(r)
    for i,(k,x,y,s) in enumerate([("jacaranda_tree",-34,13,.46),("jacaranda_tree",-46,17,.5),("tree_small_02",-24,14,1.3),("jacaranda_tree",-44,-12,.44),("tree_small_02",-30,-11,1.3)]): tree(k,x,y,s,i*2.3,.05)
    grass(-48,-14,7.5,17,3000); hedge(-48,-14,17.6)
    key(P(RG).inputs["Emission Color"],lambda f:tuple(a+(b-a)*ss(10,44,f) for a,b in zip((.42,1,.34,1),(.86,.93,1,1)))); key(ems(RG),lambda f:2.+3*ss(10,44,f)); key(ems(bpy.data.materials["Brakelight"]),lambda f:2.5-1.9*ss(6,12,f))
    def go(f): t=max(0,f-8)/24; return -(.5*2.9*t*t*min(1,t/.9)**.6)
    drive(r,W,go)
    cams([(-1,(4.55,-2.75,.78),(-.55,.05,.60),29,5.0,6.3),(0,(4.55,-2.75,.78),(-.55,.05,.60),29,5.0,6.3),(30,(4.30,-2.75,1.05),(-1.0,.05,.50),29,5.2,6.3),(66,(3.00,-2.45,2.40),(-.38,-.03,.06),28.5,4.6,6.3),(98,(1.05,-1.60,3.72),(-.08,-.16,0),29.6,4.1,8),(120,(0,-1.05,4.02),(0,-.25,0),30,4.1,8)],13)
# ---------- render loop
finish()
S.render.engine="CYCLES"; y=S.cycles; y.samples=SP; y.use_adaptive_sampling=False; y.use_denoising=True; y.max_bounces=6; y.transparent_max_bounces=110 if SH=="5" else 256 if SH in "23" else 16; y.transmission_bounces=4; y.glossy_bounces=4; y.diffuse_bounces=2; y.sample_clamp_indirect=5; y.caustics_reflective=False; y.caustics_refractive=False; S.render.resolution_x=WD; S.render.resolution_y=WD*16//9; S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Medium High Contrast"; S.render.use_persistent_data=True; S.render.image_settings.file_format="PNG"; S.render.use_motion_blur=SUB==1; S.render.motion_blur_shutter=.42; S.render.fps=24
for a in bpy.data.actions: # straight interpolation between the per-frame keys
    try: fcs=a.fcurves
    except AttributeError: fcs=[c for la in a.layers for st in la.strips for cb in st.channelbags for c in cb.fcurves]
    for c in fcs:
        for kp in c.keyframe_points: kp.interpolation="LINEAR"
if SH=="5": # a wave that restarts must jump, not sweep down
    for o in bpy.data.objects:
        if o.name.startswith("wv") and o.animation_data:
            a=o.animation_data.action
            try: fcs=a.fcurves
            except AttributeError: fcs=[c for la in a.layers for st in la.strips for cb in st.channelbags for c in cb.fcurves]
            for c in fcs:
                kp=c.keyframe_points
                for i in range(len(kp)-1):
                    if abs(kp[i+1].co[1]-kp[i].co[1])>.06: kp[i].interpolation="CONSTANT"
import time; os.makedirs(OD,exist_ok=True)
LF=LFL[SH] # film length of the shot; its own motion is stretched to fit the music grid
for n_ in FL:
    f=local(n_)
    out=f"{OD}/s{SH}_{n_:04d}.png"
    if os.path.exists(out): continue
    if time.time()>float(os.environ.get("DEADLINE","1e12")): break
    t0=time.time()
    if SUB==1: S.frame_set(math.floor(f),subframe=f-math.floor(f)); (step(f) if step else 0); S.render.filepath=out; bpy.ops.render.render(write_still=True)
    else:
        acc=0
        for j in range(SUB):
            g=f+.45*(j+.5)/SUB; S.frame_set(math.floor(g),subframe=g-math.floor(g)); step(g); S.render.filepath=out+f".{j}.png"; y.seed=j; bpy.ops.render.render(write_still=True); im=bpy.data.images.load(S.render.filepath); px=np.empty(len(im.pixels),np.float32); im.pixels.foreach_get(px); acc=acc+px; bpy.data.images.remove(im)
        im=bpy.data.images.new("o",WD,S.render.resolution_y); im.pixels.foreach_set(acc/SUB); im.filepath_raw=out; im.file_format="PNG"; im.save(); bpy.data.images.remove(im); [os.remove(out+f".{j}.png") for j in range(SUB)]
    print("FR",n_,round(time.time()-t0,1),flush=True)
