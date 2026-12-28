# "From sunlight to wireless charging": moving low-resolution test. PRELIMINARY. Coils and gap enlarged for clarity, not to scale.
# usage: SHOT=A|BC|D|E1|E2|F film.py story OUT WIDTH SPP first last [frames]     A=1 question, BC=2 source+3 storage, D=4 technology, E=5 result, F=coil plate under the logo
SHOT=os.environ["SHOT"]; REAL=SHOT; SHOT="lib"
exec(open(__file__.replace("film.py","station.py")).read().split("S.render.use_motion_blur=False")[0].replace('SHOT=os.environ["SHOT"]; ',""))
SHOT=REAL; CS=2.05
def ghost(n,c,K_): # outline of the body, fading in from nothing
    m=bpy.data.materials.new(n); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links.new; o=N["Material Output"]; w=N.new("ShaderNodeLayerWeight"); w.inputs[0].default_value=.22; t=N.new("ShaderNodeBsdfTransparent"); e=N.new("ShaderNodeEmission"); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=.62; mu=N.new("ShaderNodeMath"); mu.operation="MULTIPLY"; ramp(mu.inputs[1],K_); x=N.new("ShaderNodeMixShader"); L(w.outputs["Facing"],mu.inputs[0]); L(mu.outputs[0],x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(e.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0]); return m
P["turns"]=7; NF=dict(A=106,BC=160,D=228,E1=44,E2=64,F=1)[SHOT]; PAD=24.5; UPZ=np.array([0,0,1.])
C.max_bounces=5; C.transmission_bounces=2
def bezier(o,interp="LINEAR"): pass
def key(sock,f,v): sock.default_value=v; sock.keyframe_insert("default_value",frame=f)
def ramp(sock,K):
    for f in range(-1,NF+2): key(sock,f,pch(K,f))
def em_(m): return m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
def kfo(o,p,fn):
    for f in range(-1,NF+2): setattr(o,p,fn(f)); o.keyframe_insert(p,frame=f)
def flow(n,col,axis,wl,base,amp,vel,width=.16,on=None,gate=None): # light that visibly travels along an axis; on = brightness keys, gate = (axis start, speed) reveal front
    m=mat(n,(.02,.03,.03),0,.5,em=0,emc=col,fog=False); N=m.node_tree.nodes; K=m.node_tree.links.new; E=em_(m); tc_=N.new("ShaderNodeNewGeometry"); sp=N.new("ShaderNodeSeparateXYZ"); K(tc_.outputs["Position"],sp.inputs[0])
    def op(k,a,b=None,c=None):
        q=N.new("ShaderNodeMath"); q.operation=k
        for i,z in enumerate((a,b,c)):
            if z is None: continue
            if isinstance(z,(int,float)): q.inputs[i].default_value=z
            else: K(z,q.inputs[i])
        return q.outputs[0]
    ph=N.new("ShaderNodeValue"); o=N.new("ShaderNodeValue")
    for f in(-1,NF+1): key(ph.outputs[0],f,vel*f/wl)
    for a in getattr(m.node_tree.animation_data.action,"fcurves",[]) or [c for l in m.node_tree.animation_data.action.layers for st in l.strips for cb in st.channelbags for c in cb.fcurves]:
        for kp in a.keyframe_points: kp.interpolation="LINEAR"
    x=sp.outputs["XYZ".index(axis)]; fr=op("FRACT",op("SUBTRACT",op("DIVIDE",x,wl),ph.outputs[0])); d=op("ABSOLUTE",op("SUBTRACT",fr,.5)); g=op("EXPONENT",op("MULTIPLY",op("POWER",op("DIVIDE",d,width),2.),-1.)); s=op("ADD",base,op("MULTIPLY",amp,g))
    if gate: # front passes position gate[0] at frame gate[1] moving gate[2] units a frame
        fv=N.new("ShaderNodeValue")
        for f in range(-1,NF+2): key(fv.outputs[0],f,gate[0]+gate[2]*(f-gate[1]))
        sg=1 if gate[2]>0 else -1; gt=op("GREATER_THAN",op("MULTIPLY",op("SUBTRACT",fv.outputs[0],x),sg),0.); K(gt,m.node_tree.nodes["Principled BSDF"].inputs["Alpha"]) # nothing is drawn before the light gets there
    ramp(o.outputs[0],on or [(-1,1),(NF+1,1)]); K(op("MULTIPLY",s,o.outputs[0]),E); return m
