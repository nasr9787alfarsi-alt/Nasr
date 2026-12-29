"""Animation test of the approved stills. usage: ASSETS=dir python3 anim.py SHOT(1-6) OUTDIR WIDTH SPP first last [step] [frames,list]
Each shot is keyed so that it passes through its approved still. Local frames at 24 fps, see LEN."""
import os,sys
SH,OD,WD,SP=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); F0,F1=int(sys.argv[5]),int(sys.argv[6]); ST=int(sys.argv[7]) if len(sys.argv)>7 else 1; FL=[int(a) for a in sys.argv[8].split(",")] if len(sys.argv)>8 else list(range(F0,F1,ST))
exec(open(__file__.replace("anim.py","world.py")).read())
_s=open(__file__.replace("anim.py","shots.py")).read(); U=.029; u=lambda p:np.array([x*U for x in p]); exec(_s[_s.index("T=lambda"):_s.index('if SH=="1"')].replace("def coil_tray(ring=WL)","def coil_tray(ring=WL)"))
# HND: extra frames at the end, for the blend into the next scene
LEN={"1":96,"2":72,"3":96,"4":96,"5":162,"6":102}; HND=0 if SH=="6" else 10; NF=LEN[SH]; R_=range(-1,NF+HND+2)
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
        for w,q,s in W: w.rotation_quaternion=q@Quaternion((1,0,0),s*(x0-x)/rad); w.keyframe_insert("rotation_quaternion",frame=f)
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
if SH=="1":
    RG=mat("ringA",(.9,.95,1),0,.5,em=5,emc=(.86,.93,1)); daylight(238,30); paving_open(); platform(ring=RG); campus_open(); r=car(6.); W=rig(r)
    key(ems(RG),lambda f:1.1+3.9*ss(56,84,f)); T1=84; drive(r,W,lambda f:6.+8.4*max(0,1-max(f,-2)/T1)**2 if f>=0 else 6.+8.4*(1-f/T1)**2)
    cams([(-1,u((-172,-128,66)),u((66,-22,20)),23.5,8.6,8),(20,u((-168,-125,64)),u((65,-20,19.5)),23.5,8.4,8),(95,u((-140,-101,48)),u((56,-7,16)),23.5,7.0,8),(98,u((-140,-101,48)),u((56,-7,16)),23.5,7.0,8)],6)
if SH=="2":
    daylight(222,34); paving(); hall_fronts(((HX0,-1),)); bess_hall(-44.85,True); boxes([((-67,0,.002),(44,2.6,.010))],GRAN,0,"lane")
    for x in(-30.6,-24.6,-18.6):
        for s in(-1,1): bess(x,s*3.22,math.radians(-90+s*51),.10,flip=s<0)
    x=np.linspace(-78,-20,6000); f=np.clip((-47-x)/12,0,1); f=f*f*(3-2*f); pa=np.c_[x,.40*np.sin((x+72.4)*.36)*f,np.full(6000,CR+.007)]; cable(even(pa,.012),trace=3)
    for y in(4.0,8.9,13.8):
        for x in(-65.6,-60.2,-54.8):
            for s in(-1,1): solar_table(x,s*y,4,30,1.10,-math.pi/2)
    building(T(96,2,-math.pi/2),84,18,5,seed=2)
    hf=lambda f:pch([(-1,-71.25),(0,-71.2),(14,-70.2),(34,-65.5),(56,-52.5),(72,-41.),(74,-40.)],f); reveal(hf); follow(head(),pa,hf)
    cams([(-1,(-73.5,.05,.30),(-50,0,1.55),22,1.9,10),(0,(-73.5,.05,.30),(-50,0,1.55),22,1.9,10),(36,(-72.3,.12,.345),(-50,0,1.75),22,2.4,10),(73,(-68.6,.10,.52),(-46,0,1.72),22,4.5,10)],7)
