# THE CHASE, 10.5 s: skin > desert > storage hall > the car. One continuous camera, no cuts.
N=306; g_=np.random.default_rng(5); W=[(g_.uniform(-.5,.5),g_.uniform(0,6)) for _ in range(7)]
def nz(x,y,n=7,k=1.):
    o=0
    for i in range(n): a,p=W[i]; fr=.035*1.75**i*k; o=o+np.sin((x*np.cos(a)+y*np.sin(a))*fr+p+.9*np.sin(y*fr*.6+i))/1.9**i
    return o
Y1=620.
def dune(x,y): e=np.clip((y-14)/90,0,1)*(1-sa(500,598,y)); return (1-np.abs(np.sin(nz(x*.42,y*.42)*1.15)))**1.5*11*e+.35*nz(x,y,3,2)*np.clip(y/60,.15,1)*(1-sa(520,600,y))
def path(y): y=np.asarray(y,float); return (3.2*np.sin(y*.045+.35)*np.clip(y/30,.2,1)*(1-.8*sa(70,190,y))+16*np.sin(y*.0145)*np.clip(y/200,0,1))*(1-sa(470,610,y))
def ground(x,y): # the cable runs in a smooth, wide valley so no dune can ever hide it from the camera
    x=np.asarray(x,float); y=np.asarray(y,float); c=path(y); k=sa(26,52,y); g=sum(dune(c,y+o)*w_ for o,w_ in((-24,.06),(-16,.12),(-8,.19),(0,.26),(8,.19),(16,.12),(24,.06)))*.45+3.2*k*(1-sa(520,596,y)); w=np.exp(-((x-c)/13.)**4)*k; L=1-.93*sa(4,16,c-x)*(1-sa(150,230,c-x))*k; return dune(x,y)*L*(1-w)+g*w
R=.70
def T(f): return f/24.
def heady(f): return pch([(-1,90),(0,100),(2.2,215),(3.6,330),(5,490),(6,622),(7.2,775),(8.3,905),(9.2,973),(9.9,991),(11,993)],T(f))
def rear(f): return pch([(8.6,0),(9.6,.72),(9.95,1.05),(10.15,.98),(10.4,1),(12,1)],T(f))
ALIVE=lambda y,f: .55*np.sin(y*.05-T(f)*7)*sa(20,120,y)*(1-sa(850,960,y))
def cpath(y,f): z=ground(path(y),y)+R*.8; z=z*(1-sa(600,612,y))+R*sa(600,612,y); return np.stack([path(y)+ALIVE(y,f),y,z+rear(f)*11.5*sa(944,990,y)],1)
xs=np.concatenate([np.linspace(-520,-30,230),np.linspace(-29.7,29.7,420),np.linspace(30,520,230)]); ys=np.concatenate([np.linspace(-6,44,480),np.linspace(44.4,Y1-8,1150)]); X,Y=np.meshgrid(xs,ys); Z=ground(X,Y)+.03*np.sin(Y*5.2+1.3*np.sin(X*.9)+.8*np.sin(X*2.3+Y*.5))*np.exp(-Y/60); cx=path(Y); Z=Z-.28*np.exp(-((X-cx)/1.3)**2)+.25*np.exp(-((np.abs(X-cx)-1.9)/.6)**2)
n,m=X.shape; i,j=np.meshgrid(np.arange(n-1),np.arange(m-1),indexing="ij"); a=i*m+j; SAND=mat("sand",(.42,.20,.085),0,.8,bump=3); mesh("dunes",np.stack([X,Y,Z],-1).reshape(-1,3),np.stack([a,a+1,a+m+1,a+m],-1).reshape(-1,4),SAND)
PV=mat("pv",(.004,.012,.05),.2,.08,coat=1); FRM=mat("frame",(.5,.5,.52),1,.3); A=[];B=[];D=[]
for y in np.arange(70,560,34):
    for sd in(-1,1):
        for k in range(4):
            x=float(path(y))+(sd*(34+k*47) if sd>0 else -(78+k*47)); z=float(ground(np.array(x),np.array(y)))+11; A.append(((x,y,z),(43,21,.5))); D+=[((x+q,y,z-9),(.7,.7,18)) for q in(-14,14)]
            B+=[((x,y,z),(.22,21,.12),(-21.5+q*43/12,0,.3)) for q in range(13)]+[((x,y,z),(43,.22,.12),(0,-10.5+q*7,.3)) for q in range(4)]
