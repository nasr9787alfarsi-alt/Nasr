"""One camera for the whole film, in film frames (24 fps). Neighbouring shots share the same path around every join, so a join is only a change of light, never a change of place."""
LFL={"1":90,"2":75,"3":75,"4":105,"5":150,"6":105}; ATL={"1":0,"2":90,"3":165,"4":240,"5":345,"6":495}
def film(f): return ATL[SH]+f*(LFL[SH]-1)/(LEN[SH]-1)
def local(F): return (F-ATL[SH])*(LEN[SH]-1)/(LFL[SH]-1)
def sky(p,el,az=9,d=10.): e,a=math.radians(el),math.radians(az); return (p[0]+d*math.cos(e)*math.cos(a),p[1]+d*math.cos(e)*math.sin(a),p[2]+d*math.sin(e))
p1,p2=(-3.42,-2.22,1.36),(-69.35,1.95,2.25)
JA=[(-20,(-2.5,-2.75,.82),(6.6,.10,.62),31,9.5,5.6),(0,(-2.5,-2.75,.82),(6.6,.10,.62),31,9.5,5.6),(45,(-2.75,-2.60,.92),(4.6,-.02,.50),30,6.6,5.6),(77,(-3.28,-2.30,1.20),(3.6,-.02,.32),28.4,6.4,5.6),(90,p1,sky(p1,50),25,12,5.6),(110,p1,sky(p1,50),25,12,5.6)] # 1: at the end the eye goes up to the light
JB=[(70,p2,sky(p2,50),25,12,8),(90,p2,sky(p2,50),25,12,8),(104,(-69.6,1.70,1.92),(-64.3,3.10,1.55),25,4.4,8),(130,(-69.95,.60,1.12),(-56,.90,1.28),23.4,5.4,9),(144,(-69.4,.22,.86),(-49,.05,1.30),22,6.4,10),
(155,(-60.5,.12,.95),(-44,0,1.30),20.5,7,10),(165,(-48.2,.10,1.20),(-36.5,-.25,1.36),19.4,7,9),(173,(-39.6,.62,1.32),(-31.6,-1.75,1.44),19,6,8),(182,(-36.3,1.15,1.34),(-30.0,-2.75,1.50),18.8,5.2,8),(196,(-35.5,1.02,1.35),(-29.2,-2.15,1.47),18.5,5.2,8),(216,(-34.4,.24,1.41),(-24.5,-.32,1.30),18,6.5,8),
(226,(-31.5,.04,1.40),(-20.5,-.10,1.12),18,7.5,8),(234,(-20.5,-.10,1.32),(-9,-.30,.72),19,7.5,8),(241,(-8.2,-.40,1.20),(-.4,-.25,.26),21,5.5,6.5),(248,(-3.05,-.60,1.12),(.10,-.18,.08),22.6,3.0,5.6),(256,(-2.32,-.62,1.10),(.20,-.17,.06),23,2.4,5.6),
(287,(-2.12,-.52,1.16),(.18,-.14,.05),23,2.2,5.6),(332,(-2.22,-.40,1.33),(.27,-.09,.09),23,2.4,5.6),(350,(-2.42,-1.30,1.32),(.22,-.05,.14),21.6,2.9,6.5),(372,(-1.22,-3.85,.88),(-.18,0,.42),18,4.0,9),(410,(-.10,-2.16,.40),(-.02,0,.335),15.4,1.9,11),
(486,(.05,-2.02,.40),(0,0,.335),15.4,1.8,11),(504,(1.75,-2.55,.62),(-.20,0,.42),20,2.8,8),(524,(4.20,-2.75,1.03),(-1.0,.05,.50),28.4,5.1,6.3),(552.7,(3.00,-2.45,2.40),(-.38,-.03,.06),28.5,4.6,6.3),(580.6,(1.05,-1.60,3.72),(-.08,-.16,0),29.6,4.1,8),(600,(0,-1.05,4.02),(0,-.25,0),30,4.1,8),(640,(0,-1.05,4.02),(0,-.25,0),30,4.1,8)]
def cams(K_,sig_=5): # the shot's own keys are replaced by the shared path
    J=JA if SH=="1" else JB; Fs=np.arange(-30,660); A=np.array([[pch([(k[0],v) for k in J for v in [(*k[1],*k[2],k[3],k[4],k[5])[j]]],F) for j in range(9)] for F in Fs]); A=gsm(A,3); fr=list(R_)
    A=np.stack([np.interp([film(f) for f in fr],Fs,A[:,j]) for j in range(9)],1); o=camera(A[0,:3],A[0,3:6],A[0,6],A[0,7],A[0,8]); c=o.data; o.rotation_mode="QUATERNION"; pq=None
    for f,a in zip(fr,A):
        q=(Vector(a[3:6])-Vector(a[:3])).to_track_quat("-Z","Y")
        if pq and q.dot(pq)<0: q.negate()
        pq=q.copy(); o.location=a[:3]; o.rotation_quaternion=q; c.lens=a[6]; c.dof.focus_distance=a[7]; c.dof.aperture_fstop=a[8]
        o.keyframe_insert("location",frame=f); o.keyframe_insert("rotation_quaternion",frame=f); c.keyframe_insert("lens",frame=f); c.dof.keyframe_insert("focus_distance",frame=f); c.dof.keyframe_insert("aperture_fstop",frame=f)
def X45(F): # the waiting car starts to roll as the coil is finished and stops above it
    u=min(1,max(0,(F-340)/44.)); u=u**.9; return 5.7*(1-u*u*(3-2*u))

HK=[(60,-70.1),(90,-70.1),(115,-67),(132,-61.5),(149,-51.5),(163,-40.5),(170,-36.6),(189,-33.2),(212,-26.0),(226,-15),(236,-5.5),(244,-1.7),(260.6,.028),(300,.028)]
HX_=lambda F:pch(HK,F) # where the tip of the cable is, one motion for three scenes
def lane(x): # the one line the cable lies on, from the array through the hall to the coil
    x=np.asarray(x,float); f=np.clip((-47-x)/12,0,1); f=f*f*(3-2*f); a=.40*np.sin((x+72.4)*.36)*f+.10*np.sin((x+41)*.5)*np.clip((x+47)/4,0,1); w=np.clip((x+23)/16,0,1); w=w*w*(3-2*w); return a*(1-w)+(-.2605-(.028-x)*.1081)*w
