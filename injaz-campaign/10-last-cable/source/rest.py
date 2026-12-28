# low-resolution motion tests for shots 7 to 10. env SHOT = s7a | s7b | s8 | s9 | s10
SHOT=os.environ["SHOT"]; w0=(P["R_out"]-P["R_in"])/P["turns"]*.47; ZT=w0+.02; ZR=ZT+1.25; N={"s7a":36,"s7b":22,"s8":82,"s9":43,"s10":1}[SHOT]
def em(n,c,e): m=mat(n,(.02,.03,.025),0,.5,em=e,emc=c,fog=False); return m,m.node_tree.nodes["Principled BSDF"].inputs
W1,w1=em("white",(.70,.88,1),5); G1,g1=em("green",(.40,1,.22),0); fog(0)
sky([(0,(.001,.003,.008)),(.47,(.003,.008,.02)),(.5,(.012,.03,.065)),(.56,(.006,.016,.04)),(1,(.004,.010,.024))])
def rig(objs): # parent to an empty that carries the animation
    bpy.ops.object.empty_add(); e=bpy.context.object
    for o in objs: o.parent=e
    return e
def kf(o,p,f,v): setattr(o,p,v); o.keyframe_insert(p,frame=f)
def arcv(a0,a1,r=11.9): q=np.linspace(a0,a1,200); p=np.stack([r*np.cos(q),r*np.sin(q),np.full_like(q,.10)],1); _,a,b=basis(p,np.array([0,0,1.])); return tubes(p,a,b,np.full(200,.055),6)
def poses(K,f): # keyed camera: (frame, pos, target, lens, focus, k)
    g=lambda i,j:pch([(k[0],k[i][j] if j is not None else k[i]) for k in K],f); return look([g(1,j) for j in range(3)],[g(2,j) for j in range(3)],(0,0,1),g(3,None),math.exp(pch([(k[0],math.log(k[4])) for k in K],f)),g(5,None))
if SHOT!="s7b": FL=box((0,0,-.5),(1600,1600,1),GLASS,0)
def pod(z): rx,_=coil(z,True); l=lathe([(0,.0),(10.6,.0),(11,.3),(11,1.3),(15,3.2),(15,6)],mat("pod",(.02,.022,.026),.4,.35),z=z+w0+.05); return [rx,l]
if SHOT=="s7a": # coil glides beneath the car; second arc completes the circle
    tx,_=coil(ZT); a1=mesh("arc1",arcv(math.pi*.02,math.pi*.98),quads(200,6),W1); e=rig([tx,a1]); pod(ZR+.35); car(Matrix.Translation((14,8,1.4))); a2=Live("arc2",W1)
    for f in range(-1,N+2): kf(e,"location",f,(0,-26*(1-ss(-6,24,f)),0))
    area((-26,-34,2.2),(0,0,3),16,9000,(.65,.82,1),2); area((24,-30,2),(0,0,3),14,6000,(1,.66,.4),2); area((0,34,6),(0,0,2),50,9000,(.5,.72,1),4); area((0,0,120),(14,0,40),150,60000,(.6,.78,1),8)
    camkeys(lambda f:poses([(0,(-13,-52,5.4),(1,-10,1.6),30,40,.003),(36,(-9,-37,3.2),(1,0,1.9),34,28,.003)],f),N)
    def step(f):
        def v(f): d=arcv(math.pi*.98,math.pi*(.98+1.04*max(.004,ss(20,34,f)))); d[:,1]+=-26*(1-ss(-6,24,f)); return d
        a2.set(v(f),v(f+1),quads(200,6),f)
if SHOT=="s7b": # relay contacts meet: the click lands on frame 11
    SV=mat("silver",(.86,.84,.80),1,.16); up=[];dn=[]
    pr=lambda s:lathe([(0,s*.0),(1.2,s*.07),(2.0,s*.27),(2.4,s*.64),(2.5,s*1.0),(2.5,s*1.9)],SV)
    dn=[pr(-1),box((0,3.2,-2.25),(4.2,12,.7),CU,.12)]; up=[pr(1),box((0,3.2,2.25),(4.2,12,.7),CU,.12)]; e=rig(up)
    for f in range(-1,N+2): kf(e,"location",f,(0,0,.55*(1-ss(3,11,f))+.05*math.exp(-max(0,f-11)/1.6)*abs(math.sin((f-11)*1.5))*(f>11)))
    box((0,0,-5.2),(200,200,1),GLASS,0); nboxes([((0,9.3,-2.9),(.10,12,.04)),((0,9.3,2.9),(.10,12,.04))],W1)
    area((-9,-6,5),(0,0,0),4,700,(.65,.82,1),9); area((9,-3,-1),(0,0,0),3,420,(1,.66,.4),8); area((0,14,0),(0,0,0),12,900,(.4,.65,1),.8)
    camkeys(lambda f:poses([(0,(-4.8,-9.6,1.7),(.2,0,.1),40,10.4,.010),(22,(-4.2,-8.6,1.3),(.2,0,.05),40,9.3,.010)],f),N); step=lambda f:None