nboxes(A,PV,math.radians(30)); nboxes(B,FRM,math.radians(30)); nboxes(D,FRM)
# storage hall: closed monolith, entered through a slot
GL=[((0,870,-.5),(700,2*(870-Y1)+16,1))]; nboxes(GL,GLASS); q=[]
for sd in(-1,1): q+=[((sd*(13+38),Y1-2,30),(76,8,110)),((sd*47,762,40),(4,290,84))]
q+=[((0,Y1-2,68),(30,8,74)),((0,762,64),(100,290,4))]
for y in np.arange(640,905,22): q+=[((sd*31,y,31),(5,4,62)) for sd in(-1,1)]+[((0,y,60),(66,4,5))]
nboxes(q,CONC)
CAB=mat("cab",(.016,.02,.028),.6,.32,coat=.5); cy=np.arange(640,900,12.); nboxes([((sd*20,y,13),(12,10.4,26)) for y in cy for sd in(-1,1)],CAB); nboxes([((sd*13.96,y+q,13),(.1,.10,24)) for y in cy for sd in(-1,1) for q in(-3.4,-1.7,1.7,3.4)],mat("groove",(.002,.002,.003),0,.6))
SE=[]
for k,y in enumerate(cy): m=mat(f"seam{k}",(1,1,1),0,.5,em=0,emc=(.72,.88,1),fog=False); nboxes([((sd*13.9,y,13.5),(.5,.30,20)) for sd in(-1,1)],m); SE.append((y,m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]))
LT=mat("line",(.75,.9,1),0,.5,em=0,emc=(.70,.88,1),fog=False); LS=LT.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
BACK=nboxes([((0,1300,150),(1400,4,400))],mat("back",(.004,.010,.022),0,.9))
nboxes([((0,1290,75),(300,4,152))],bpy.data.materials['back'])
cars=car(Matrix.Translation((14,1023,0))); st=nboxes([((14,995.6,11),(118,.14,.2))],LT)
qq=np.linspace(0,math.pi,120); cc=np.array([4,990-27,0]); rp=np.stack([cc[0]+12*np.cos(qq),cc[1]+12*np.sin(qq),np.full(120,.08)],1); _,aa,bb=basis(rp,np.array([0,0,1.])); ARC=Live("arc",mat("line2",(.75,.9,1),0,.5,em=5,emc=(.70,.88,1),fog=False))
sun(Vector((-.95,.42,.21)).normalized(),11,(1,.56,.27),.012); sun(Vector((-.5,-.6,.8)),.55,(.45,.62,1),.6)
for y in range(700,900,50): area((0,y,57),(0,y,0),5,11000,(.6,.78,1),36)
area((-60,960,60),(10,1000,10),50,60000,(.62,.80,1),10); area((90,985,46),(20,1010,10),14,36000,(1,.70,.45),60); area((0,1010,95),(10,1022,40),150,60000,(.6,.78,1),8)
SK=[(0,(.05,.03,.03)),(.49,(.55,.22,.09)),(.507,(1.5,.62,.22)),(.54,(.62,.30,.24)),(.62,(.10,.14,.28)),(.8,(.012,.035,.10)),(1,(.004,.012,.04))]
cab=Live("cable",RUB); cap=Live("cap",STEEL); core=Live("core",CU); NP=900
def win(f): y0=cy_(f)-7; h=heady(f); u=np.linspace(0,1,NP); return y0+(h-y0)*(u if h-y0<45 else (.45*u+.55*u**3.2) if h-y0<140 else (.22*u+.78*u**3.4))
def cy_(f): return pch([(-1,-3.5),(0,-3.2),(1.3,1.5),(2.2,17),(3.2,122),(4.6,362),(6.0,602),(7.2,755),(8.4,897),(9.3,951),(10,962),(11,964.5)],T(f))
def mk(f,y): p=cpath(y,f); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]); return p,s-s[-1]
def rawcam(f):
    t=T(f); y=cy_(f); xo=pch([(0,-1.0),(1.2,-1.25),(2.2,-2.6),(3.4,4.2),(4.7,-3.0),(6,2.4),(7.3,-3.4),(8.5,-4.5),(9.5,-9),(10.5,-11)],t); zo=pch([(0,1.05),(1.2,1.35),(2.2,2.8),(3.4,3.0),(4.7,3.4),(6,2.6),(7.3,2.6),(8.6,3.4),(9.6,6.2),(10.5,7.2)],t)
    b=cpath(np.array([y]),f)[0]; gx=b[0]+xo; gz=float(np.max(ground(gx+np.array([-2.,0,2]),y+np.array([0.,4,9]))))*(y<600); z=max(b[2]+zo,gz+(.55 if t<1.6 else 1.6)); la=pch([(0,1.5),(1.2,2.1),(2.4,26),(6,24),(8.4,30),(9.6,30),(10.5,28)],t); q=cpath(np.array([y+la]),f)[0]
    tx,tz=q[0]*1.,q[2]+pch([(0,-.1),(1.2,.0),(2.4,3),(6,2.4),(8.4,2.5),(9.6,2.5),(10.5,2)],t); d_=ss(10.2,12.8,t); gx+=2.2*d_; z-=1.0*d_; tz-=1.6*d_; w=ss(9,10,t); tx=tx*(1-w)+2.5*w; roll=.055*math.sin(t*2.1)*ss(2,3,t)*(1-ss(8.4,9.4,t)); lens=pch([(0,42),(1.1,38),(2.4,20),(3,17),(6,16),(8.4,19),(10.5,25)],t)
    return (gx,y,z),(tx,q[1],tz),(math.sin(roll),0,math.cos(roll)),lens,pch([(0,1.25),(1.2,1.9),(2.6,14),(8.4,20),(9.6,28),(10.5,30)],t),pch([(0,.012),(1.4,.006),(2.6,.0015),(8.4,.002),(10.5,.004)],t)
