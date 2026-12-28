SHOT_=os.environ["SHOT"]
# revised shots around the kept film: OPEN (what this film is about), HERO (both coils, one take), GO (charged, drives away)
# car, cutaway and field come from story.py; campus from campus.py
exec(open(__file__.replace("film.py","rev_common.py")).read())
P["turns"]=10; NF=N=int(os.environ["NF"]); C.max_bounces=5; C.transmission_bounces=2; path=lambda y:np.asarray(y,float)*0
_s=open(__file__.replace("film.py","story.py")).read(); exec(_s[_s.index("def drive("):_s.index("exec(open(__file__.replace(\"film.py\",\"campus.py")]); step=lambda f:None
exec(open(__file__.replace("film.py","campus.py")).read()) if "campus_near" not in globals() else None
def near(ct):
    o1=set(bpy.data.objects); campus_near(True); group(Matrix.Rotation(-math.pi/2,4,"Z")@Matrix.Translation((0,-857,-.25)),o1); cutpaving(ct)
    sun((-.62,-.58,.48),4.4,(1,.82,.62),.02); area((-120,-170,90),(0,0,15),110,80000,(.80,.89,1),50)
if SHOT_=="OPEN":
    ringm=mat("ringo",(.02,.03,.03),0,.5,em=2,emc=(.8,.9,1),fog=False); ramp(em_(ringm),[(-1,.6),(40,.8),(62,4),(NF+1,4)]); near(platform_open(ringm))
    e,we,_=rigcar(); drive(e,we,lambda f:pch([(-1,404),(0,398),(30,268),(56,204),(78,172),(NF+2,172)],f))
    camp([(-1,(-150,-104,46),(56,2,8),26),(NF+1,(-122,-90,37),(62,2,9),26)])
if SHOT_=="HERO":
    ringL=mat("rL",(.02,.03,.03),0,.5,em=2,emc=(.80,.90,1),fog=False); ringU=mat("rU",(.02,.03,.03),0,.5,em=0,emc=(.80,.90,1),fog=False)
    T0=64 # energy starts
    for m,a in((ringL,[(-1,3),(NF,3)]),(ringU,[(-1,0),(40,0),(56,4),(NF+1,3)])):
        ramp(em_(m),a); s_=m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"]; d=0 if m is ringL else 26
        for f in range(-1,NF+2): u=ss(T0-8+d,T0+6+d,f); key(s_,f,(.80*(1-u)+.30*u,.90*(1-u)+1*u,1*(1-u)+.16*u,1))
    ct=platform_open(ringL); near(ct); bigcoil(.15)
    # solid body dissolves into a clear outline; wheels, chassis, battery floor and the receiver stay solid
    sk={}
    for n_ in("SKIN","GLS","TRIM","RD"): sk[n_]=globals()[n_]; globals()[n_]=globals()[n_].copy(); 
    BM=[globals()[n_] for n_ in sk]; LM=glow("lmp",(.8,.9,1),3); BM.append(LM); e,we,B=rigcar(lights=LM)
    for n_ in sk: globals()[n_]=sk[n_]
    trb=BM[2]
    for m in BM: q=m.node_tree.nodes["Principled BSDF"].inputs["Alpha"]; [key(q,f,1-ss(24,48,f)) for f in range(-1,NF+2)]
    for w in we:
        for o in w.children:
            if o.data.materials[0]==trb: o.data.materials[0]=TRIM
    GH=ghost("gh",(.42,.68,1.0),[(-1,0),(25,0),(50,1),(100,.62),(NF+1,.62)]); G2=car2(Matrix.Identity(4),x_ray=GH); 
    for o in G2[:2]:
        o.parent=e; o.scale=(1.004,1.006,1.006)
        for f,h in((-1,True),(24,True),(25,False)): o.hide_render=h; o.keyframe_insert('hide_render',frame=f)
    for o in G2[2:]: bpy.data.objects.remove(o)
    CH=mat("chassis",(.20,.235,.28),.7,.34,coat=.3); ch=[box((0,0,9.6),(70,43,4.6),CH,1),box((0,0,9.6),(116,15,3.6),CH,.8)]+[box((x,0,12.6),(5,38,3.4),CH,.8) for x in(-46,47)]
    cb=flow("cbat",(.30,1,.16),"X",400,1,0,0,.2,[(-1,0),(T0+42,0),(T0+62,2.2),(NF+1,2.6)]); ch+=[box((x,-21.7,9.8),(8.6,.4,1.7),cb,.15) for x in np.linspace(-28,28,6)]
    pl=cyl((0,0,6.4),PAD-1.2,2.0,CH,(0,0,0)); rc,_=bigcoil(4.7,True); rr=ringt(PAD-1.4,5.3,ringU,.28); [setattr(o,"parent",e) for o in ch+[pl,rc,rr]]
    LIFT=lambda f:27*ss(28,60,f); XF=lambda f:pch([(-1,62),(0,59),(16,16),(26,0),(NF+2,0)],f); kfo(e,"location",lambda f:(XF(f),0,LIFT(f))); [kfo(w,"rotation_euler",lambda f:(0,XF(f)/12.6,0)) for w in we]
    area((-46,-70,8),(0,0,34),30,30000,(1,.90,.80),6); area((50,-60,6),(0,0,34),24,17000,(.72,.86,1),6); area((-16,-62,34),(0,-4,0),26,15000,(1,.93,.85),8); area((40,-90,60),(0,0,20),60,26000,(.8,.9,1),30)
    # electromagnetic field: few soft lines, light travelling upwards from platform to car
    F1=flow("flux",(.32,1,.20),"Z",15,.30,1.9,.62,.17,[(-1,0),(T0,0),(T0+10,1),(NF+1,1)],gate=(.8,T0,.95)); z0=1.2
    ztop=lambda :27+4.2; z=np.linspace(z0,ztop(),90); u=(z-z0)/(z[-1]-z0); bow=4*u*(1-u)
    for n_,r0,bw in((8,8.5,1.6),(12,17.6,5.0)):
        for k in range(n_): a=(k+.35)*2*math.pi/n_; r_=r0+bw*bow; line(np.stack([r_*math.cos(a),r_*math.sin(a),z],1),F1,.13)
    campus_fade(26,60,NF,ss)
    camp([(-1,(-128,-176,44),(6,0,20),27),(26,(-104,-166,40),(0,0,20),25),(66,(-44,-122,26),(0,0,19),21),(100,(-32,-108,17.5),(0,0,17.5),20),(NF+1,(-24,-103,15.5),(0,0,17.2),20)])
if SHOT_=="GO":
    g=mat("re",(.02,.03,.03),0,.5,em=3,emc=(.8,.9,1),fog=False); s_=g.node_tree.nodes["Principled BSDF"].inputs["Emission Color"]
    for f in range(-1,NF+2): u=ss(30,44,f); key(s_,f,(.30*(1-u)+.8*u,1*(1-u)+.9*u,.16*(1-u)+1*u,1))
    near(platform_open(g)); bigcoil(.15); ch=glow("chg",(.30,1,.16),3); ramp(em_(ch),[(-1,1.4),(12,3.6),(24,1.8),(34,3.0),(NF+1,3.0)]); e,we,_=rigcar(lights=ch); drive(e,we,lambda f:pch([(-1,0),(28,0),(44,-34),(60,-150),(NF+2,-330)],f))
    camp([(-1,(-150,-128,60),(-4,0,10),30),(NF+1,(-122,-112,72),(-2,0,2),33)])
for o_ in bpy.data.objects:
    if o_.type=="LIGHT": o_.visible_camera=False
run(NF,step)