def empty(ch,M=None):
    bpy.ops.object.empty_add(); e=bpy.context.object
    for o in ch: o.parent=e; 
    return e
def rigcar(**k): # car with turning wheels; returns the empty that carries it, the wheel empties and body objects
    O=car2(Matrix.Identity(4),**k); bpy.context.view_layer.update(); W=O[-56:]; B=O[:-56]; e=empty(B); we=[]
    for i,(x,sd) in enumerate([(x,s) for x in(-46,47) for s in(-1,1)]):
        w=empty([]); w.location=(x,sd*22.6,12.6); bpy.context.view_layer.update()
        for o in W[i*14:i*14+14]: o.parent=w; o.matrix_parent_inverse=Matrix.Translation((-x,-sd*22.6,-12.6))
        w.parent=e; we.append(w)
    return e,we,B
def drive(e,we,xf,zf=lambda x:0,y=0): kfo(e,"location",lambda f:(xf(f),y,zf(xf(f)))); [kfo(w,"rotation_euler",lambda f:(0,-(xf(0)-xf(f))/12.6*1.0,0)) for w in we]
def camp(K_): # keyed: frame,(pos),(target),lens
    g=lambda i,j,f:pch([(k[0],k[i][j] if j is not None else k[i]) for k in K_],f)
    def fn(f): p=[g(1,j,f) for j in range(3)]; t=[g(2,j,f) for j in range(3)]; return look(p,t,(0,0,1),g(3,None,f),float(np.linalg.norm(np.array(p)-t)),.0004)
    camkeys(fn,NF)
exec(open(__file__.replace("film.py","campus.py")).read())
def pad(cover,ringm):
    cyl((0,0,-.9),PAD+1.6,2.2,TRIM,(0,0,0)); ringt(PAD-1.6,.35,ringm,.32)
    if cover: cyl((0,0,.2),PAD-2.4,.7,TRIM,(0,0,0))
def platform(ringm,cover):
    box((0,0,-2),(178,82,4),SLAB,.8); box((0,0,-3.2),(184,88,1.6),EDGE,.3); pad(cover,ringm)
    for y in(-39.6,39.6): box((0,y,.06),(170,.5,.12),ringm,0)
def canopy(lit=None):
    a=math.radians(-13)+0; R_=Matrix.Translation((0,14,104))@Matrix.Rotation(math.radians(13),4,"X"); fr=[];cells=[];gl=[]
    for i in range(6):
        for j in range(3):
            x=(i-2.5)*33; y=(j-1)*34; fr.append(((x,y,0),(32,33,1.4)))
            for u in range(6):
                for v in range(6): cells.append(((x+(u-2.5)*5.05,y+(v-2.5)*5.2,.82),(4.75,4.9,.14)))
            for u in range(5): gl.append(((x+(u-2)*5.05,y,.90),(.26,31,.06)))
    for L,m in((fr,FRAME),(cells,CELL),(gl if lit else [],lit),([((0,-17,-2.2),(200,2.4,3)),((0,17,-2.2),(200,2.4,3))],TRIM)):
        if L: o=nboxes(L,m); o.matrix_world=R_
    for x in(-62,62): box((x,52,50),(6,6,104),TRIM,.8); box((x,34,100),(5,40,4),TRIM,.8,(math.radians(13),0,0))
def battery(mats):
    bx,by=0,58; box((bx,by+5,34),(46,14,72),TRIM,2); box((bx,by+5,72.5),(16,9,6),EDGE,1.2)
    for k in range(6): z=7+k*10.8; box((bx,by-2.6,z),(38,3,9.2),MOD,.5); box((bx,by-4.3,z),(33,.5,2.0),mats[k] if mats else TRIM,.2); [box((bx+s*15.5,by-4.4,z+3.1),(3,.5,1),EDGE,.1) for s in(-1,1)]