def smooth_path(sig=9): # a heavy camera head: it floats over the dunes instead of copying them
    F0,F1=-40,N+40; raw=[rawcam(f) for f in range(F0,F1)]; A=np.array([[*r_[0],*r_[1]] for r_ in raw]); w=np.exp(-.5*(np.arange(-4*sig,4*sig+1)/sig)**2); w/=w.sum(); G=lambda a:np.convolve(np.pad(a,4*sig,mode="edge"),w,"valid"); fr=np.arange(F0,F1); k=sa(8,28,fr)*(1-sa(222,244,fr)); B=A.copy()
    for c in(2,5): B[:,c]=G(A[:,c])
    B[:,4]=A[:,1]+G(A[:,4]-A[:,1]); B[:,0]=path(A[:,1])+G(A[:,0]-path(A[:,1])); B[:,3]=path(B[:,4])+G(A[:,3]-path(A[:,4])) # smooth the hand, never the pursuit
    gr_=np.array([float(np.max(ground(x+np.array([-2.,0,2]),y+np.array([0.,5,10]))))*(y<600)+1.0 for x,y in B[:,:2]])
    cz=np.array([float(np.max(cpath(y+np.array([-4.,0,4,8]),f)[:,2])) for y,f in zip(B[:,1],fr)]); gr_=np.maximum(gr_,cz+3.4*np.exp(-((B[:,0]-path(B[:,1]))/3.6)**4)-9*(1-sa(16,54,fr))) # never fly through the cable
    for _ in range(30): B[:,2]+=G(np.maximum(0,gr_-B[:,2]))*1.6
    B[:,5]+=0; B=A*(1-k[:,None])+B*k[:,None]; return {int(f):(b,r_) for f,b,r_ in zip(fr,B,raw)}
SP=smooth_path()
def camf(f): b,r_=SP[int(f)]; return look(b[:3],b[3:],r_[2],*r_[3:])
for m_ in bpy.data.materials:
    if m_.node_tree:
        nt=m_.node_tree
        for nn in list(nt.nodes):
            if nn.type=="EMISSION":
                ge=nt.nodes.new("ShaderNodeNewGeometry"); sp=nt.nodes.new("ShaderNodeSeparateXYZ"); mr_=nt.nodes.new("ShaderNodeMapRange"); mr_.inputs[1].default_value=Y1-4; mr_.inputs[2].default_value=Y1+34; mx_=nt.nodes.new("ShaderNodeMix"); mx_.data_type="RGBA"
                cols=[s_ for s_ in mx_.inputs if s_.type=="RGBA"]; cols[0].default_value=(.75,.32,.16,1); cols[1].default_value=(.02,.05,.11,1); nt.links.new(ge.outputs["Position"],sp.inputs[0]); nt.links.new(sp.outputs["Y"],mr_.inputs[0]); nt.links.new(mr_.outputs[0],mx_.inputs[0]); nt.links.new([s_ for s_ in mx_.outputs if s_.type=="RGBA"][0],nn.inputs[0])