if SH=="3":
    LVA=mat("lva",(.06,.12,.07),0,.4,em=1.25,emc=(.52,1,.46)); N=LVA.node_tree.nodes; K=LVA.node_tree.links.new; g=N.new("ShaderNodeNewGeometry"); sp=N.new("ShaderNodeSeparateXYZ"); K(g.outputs["Position"],sp.inputs[0]); mr=N.new("ShaderNodeMapRange"); K(sp.outputs[2],mr.inputs[0]); lv=lambda f:1.07+1.16*(.10+.74*ss(20,84,f)); key(mr.inputs[1],lambda f:lv(f)-.012); key(mr.inputs[2],lambda f:lv(f)+.012); mr.inputs[3].default_value=1.25; mr.inputs[4].default_value=0; K(mr.outputs[0],ems(LVA)) if 0 else LVA.node_tree.links.new(mr.outputs[0],ems(LVA))
    daylight(238,34,sky=.9); bess_hall(); paving_open(); platform(); campus_open(); car(5.6)
    for x in(-30.6,-24.6,-18.6):
        for s in(-1,1): bess(x,s*3.22,math.radians(-90+s*51),None,flip=s<0)
    x=np.linspace(-46,-3,3600); pa=np.c_[x,.10*np.sin((x+41)*.5)*np.clip((-3-x)/6,0,1),np.full(3600,CR+.004)]; cable(even(pa,.012),trace=3)
    hf=lambda f:pch([(-1,-40.6),(0,-40.4),(22,-36.2),(56,-25.5),(96,-9.5),(99,-8.6)],f); reveal(hf); follow(head(),pa,hf)
    cams([(-1,(-42.6,0,1.18),(-22,0,1.15),19,9,8),(0,(-42.6,0,1.18),(-22,0,1.15),19,9,8),(32,(-41.4,0,1.28),(-22,0,1.20),19,9,8),(97,(-40.1,0,1.36),(-20.5,0,1.22),19,8,8)],8)