if SHOT=="s8": # energy crossing: one move from under the car into the gap
    coil(ZT); pod(ZR); car(Matrix.Translation((14,0,1.2))); mesh("ring",arcv(0,2*math.pi),quads(200,6),G1)
    r=np.linspace(.3,10,400); B=np.abs(Bfield(r,np.full(400,.6))[1]); pr=B*r; pr/=pr.sum(); n=int(os.environ.get('NG','1700')); GR.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.6; R_=rng.choice(r,n,p=pr)+rng.normal(0,.03,n); ed=rng.random(n)<.40; R_=np.where(ed,rng.uniform(8.2,9.9,n),R_); A_=np.round(rng.random(n)*130)/130*2*np.pi+rng.normal(0,.005,n); Z_=rng.random(n); S_=rng.uniform(.5,1.1,n); V_=rng.uniform(.75,1.25,n); lo=ZT+w0+.03; hi=ZR-w0-.03
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); t_=bpy.context.object; bv=np.array([q.co[:] for q in t_.data.vertices]); bf=np.array([q.vertices[:] for q in t_.data.polygons]); bpy.data.objects.remove(t_); FF=(bf[None]+(np.arange(n)*len(bv))[:,None,None]).reshape(-1,3)
    CK=[(0,(-9,-34,3.1),(1.2,0,2.0),34,24,.003),(30,(-7.2,-25,2.1),(.9,0,1.3),34,15.5,.003),(62,(-2.9,-13.2,1.05),(.2,0,.86),31,4.2,.004),(82,(-2.2,-11.7,.94),(0,0,.82),30,3.1,.004)]
    def dist(f): return pch([(k[0],k[4]) for k in CK],f)
    def gv(f,z): s=.0125*(dist(f)/3.1)**.5*S_*np.sin(np.pi*np.clip(z,0,1))**.6*ss(2,22,f); return (np.stack([R_*np.cos(A_),R_*np.sin(A_),lo+(hi-lo)*np.clip(z,0,1)],1)[:,None]+bv[None]*s[:,None,None]*np.array([.30,.30,3.0])).reshape(-1,3)
    gr=Live("grains",GR); lt=[area((-50,-60,3),(0,0,1),26,9000,(.65,.82,1),3),area((75,40,30),(0,0,1),30,12000,(1,.66,.4),4),area((-14,-22,3.2),(0,0,1.2),3,900,(1,.8,.62),2)]; area((0,0,95),(14,0,40),150,60000,(.6,.78,1),8); mac=[area((-14,-16,.8),(0,-6,.8),5,900,(.65,.82,1),1.2),area((9,-16,1.0),(0,-6,.8),3,520,(1,.66,.4),1)]
    camkeys(lambda f:poses(CK,f),N)
    def step(f):
        z=(Z_+f*.030*V_)%1; z1=z+.030*V_; gr.set(gv(f,z),gv(f+1,np.minimum(z1,1)),FF,f); g1["Emission Strength"].default_value=1.2*ss(-5,4,f)*(1-.97*ss(20,42,f)); k=ss(30,64,f)
        for l,e in zip(mac,(900,520)): l.data.energy=e*k+.001
if SHOT=="s9": # nothing to unplug: the car leaves, the ring fades
    coil(ZT); mesh("ring",arcv(0,2*math.pi),quads(200,6),G1); e=rig(car(Matrix.Identity(4))+pod(ZR))
    for f in range(-1,N+2): s=max(0,(f+10)/52); kf(e,"location",f,(14+185*s**2.2,70*s**2.8,0)); kf(e,"rotation_euler",f,(0,0,.42*s**1.8))
    sl=[area((-95,60,40),(0,0,0),24,42000,(.7,.84,1),20)]; sl+=[area((60,170,90),(60,96,30),120,90000,(.6,.78,1),8),area((-50,60,30),(40,90,20),20,26000,(1,.66,.42),50),area((-30,-60,26),(20,0,16),14,26000,(.62,.8,1),70)]
    # the big rear lamp shapes the car and the copper but must not draw a white slab on the floor
    LC=bpy.data.collections.new('nofloor'); LC.objects.link(FL); sl[1].light_linking.receiver_collection=LC; LC.collection_objects[0].light_linking.link_state='EXCLUDE'
    camkeys(lambda f:poses([(0,(-34,-112,50),(20,-4,9),27,126,.0025),(43,(-22,-86,62),(12,2,2),27,106,.0025)],f),N)
    def step(f): g1["Emission Strength"].default_value=2.2*(1-ss(16,30,f))
if SHOT=="s10": # single plate, coil seen from exactly above, matched to the logo's native size
    coil(ZT); mesh("ring",arcv(0,2*math.pi),quads(200,6),mat("dead",(.5,.52,.55),1,.25)); area((-34,34,40),(0,0,0),14,26000,(.70,.84,1),5); area((44,-14,34),(0,0,0),3,24000,(1,.72,.48),40); area((-30,-6,52),(0,0,0),3.5,13000,(1,.90,.80),70)
    YO=(960-820)*(20*1920/612)/1920; cam.type="ORTHO"; cam.ortho_scale=20*1920/612; cam.dof.use_dof=False; camkeys(lambda f:look((0,-YO,100),(0,-YO,0),(0,1,0),85,100,.0001),N); step=lambda f:None
for o_ in bpy.data.objects: # studio lamps may reflect in things but must never appear in shot
    if o_.type=="LIGHT": o_.visible_camera=False
run(N,step)