PX,PY=52.,-56. # the old charging post
def post(hang=True):
    box((PX,PY,16),(7,5,40),TRIM,1.2); box((PX,PY-2.7,26),(4.4,.4,9),glow("pscr",(.75,.86,1),1.2),.2)
    if hang: # the last cable, unused, looped on its post
        q=np.linspace(0,1,120); p=np.stack([PX-3.6-9*np.sin(np.pi*q)*.55,np.full(120,PY-3.4),30-34*np.sin(np.pi*q)**.8*.72+0*q],1); p[:,0]-=5*q; line(p,RUB,1.0); cyl((p[-1][0],PY-3.4,31),1.8,6,STEEL,(0,0,0))
step=lambda f:None
if SHOT=="A": # 1. a car, a charging platform, no cable connected
    daylight(); ringm=glow("ring",(.80,.90,1),1); ramp(em_(ringm),[(-1,1.2),(66,1.4),(84,5),(107,5)]); platform(ringm,True); canopy(); battery(None); post()
    e,we,_=rigcar(); drive(e,we,lambda f:pch([(-1,226),(0,222),(30,122),(62,30),(88,0),(107,0)],f),lambda x:-3.6*(1-ss(116,86,x)) if x>86 else 0)
    camp([(-1,(-214,-168,30),(24,4,36),32),(60,(-206,-160,33),(6,2,36),33),(107,(-190,-146,37),(-4,0,36),33)])
if SHOT=="BC": # 2. sunlight on the panels becomes electricity; 3. it fills the battery
    daylight(); lit=flow("cells",(1,.62,.22),"X",150,.10,2.6,1.9,.13,[(-1,0),(8,.0),(20,1),(74,1),(96,.6),(161,.6)]); ringm=WH; platform(ringm,True); canopy(lit)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=44,location=(-1290,-170,262),segments=64,ring_count=32); bpy.context.object.data.materials.append(glow("sun",(1,.80,.55),12))
    bm=[]
    for k in range(6): m=glow(f"bar{k}",(.30,1,.16),0); t0=88+k*9.5; ramp(em_(m),[(-1,0),(t0,0),(t0+4,4.4),(t0+11,2.6),(max(t0+12,161),2.6)]); bm.append(m)
    battery(bm); fl=flow("drop",(1,.70,.34),"Z",26,.7,3.2,-1.5,.18,gate=(112,62,-1.8)); line([(0,60,z) for z in np.linspace(112,75,60)],fl,.75)
    area((60,-60,70),(0,58,36),40,42000,(.78,.88,1),40)
    camp([(-1,(128,-34,146),(-60,-8,112),25),(38,(116,-44,146),(-60,-4,110),25),(62,(70,-104,126),(-10,36,86),28),(88,(22,-104,66),(0,57,52),30),(161,(12,-92,50),(0,57,44),31)])
def windth(f): # how much of the cable has been reeled in, 0..1
    return ss(14,58,f)