if SH=="4":
    daylight(238,34); paving_open(); coil_tray(); campus_open(); r=car(5.7); W=rig(r); drive(r,W,lambda f:5.7-.5*2.6*(max(0,f-78)/24)**2)
    z=-.040+CR+.002; sp_=spiral(TN,z,math.pi*(1-2*TN),d=.0035); e=sp_[-1]; t=sp_[-1]-sp_[-2]; t/=np.linalg.norm(t); w=np.linspace(0,1,900)[1:,None]; m0=t*1.9; p1=np.array([-1.95,-.80,CR+.007]); m1=np.array([-2.1,-.05,0]); h=(2*w**3-3*w*w+1)*e+(w**3-2*w*w+w)*m0+(-2*w**3+3*w*w)*p1+(w**3-w*w)*m1; v=np.linspace(0,1,900)[1:,None]; far=p1+np.array([-1.5,-.036,0])*v*4
    rim=np.exp(-((np.linalg.norm(h[:,:2],axis=1)-(RO+.05))/.13)**2); h[:,2]=np.maximum(h[:,2],0)+.030*rim; h[:,2]=np.convolve(np.pad(np.concatenate([np.full(130,z),h[:,2]]),70,mode="edge"),np.hanning(143)[1:-1]/np.hanning(143).sum(),"valid")[130:]; h[:,2]-=(h[0,2]-z)*np.linspace(1,0,900)[1:]**6 # just clears the steel rim, never flies
    D=.006; full=even(np.concatenate([sp_,h,far])[::-1],D); Lsp=float(np.sum(np.linalg.norm(np.diff(sp_,axis=0),axis=1))); tot=(len(full)-1)*D; s0=tot-Lsp # arc length where the first (outer) turn begins
    qg=sp_[::4]; _,aa,bb=frame(qg); gv=qg.copy(); gv[:,2]=-.0385; mesh("groove",*sweep(gv,aa,bb,.0022,6),ALU,True)
    def turn2s(n): # arc length after n turns counted from the outside
        k=TN-n; f_=lambda k:2*np.pi*(R0*k+PT*k*k/2); return s0+f_(TN)-f_(max(k,0))
    def hs(f):
        if f<=18: return pch([(-3,s0-1.75),(0,s0-1.55),(18,s0)],f) if f<18 else s0
        return turn2s(pch([(18,0),(33,.8),(48,2.7),(62,4.9),(75,6.9),(89,8.),(99,8.)],f))
    P0=np.stack(frame(full)); live=[]; FE=head(); FE.rotation_mode="QUATERNION"
    def step(f):
        for o in live: m=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
        live.clear(); H=min(hs(f),tot-.01); a=max(0,H-Lsp+.05); i0,i1=int(a/D),int(H/D); p=full[i0:i1+1]; T_,A_,B_=(q[i0:i1+1] for q in P0); s=np.arange(i0,i1+1)*D; ns=22; sr=CR*math.sin(math.pi/ns)/(1+math.sin(math.pi/ns))*1.10; R=CR-sr; ph=2*np.pi*s/.30; n=len(p)
        def bundle(off,Rr,rr,k): c=p[None]+(np.cos(ph[None]+off[:,None])*Rr)[...,None]*A_[None]+(np.sin(ph[None]+off[:,None])*Rr)[...,None]*B_[None]; q=np.arange(k)*2*np.pi/k; v=c[:,:,None]+rr*(np.cos(q)[None,None,:,None]*A_[None,:,None]+np.sin(q)[None,None,:,None]*B_[None,:,None]); i,j=np.meshgrid(np.arange(n-1),np.arange(k),indexing="ij"); j2=(j+1)%k; F=np.stack([i*k+j,i*k+j2,(i+1)*k+j2,(i+1)*k+j],-1).reshape(-1,4); return v.reshape(-1,3),(F[None]+(np.arange(len(off))*n*k)[:,None,None]).reshape(-1,4)
        live.append(mesh("strands",*bundle(np.arange(ns)*2*np.pi/ns,R,sr,5),CU,True)); live.append(mesh("core",*sweep(p,A_,B_,R*.93,12),CUD,True)); live.append(mesh("trace",*bundle((np.array([0,7,14])+.5)*2*np.pi/ns,R+sr*.18,sr*.34,4),GOLD,True))
    pq=None
    for f in np.arange(-1,NF+HND+1,.25): # the tip moves up to a tenth of a turn per frame: quarter-frame keys give a true curved blur
        i=min(int(min(hs(f),tot-.01)/D),len(full)-1); q=Vector(P0[0][i]).to_track_quat("Z","Y")
        if pq and q.dot(pq)<0: q.negate()
        pq=q.copy(); FE.location=full[i]; FE.rotation_quaternion=q; FE.keyframe_insert("location",frame=f); FE.keyframe_insert("rotation_quaternion",frame=f)
    FE.cycles.use_motion_blur=True; FE.cycles.motion_steps=3
    cams([(-1,(-2.42,-.50,1.40),(.30,-.10,.16),24.5,2.5,5),(0,(-2.42,-.50,1.40),(.30,-.10,.16),24.5,2.5,5),(52,(-2.15,-.42,1.22),(.27,-.10,.13),24.5,2.2,5),(98,(-1.92,-.62,.98),(.25,-.06,.12),24.5,1.95,5)],8)
