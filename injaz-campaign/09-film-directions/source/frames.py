"""Style frames for three film directions. Rough look tests, not production. usage: frames.py cable|spiral|palace|totality OUT WIDTH SPP"""
exec(open(__file__.replace('frames.py','scene.py')).read())
def noise(x,y,seed,n=7): # smooth sum of rotated sines, enough for dunes
    g=np.random.default_rng(seed); o=0
    for i in range(n):
        a=g.uniform(-.5,.5); f=.035*1.75**i; o=o+np.sin((x*np.cos(a)+y*np.sin(a))*f+g.uniform(0,6)+.9*np.sin(y*f*.6+i))/1.9**i
    return o
def sun(d,power,col,ang):
    l=bpy.data.lights.new("s","SUN"); l.energy=power; l.color=col; l.angle=ang; o=bpy.data.objects.new("s",l); o.rotation_euler=(-Vector(d)).to_track_quat("-Z","Y").to_euler(); S.collection.objects.link(o)
RUB=mat("rubber",(.006,.007,.009),0,.34,coat=.25,bump=5); NAV=mat("floor",(.003,.012,.03),0,.19)
def braid(p,r,m=RUB,n=26,tw=5.): # woven jacket: counter-wound strands on a core
    v,f=tube(p,r*.95,48); mesh("core",v,f,m); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; a=np.cross(t,[0,0,1.]); a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(a,t); V=[];F=[];o=0
    for d in(1,-1):
        for i in range(n):
            q=2*np.pi*i/n+d*s/(r*tw)*2*np.pi/2; w=r*(.965+.02*np.sin(q*n/2)); c=p+(np.cos(q)*w)[:,None]*a+(np.sin(q)*w)[:,None]*b; v,f=tube(c,r*.055,6); V.append(v);F.append(f+o);o+=len(v)
    mesh("braid",np.concatenate(V),np.concatenate(F),m)
if MODE=="cable":
    SAND=mat("sand",(.42,.20,.085),0,.8,bump=30); ys=np.concatenate([np.linspace(-6,40,520),np.linspace(40.3,700,620)]); xs=np.concatenate([np.linspace(-420,-26,240),np.linspace(-25.8,25.8,520),np.linspace(26,420,240)]); X,Y=np.meshgrid(xs,ys)
    h=lambda x,y:(1-np.abs(np.sin(noise(x*.55,y*.55,5)*1.15)))**1.5*7.5*np.clip((y-14)/90,0,1)+.35*noise(x*2,y*2,9,3)*np.clip(y/60,.15,1)
    path=lambda y:2.6*np.sin(y*.055+.35)*np.clip(y/30,.2,1)+9*np.sin(y*.013)*np.clip(y/200,0,1)
    Z=h(X,Y)+.022*np.sin(Y*5.2+1.3*np.sin(X*.9)+.8*np.sin(X*2.3+Y*.5))*np.exp(-Y/45); cx=path(Y); Z=Z-.30*np.exp(-((X-cx)/1.1)**2)+.22*np.exp(-((np.abs(X-cx)-1.55)/.5)**2)
    n,m=X.shape; i,j=np.meshgrid(np.arange(n-1),np.arange(m-1),indexing="ij"); a=i*m+j; mesh("dunes",np.stack([X,Y,Z],-1).reshape(-1,3),np.stack([a,a+1,a+m+1,a+m],-1).reshape(-1,4),SAND)
    y=np.concatenate([np.linspace(-5,60,2600),np.linspace(60.1,690,1500)]); p=np.stack([path(y),y,h(path(y),y)+.50],1); braid(p,.70)
    PV=mat("pv",(.004,.012,.05),.2,.08,coat=1); FRM=mat("frame",(.5,.5,.52),1,.3)
    for k in range(9):
        for s in range(5):
            x=15+15.5*s; yy=30+k*17; z=float(h(np.array(x),np.array(yy)))+3.4
            box((x,yy,z),(14,7.4,.18),PV,.03,(math.radians(30),0,0)); 
            for q in range(8): box((x-7+q*2,yy,z+.12),(.07,7.4,.05),FRM,0,(math.radians(30),0,0))
            for q in(-5,5): box((x+q,yy,z-3),(.22,.22,6),FRM,0)
    d=Vector((-.95,.42,.21)).normalized(); sun(d,11,(1,.56,.27),.012); sun((-.5,-.6,.8),.55,(.45,.62,1),.6); sky([(0,(.05,.03,.03)),(.49,(.55,.22,.09)),(.507,(1.5,.62,.22)),(.54,(.62,.30,.24)),(.62,(.10,.14,.28)),(.8,(.012,.035,.10)),(1,(.004,.012,.04))]); fog(.0022)
    for m_ in bpy.data.materials:
        for nn in m_.node_tree.nodes:
            if nn.type=="EMISSION": nn.inputs[0].default_value=(.75,.32,.16,1)
    aim((-2.0,-3.6,2.35),(.55,14,1.5),20,7,.0035)
if MODE=="spiral":
    sky(STUDIO); c,_=coil(0); wr=wr*1; box((0,0,-wr-.5),(300,300,1),NAV,0)
    t=np.linspace(0,1,2600); y=-(t*62); x=P["R_out"]-.27-15*np.sin(t*2.6)*t**.75; p=np.stack([x,y,np.full_like(x,.30)],1); braid(p[40:],.56,n=22); 
    r=np.linspace(0,1,160); 
    lathe([(.0,0),(.60,0),(.66,.08),(.66,1.0),(.60,1.1),(.3,1.1)],mat("ferrule",(.75,.76,.78),1,.18),k=64).matrix_world=__import__("mathutils").Matrix.Translation((P["R_out"]-.27,-.55,.3))@__import__("mathutils").Matrix.Rotation(math.pi/2,4,"X")
    # razor-thin line of light, as from a car sill above
    area((0,30,9),(0,0,0),60,3000,(.72,.86,1),.5); area((-20,14,16),(0,0,0),10,5200,(.7,.84,1)); area((22,-4,3.5),(2,0,0),5,1700,(1,.60,.30),3); area((-26,-20,5),(0,-8,0),4,1500,(.35,.6,1),14)
    aim((2,-39,20),(.6,-3.6,0),40,41,.0045)