if SHOT=="D": # 4. HERO: platform coil below, vehicle coil above, a clear gap, energy crossing it. One uncut take.
    daylight(); campus_fade(4,46,NF,ss)
    ringL=mat("rL",(.02,.03,.03),0,.5,em=2,emc=(.80,.90,1),fog=False); ringU=mat("rU",(.02,.03,.03),0,.5,em=0,emc=(.80,.90,1),fog=False)
    T0=104 # energy starts
    for m,a in((ringL,[(-1,3),(229,3)]),(ringU,[(-1,0),(58,0),(72,4),(229,3)])):
        ramp(em_(m),a); s_=m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"]; d=0 if m is ringL else 26
        for f in range(-1,NF+2): u=ss(T0-8+d,T0+6+d,f); key(s_,f,(.80*(1-u)+.30*u,.90*(1-u)+1*u,1*(1-u)+.16*u,1))
    platform(ringL,False); post(False)
    # solid body dissolves into a clear outline; wheels, chassis, battery floor and the receiver stay solid
    sk={}
    for n_ in("SKIN","GLS","TRIM","RD"): sk[n_]=globals()[n_]; globals()[n_]=globals()[n_].copy(); 
    BM=[globals()[n_] for n_ in sk]; LM=glow("lmp",(.8,.9,1),3); BM.append(LM); e,we,B=rigcar(lights=LM)
    for n_ in sk: globals()[n_]=sk[n_]
    trb=BM[2]
    for m in BM: q=m.node_tree.nodes["Principled BSDF"].inputs["Alpha"]; [key(q,f,1-ss(6,34,f)) for f in range(-1,NF+2)]
    for w in we:
        for o in w.children:
            if o.data.materials[0]==trb: o.data.materials[0]=TRIM
    GH=ghost("gh",(.42,.68,1.0),[(-1,0),(8,0),(36,1),(110,.62),(229,.62)]); G2=car2(Matrix.Identity(4),x_ray=GH); 
    for o in G2[:2]:
        o.parent=e; o.scale=(1.004,1.006,1.006)
        for f,h in((-1,True),(7,True),(8,False)): o.hide_render=h; o.keyframe_insert('hide_render',frame=f)
    for o in G2[2:]: bpy.data.objects.remove(o)
    CH=mat("chassis",(.20,.235,.28),.7,.34,coat=.3); ch=[box((0,0,9.6),(70,43,4.6),CH,1),box((0,0,9.6),(116,15,3.6),CH,.8)]+[box((x,0,12.6),(5,38,3.4),CH,.8) for x in(-46,47)]
    cb=flow("cbat",(.30,1,.16),"X",400,1,0,0,.2,[(-1,0),(T0+42,0),(T0+62,2.2),(229,2.6)]); ch+=[box((x,-21.7,9.8),(8.6,.4,1.7),cb,.15) for x in np.linspace(-28,28,6)]
    pl=cyl((0,0,6.4),PAD-1.2,2.0,CH,(0,0,0)); rc,_=bigcoil(4.7,True); rr=ringt(PAD-1.4,5.3,ringU,.28); [setattr(o,"parent",e) for o in ch+[pl,rc,rr]]
    LIFT=lambda f:25*ss(4,40,f); kfo(e,"location",lambda f:(0,0,LIFT(f)))
    area((-46,-70,8),(0,0,34),30,30000,(1,.90,.80),6); area((50,-60,6),(0,0,34),24,17000,(.72,.86,1),6); area((-16,-62,34),(0,-4,0),26,15000,(1,.93,.85),8); area((40,-90,60),(0,0,20),60,26000,(.8,.9,1),30)
    # the last cable reels itself flat into the platform
    ns=14; pitch=(P["R_out"]-P["R_in"])/P["turns"]; wr0=pitch*.47*CS; sr=wr0*math.sin(math.pi/ns)/(1+math.sin(math.pi/ns)); cr=wr0-sr; TH=2*math.pi*P["turns"]; rad=lambda th:(P["R_in"]*CS+wr0+((P["R_out"]-P["R_in"])*CS-2*wr0)*th/TH); phi=math.atan2(PY,PX)-math.pi/2; ZC=1.05
    LV=Live("wind",CU); JK=Live("jack",RUB)
    def wound(f): # coil turns as it fills, so its open end always faces the incoming cable
        u=max(.002,windth(f)); th=np.linspace(0,TH*u,1500); r=rad(th); s=np.cumsum(r*np.gradient(th)); an=th-TH*u+phi; c=np.stack([r*np.cos(an),r*np.sin(an),np.full(1500,ZC)],1); V=[]
        for i in range(ns): a=2*np.pi*s/22+2*np.pi*i/ns; rr=r+cr*np.cos(a); p=np.stack([rr*np.cos(an),rr*np.sin(an),ZC+cr*np.sin(a)],1); _,a_,b_=basis(p,UPZ); V.append(tubes(p,a_,b_,np.full(1500,sr*1.06),6))
        return np.concatenate(V)
    WF=quads(1500,6,ns)
    def tail(f): # still wearing its black sleeve; the end finally slides in and is gone
        u=windth(f); r=float(rad(np.array(TH*max(.002,u)))); st=np.array([r*math.cos(phi),r*math.sin(phi),ZC]); d=np.array([-math.sin(phi),math.cos(phi),0]); d=d if np.dot(d,[PX,PY,0])>0 else -d; en=np.array([PX-1,PY,2.2]); q=np.linspace(0,1,80)[:,None]; ln=np.linalg.norm(en-st)
        p=(1-q)**3*st+3*q*(1-q)**2*(st+d*ln*.4)+3*q*q*(1-q)*(en+np.array([-14,10,-.6]))+q**3*en; k=ss(52,60,f); return p[0]+(p-p[0])*max(.01,1-k),1-.98*ss(58,60,f)
    def step(f):
        LV.set(wound(f),wound(f),WF,f); p,s=tail(f); p1,s1=tail(f+1); jv=lambda p,s:tubes(p,*basis(p,np.array([.01,.02,1.]))[1:],np.full(80,1.15*s),14); JK.set(jv(p,s),jv(p1,s1),quads(80,14),f)
    # electromagnetic field: few soft lines, light travelling upwards from platform to car
    F1=flow("flux",(.32,1,.20),"Z",15,.30,1.9,.62,.17,[(-1,0),(T0,0),(T0+10,1),(229,1)],gate=(1.5,T0,.95)); z0=2.0
    ztop=lambda :25+4.2; z=np.linspace(z0,ztop(),90); u=(z-z0)/(z[-1]-z0); bow=4*u*(1-u)
    for n_,r0,bw in((8,8.5,1.6),(12,17.6,5.0)):
        for k in range(n_): a=(k+.35)*2*math.pi/n_; r_=r0+bw*bow; line(np.stack([r_*math.cos(a),r_*math.sin(a),z],1),F1,.105)
    camp([(-1,(-150,-168,36),(-2,0,30),33),(28,(-84,-142,50),(4,-8,20),29),(52,(-44,-122,42),(4,-6,17),25),(74,(-36,-108,24),(0,0,18.5),23),(100,(-28,-98,18.5),(0,0,17.6),22),(229,(-18,-80,17.5),(0,0,16.6),21)])