if SH=="5":
    RG=mat("ringG",(.2,.6,.2),0,.5,em=2.,emc=(.86,.93,1)); RX=mat("ringR",(.2,.4,.2),0,.5,em=0.,emc=(.42,1,.34)); src=_s[_s.index('if SH=="5":'):_s.index('if SH=="6"')]; src="\n".join(l[4:] for l in src.split("\n")[1:]).replace("coil_tray(GREEN)","coil_tray(RG)").replace("RO+.046,zr-.0125)],GREEN","RO+.046,zr-.0125)],RX").replace("    car(0,","car(0,")
    i=src.index("car(0,clip"); src=src[:i]+"r=car(0,clip"+src[i+len("car(0,clip"):]; a=src.index("; ch=mat("); src=src[:a]+"; o_in=set(bpy.data.objects)"+src[a:]; i=src.index("waves(z0+CR,zr-CR)"); src=src[:i]+"o_out=set(bpy.data.objects); field(z0+CR,zr-CR,power=0.,base=.05)\n"+src[src.index("glow=area("):]
    ls=src.split("\n"); ls=[l for l in ls if not l.strip().startswith("area((-2.9") ]; src="\n".join(ls); exec(src)
    if not any(o.type=="LIGHT" and abs(o.location.x+2.9)<.01 for o in bpy.data.objects): area((-2.9,-2.2,.7),(-1.5,-.9,.4),1.0,60,(1,.96,.9))
    W=rig(r); bpy.context.view_layer.update()
    for o in o_out-o_in: # receiver, chassis tray and bulkheads travel with the car
        if o.parent is None: M=o.matrix_world.copy(); o.parent=r; o.matrix_parent_inverse=r.matrix_world.inverted(); o.matrix_world=M
    T5=34; drive(r,W,lambda f:2.1*max(0,1-f/T5)**2); zc=lambda f:-.05+.76*ss(40,64,f) if f>=39 else -1.
    for q in CLIPZ: key(q.inputs[1],lambda f:min(.70,zc(f)))
    S1=P(RG).inputs["Emission Color"]; key(S1,lambda f:tuple(a+(b-a)*ss(46,60,f) for a,b in zip((.86,.93,1,1),(.42,1,.34,1)))); key(ems(RX),lambda f:2.*ss(98,112,f))
    fm=bpy.data.materials["field"]; fe=next(n for n in fm.node_tree.nodes if n.type=="EMISSION"); l=fe.inputs[1].links[0].from_socket; q=fm.node_tree.nodes.new("ShaderNodeMath"); q.operation="MULTIPLY"; fm.node_tree.links.new(l,q.inputs[0]); fm.node_tree.links.new(q.outputs[0],fe.inputs[1]); key(q.inputs[1],lambda f:ss(66,98,f))
    # wavefronts: born at the ground coil one after another, rise at an even pace, end at the receiver
    PER,LIFE=11.5,46.; za,zb=z0+CR,zr-CR; H=.080
    for k in range(5):
        em=[]; e=link(bpy.data.objects.new("wv",None)); o0=set(bpy.data.objects)
        for q_ in range(9):
            st=1. if q_==0 else .17*(1-q_/9)**1.4; m=bpy.data.materials.new("wave"); N=m.node_tree.nodes; N.clear(); K=m.node_tree.links.new; g=N.new("ShaderNodeTexCoord"); ln=N.new("ShaderNodeVectorMath"); ln.operation="LENGTH"; fl=N.new("ShaderNodeVectorMath"); fl.operation="MULTIPLY"; fl.inputs[1].default_value=(1,1,0); K(g.outputs["Object"],fl.inputs[0]); K(fl.outputs[0],ln.inputs[0]); rr=N.new("ShaderNodeMapRange"); rr.interpolation_type="SMOOTHSTEP"; rr.inputs[1].default_value=1.; rr.inputs[2].default_value=.15; K(ln.outputs["Value"],rr.inputs[0]); lw=N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5; p_=N.new("ShaderNodeMath"); p_.operation="POWER"; p_.inputs[1].default_value=WP; K(lw.outputs["Facing"],p_.inputs[0]); a=N.new("ShaderNodeMath"); a.operation="MULTIPLY"; K(p_.outputs[0],a.inputs[0]); K(rr.outputs[0],a.inputs[1]); b=N.new("ShaderNodeMath"); b.operation="MULTIPLY"; K(a.outputs[0],b.inputs[0]); em.append((b,st))
            ec=N.new("ShaderNodeEmission"); ec.inputs[0].default_value=(.45,1,.36,1); K(b.outputs[0],ec.inputs[1]); t=N.new("ShaderNodeBsdfTransparent"); ad=N.new("ShaderNodeAddShader"); K(ec.outputs[0],ad.inputs[0]); K(t.outputs[0],ad.inputs[1]); ou=N.new("ShaderNodeOutputMaterial"); K(ad.outputs[0],ou.inputs[0]); x=np.linspace(1e-3,1,50); w=lathe([(a_,-.0045*q_+H*(1-a_*a_)) for a_ in x],m,160,name="wave"); w.visible_shadow=False; w.visible_diffuse=False; w.parent=e
        def ph(f): n=(f-66-k*PER)/(5*PER); return ((n%1.)*5*PER/LIFE if n>=0 else -1)
        for f in R_:
            h_=ph(f); on=0<=h_<=1; e.location=(0,0,za-.05+(zb-za+.03)*max(0,min(1,h_))); R=.50-.10*max(0,min(1,h_)); e.scale=(R,R,1); [e.keyframe_insert(c,frame=f) for c in("location","scale")]; s=WS*1.15*(ss(0,.16,h_)*(1-ss(.86,1,h_)) if on else 0)
            for b,st in em: b.inputs[1].default_value=s*st; b.inputs[1].keyframe_insert("default_value",frame=f)
        for a in [e.animation_data.action]:
            pass
    cams([(-1,(-1.35,-4.75,.92),(-.25,0,.50),17,4.4,9),(0,(-1.35,-4.75,.92),(-.25,0,.50),17,4.4,9),(20,(-1.05,-4.35,.80),(-.20,0,.50),16.6,4.0,9),(70,(-.20,-2.22,.345),(-.10,0,.46),13.6,1.9,11),(163,(.02,-2.10,.345),(-.02,0,.445),13.6,1.8,11)],8)