if MODE=="palace":
    IR=mat("iron",(.045,.047,.052),1,.30); P["gap"]=4.6; G=4.6; coil(0); coil(G,True); lathe([(0,-.02-wr),(60,-.02-wr)],DARK); sky([(0,(.002,.005,.012)),(.45,(.01,.03,.07)),(.505,(.62,.80,1.0)),(.56,(.05,.13,.27)),(1,(.003,.01,.03))])
    pts=[];ax=[]; L=[]
    for r0,z0 in((4.75,.34),(4.45,.34),(4.0,.34),(2.6,.34)):
        r=np.array([r0]);z=np.array([z0]);l=[]
        for _ in range(3000):
            br,bz=Bfield(r,z); n=np.hypot(br,bz); r=r+.02*br/n; z=z+.02*bz/n
            if z[0]>G-.35 or z[0]<.3 or r[0]>13: break
            l.append((r[0],z[0],br[0]/n[0],bz[0]/n[0]))
        L.append(np.array(l)); print("LINE",r0,len(l),L[-1][:,1].max(),L[-1][-1,:2],flush=True)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); t=bpy.context.object; bv=np.array([q.co[:] for q in t.data.vertices]); bf=np.array([q.vertices[:] for q in t.data.polygons]); bpy.data.objects.remove(t)
    V=[];F=[];o=0; ribs=64
    for li,l in enumerate(L):
        for k in range(ribs):
            ph=2*np.pi*(k+.5*(li%2))/ribs; m=26*len(l)//10; i=rng.integers(0,len(l),m); q=l[i]; w=.055*(1.5-.8*np.sin(np.pi*i/len(l)))*[1,.8,.7,.5][li]; j=rng.normal(0,1,(m,3))*w[:,None]
            c=np.stack([q[:,0]*np.cos(ph),q[:,0]*np.sin(ph),q[:,1]],1)+j; d=np.stack([q[:,2]*np.cos(ph),q[:,2]*np.sin(ph),q[:,3]],1)+rng.normal(0,.22,(m,3)); d/=np.linalg.norm(d,axis=1)[:,None]; s=rng.uniform(.010,.022,m)
            v=bv[None]*s[:,None,None]; al=(v*d[:,None]).sum(-1,keepdims=True); v=v+al*d[:,None]*2.4; V.append((c[:,None]+v).reshape(-1,3)); F.append((bf[None]+(np.arange(m)*len(bv))[:,None,None]).reshape(-1,3)+o); o+=m*len(bv)
    mesh("iron",np.concatenate(V),np.concatenate(F),IR); fog(.03); dust(1500,wr,G*.8,.003,.009)
    area((7.4,8.5,2.6),(7.2,0,1.2),2.2,240,(.75,.88,1),2.6); area((2,-3,2.2),(7.3,2,1.5),2.4,130,(1,.62,.34)); area((13.5,-2,1.4),(7.3,2,1.5),2.4,110,(1,.62,.34)); area((-2,14,2),(5,3,1.5),4,300,(.7,.85,1))
    aim((7.35,-4.6,wr+.42),(6.75,2.5,1.75),17,4.5,.0035)
if MODE=="totality":
    sky([(0,(.001,.003,.008)),(.49,(.02,.03,.05)),(.503,(.85,.36,.13)),(.525,(.16,.11,.13)),(.60,(.012,.025,.055)),(1,(.002,.006,.018))]); coil(0); lathe([(0,-.02-wr),(60,-.02-wr)],DARK); G=5.2; coil(G,True,(.3,-1.2)); dust(2600,wr*.6,G*.8); fog(.012)
    SUNM=mat("sun",(1,.8,.5),0,.5,em=60,emc=(1,.78,.5),fog=False); lathe([(0,0),(56,0)],SUNM,z=0,k=128).matrix_world=__import__("mathutils").Matrix.Translation((9,330,240))@__import__("mathutils").Matrix.Rotation(math.radians(125),4,"X")
    BL=mat("moon",(0,0,0),0,1,fog=False); lathe([(0,0),(54,0)],BL,k=128).matrix_world=__import__("mathutils").Matrix.Translation((7.4,320,232.6))@__import__("mathutils").Matrix.Rotation(math.radians(125),4,"X")
    sun((9,330,240),3.2,(1,.70,.42),.02); area((-9,-9,1.2),(0,2,G),3,520,(1,.55,.28)); area((9,-6,1),(0,3,G),3,260,(.45,.65,1))
    aim((-.4,-9.3,wr+.45),(.1,-2.4,3.3),13,5,.0025)
go(OUT)
if MODE=='totality' or MODE=='cable':   # lens bloom
    from PIL import Image,ImageFilter,ImageChops
    a=Image.open(OUT).convert('RGB'); b=a.point(lambda v:max(0,v-215)*6)
    for q,g in((.006,.9),(.03,.6),(.09,.45)): a=ImageChops.screen(a,b.filter(ImageFilter.GaussianBlur(q*WID)).point(lambda v:int(v*g)))
    a.save(OUT)