if SHOT in("E1","E2"):
    daylight(); g=GN if SHOT=="E1" else mat("re",(.02,.03,.03),0,.5,em=3,emc=(.8,.9,1),fog=False); platform(g,False); bigcoil(.75); canopy(); bs=[]
    for k in range(6): m=glow(f"b{k}",(.30,1,.16),2.6); bs.append(m)
    battery(bs)
if SHOT=="E1": # 5. charging, shown by calm green light on the car and platform
    ch=glow("chg",(.30,1,.16),3); ramp(em_(ch),[(-1,1.2),(12,4.2),(26,1.8),(40,4.2),(46,3.6)]); e,we,_=rigcar(lights=ch); camp([(-1,(-192,-140,30),(-2,0,35),33),(45,(-182,-146,28),(-2,0,34),33)])
if SHOT=="E2":
    s_=g.node_tree.nodes["Principled BSDF"].inputs["Emission Color"]
    for f in range(-1,NF+2): u=ss(2,16,f); key(s_,f,(.30*(1-u)+.8*u,1*(1-u)+.9*u,.16*(1-u)+1*u,1))
    e,we,_=rigcar(); drive(e,we,lambda f:pch([(-1,-37),(0,-38),(24,-88),(65,-262)],f),lambda x:-3.6*ss(-86,-116,x)); camp([(-1,(126,-66,64),(-60,4,20),29),(65,(122,-64,62),(-76,6,20),29)])
if SHOT=="F": # exactly above, matched to the logo's native size and place
    sky([(0,(.004,.012,.028)),(.5,(.012,.036,.075)),(1,(.03,.075,.15))]); box((0,0,-2),(900,900,4),SLAB,0); pad(False,mat("dead",(.5,.52,.55),1,.25)); bigcoil(.75); area((-70,70,82),(0,0,0),30,90000,(.72,.86,1),10); area((60,-60,110),(0,0,0),30,60000,(1,.86,.70),16)
    OS=20*CS*1920/612; cam.type="ORTHO"; cam.ortho_scale=OS; YO=140*OS/1920; cam.dof.use_dof=False; camkeys(lambda f:look((0,-YO,200),(0,-YO,0),(0,1,0),85,200,.0001),NF)
for o_ in bpy.data.objects:
    if o_.type=="LIGHT": o_.visible_camera=False
run(NF,step)