# the desert follows us in: drifted sand thinning out over the glass, and low sun through the slot
xs2=np.linspace(-12.5,12.5,90); ys2=np.linspace(Y1-12,Y1+52,200); X2,Y2=np.meshgrid(xs2,ys2); k2=(Y2-Y1+12)/64; Z2=.75*(1-k2)**1.6*(1+.35*np.sin(X2*.5+Y2*.11)+.18*np.sin(X2*1.1-Y2*.23))-.10-.14*k2+.03*np.sin(Y2*2.1+np.sin(X2)); n2,m2=X2.shape; i2,j2=np.meshgrid(np.arange(n2-1),np.arange(m2-1),indexing="ij"); a2=i2*m2+j2; mesh("drift",np.stack([X2,Y2,Z2],-1).reshape(-1,3),np.stack([a2,a2+1,a2+m2+1,a2+m2],-1).reshape(-1,4),SAND)
area((-9,Y1+3,20),(9,Y1+80,0),14,3000,(1,.60,.34),20)
camkeys(camf,N)
if os.environ.get('IRCAM'): camkeys(lambda f:look((2,985,1.0),(10,1012,8.5),(0,0,1),17,24,.001),N)
def step(f):
    y=win(f); dy=heady(f+1)-heady(f); y1=y+dy; p0,s0=mk(f,y); p1,s1=mk(f+1,y1); up=np.array([0,0,1.]); v0,q=jacket(p0,s0,R,up); v1,_=jacket(p1,s1,R,up); cab.set(v0,v1,q,f)
    def cp(p,s): # blunt steel collar with bare copper showing
        l=np.array([-2.4,-2.38,-2.2,-.12,0,0,-.1]); r=np.array([.72,.84,.88,.88,.82,.70,.66]); c=np.stack([np.interp(l,s,p[:,i]) for i in range(3)],1); t=p[-1]-p[-4]; t/=np.linalg.norm(t); c=p[-1]+l[:,None]*t; a=np.cross(t,up); a/=np.linalg.norm(a); b=np.cross(a,t); return tubes(c,np.tile(a,(7,1)),np.tile(b,(7,1)),r,48),tubes(np.array([p[-1]-.12*t+(.52*math.cos(k)*a+.52*math.sin(k)*b)*(k>0)+e*t for k in np.linspace(0,2*np.pi,9)[0:] for e in(-.6,0,.001)]),np.tile(a,(27,1)),np.tile(b,(27,1)),np.array([.20,.20,.0]*9),14)
    a0,b0=cp(p0,s0); a1,b1=cp(p1,s1); cap.set(a0,a1,quads(7,48),f); fq=np.concatenate([quads(3,14)+k*42 for k in range(9)]); core.set(b0,b1,fq,f)
    BACK.hide_render=cy_(f)<575
    if f>=262:
        def av(f): u=np.linspace(0,math.pi*max(.004,ss(262,288,f)),120); p=np.stack([cc[0]+12*np.cos(u),cc[1]+12*np.sin(u),np.full(120,.08)],1); _,a_,b_=basis(p,np.array([0,0,1.])); return tubes(p,a_,b_,np.full(120,.06),6)
        ARC.set(av(f),av(f+1),quads(120,6),f)
    ins=ss(545,612,cy_(f)); fog(.0034*(1-ins)+.0011*ins);  h=heady(f); k=ss(596,640,cy_(f)); sky([(p,tuple(a*(1-k)+b*k for a,b in zip(c,(.003,.008,.018)))) for p,c in SK])
    for y_,e in SE: e.default_value=26*ss(-6,10,h-y_)
    LS.default_value=5*ss(9.7,10.2,T(f))
run(N,step)