if SH=="6":
    RG=mat("ringG",(.2,.6,.2),0,.5,em=3.,emc=(.42,1,.34)); daylight(238,30); paving_open(); coil_tray(RG); coil(-.040+CR+.002); campus_open(); r=car(0,brake=2.5); W=rig(r)
    key(P(RG).inputs["Emission Color"],lambda f:tuple(a+(b-a)*ss(6,34,f) for a,b in zip((.42,1,.34,1),(.86,.93,1,1)))); key(ems(RG),lambda f:2.+3*ss(6,34,f)); key(ems(bpy.data.materials["Brakelight"]),lambda f:2.5-1.9*ss(5,10,f))
    ac=2.75; drive(r,W,lambda f:-.5*ac*(max(0,f-9)/24)**2-.0*f)
    cams([(-1,(-5.35,-5.75,2.05),(-.70,0,.50),29,7.0,8),(0,(-5.35,-5.75,2.05),(-.70,0,.50),29,7.0,8),(40,(-5.3,-5.3,2.25),(-1.10,0,.40),29,6.4,8),(72,(-2.6,-3.35,3.25),(-.12,-.06,.0),29.5,5.0,8),(100,(0,-1.05,4.02),(0,-.25,0),30,4.1,8),(104,(0,-1.05,4.02),(0,-.25,0),30,4.1,8)],9)
# ---------- render loop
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
for f in FL:
    out=f"{OD}/s{SH}_{f:04d}.png"
    if os.path.exists(out): continue
    t0=time.time()
    if SUB==1: S.frame_set(f); (step(f) if step else 0); S.render.filepath=out; bpy.ops.render.render(write_still=True)
    else:
        acc=0
        for j in range(SUB):
            g=f+.45*(j+.5)/SUB; S.frame_set(int(g),subframe=g-int(g)); step(g); S.render.filepath=out+f".{j}.png"; y.seed=j; bpy.ops.render.render(write_still=True); im=bpy.data.images.load(S.render.filepath); px=np.empty(len(im.pixels),np.float32); im.pixels.foreach_get(px); acc=acc+px; bpy.data.images.remove(im)
        im=bpy.data.images.new("o",WD,S.render.resolution_y); im.pixels.foreach_set(acc/SUB); im.filepath_raw=out; im.file_format="PNG"; im.save(); bpy.data.images.remove(im); [os.remove(out+f".{j}.png") for j in range(SUB)]
    print("FR",f,round(time.time()-t0,1),flush=True)
