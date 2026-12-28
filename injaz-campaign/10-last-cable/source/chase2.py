# THE CHASE, revised. Same cable, same flight and lens as chase.py; the desert is now a campus, the hall holds batteries that fill, and the cable ends in the platform, never at the car.
exec(open(__file__.replace('film.py','rev_common.py')).read())
NOUT=int(os.environ.get('NF','188')); N=NF=NOUT; g_=np.random.default_rng(5); W=[(g_.uniform(-.5,.5),g_.uniform(0,6)) for _ in range(7)]
def nz(x,y,n=7,k=1.):
    o=0
    for i in range(n): a,p=W[i]; fr=.035*1.75**i*k; o=o+np.sin((x*np.cos(a)+y*np.sin(a))*fr+p+.9*np.sin(y*fr*.6+i))/1.9**i
    return o
Y1=460.; DY=-160
def path(y): y=np.asarray(y,float); return (3.2*np.sin(y*.045+.35)*np.clip(y/30,.2,1)*(1-.8*sa(70,190,y))+16*np.sin(y*.0145)*np.clip(y/200,0,1))*(1-sa(330,450,y))
def ground(x,y): return np.zeros(np.broadcast(np.asarray(x,float),np.asarray(y,float)).shape)
R=.70
def Tn(f): return pch([(-60,.2),(0,1.0),(18,1.9),(69,4.9),(124,7.5),(151,8.28),(211,8.7)],f) # film frame to flight time: skips part of the straight, slows down in the battery hall
def T(f): t=Tn(f); return t+1.15*ss(3.3,3.95,t) # clock used by the original camera moves
def heady(f): return pch([(-1,190),(0,200),(2.2,290),(3.6,375),(4.85,464),(6.05,615),(7.15,745),(7.75,812),(8.15,830),(9.5,831)],Tn(f))
def rear(f): return pch([(7.7,0),(8.05,.12),(8.3,.2),(9,.2)],Tn(f)) # the cable lifts its head at the platform's edge, exactly where the original transformation begins
ALIVE=lambda y,f: .55*np.sin(y*.05-T(f)*7)*sa(20,120,y)*(1-sa(700,790,y))
def cpath(y,f): z=ground(path(y),y)+R*.8; z=z*(1-sa(440,452,y))+R*sa(440,452,y); return np.stack([path(y)+ALIVE(y,f),y,z+rear(f)*11.5*sa(784,830,y)],1)
PV=mat("pv",(.004,.012,.05),.2,.08,coat=1); FRM=mat("frame",(.5,.5,.52),1,.3); A=[];B=[];D=[]
for y in np.arange(70,410,34):
    for sd in(-1,1):
        for k in range(4):
            x=float(path(y))+(sd*(34+k*47) if sd>0 else -(78+k*47)); z=float(ground(np.array(x),np.array(y)))+11; A.append(((x,y,z),(43,21,.5))); D+=[((x+q,y,z-9),(.7,.7,18)) for q in(-14,14)]
            B+=[((x,y,z),(.22,21,.12),(-21.5+q*43/12,0,.3)) for q in range(13)]+[((x,y,z),(43,.22,.12),(0,-10.5+q*7,.3)) for q in range(4)]
nboxes(A,PV,math.radians(30)); nboxes(B,FRM,math.radians(30)); nboxes(D,FRM)
# storage hall: closed monolith, entered through a slot
o0=set(bpy.data.objects); WALL=mat("wall",(.62,.64,.66),0,.42,bump=.4); GWL=mat("gwl",(.03,.07,.11),.5,.05,coat=1); FIN=mat("fin",(.55,.58,.61),.9,.3); PVF=mat("pvf",(.012,.03,.085),.4,.15,coat=1); PANELW=mat("panelw",(.16,.18,.21),0,.5)
nboxes([((0,602,-.5),(26,2*142+16,1))],GLASS); q=[]
for sd in(-1,1): q+=[((sd*47,602,40),(4,290,84))]
nboxes(q+[((0,602,64),(100,290,4))],PANELW); nboxes([((sd*60,602,44),(24,300,88)) for sd in(-1,1)]+[((0,602,90),(144,300,6))],WALL)
def front(y,s_): # glass front with solar spandrels and a tall white portal, so the entrance is easy to find
    nboxes([((sd*(14+42),y,30),(84,6,60)) for sd in(-1,1)]+[((0,y,72),(196,6,30))],GWL); nboxes([((x,y+s_*3.6,43),(1.0,1.6,88)) for x in np.arange(-98,99,14) if abs(x)>13],FIN); nboxes([((x,y+s_*3.9,62),(12.4,.5,13)) for x in np.arange(-91,92,14)]+[((x,y+s_*3.9,79),(12.4,.5,13)) for x in np.arange(-91,92,14)],PVF)
    nboxes([((sd*15,y+s_*5,22),(3.4,14,46)) for sd in(-1,1)]+[((0,y+s_*5,46.5),(33.4,14,3.4))],WALL); nboxes([((0,y,89),(212,22,4))],WALL)
front(Y1-2,-1); front(748,1)
for y in np.arange(480,745,22): nboxes([((0,y,60),(66,4,5))]+[((sd*31,y,31),(5,4,62)) for sd in(-1,1)],PANELW)
CAB=mat("cab",(.10,.115,.14),.55,.36,coat=.3); FACE=mat("face",(.018,.022,.03),0,.12,coat=1); BW=17.; cy=np.arange(486,742,BW+4)
nboxes([((sd*20.5,y,13),(12,BW,26)) for y in cy for sd in(-1,1)]+[((sd*20.5,y,27.2),(6,6,2.6)) for y in cy for sd in(-1,1)],CAB); nboxes([((sd*14.45,y,13),(.3,BW-2.6,23)) for y in cy for sd in(-1,1)],FACE)
LV=mat("level",(.02,.05,.03),0,.4,em=0,emc=(.34,1,.22),fog=False) # each battery fills from the bottom once the cable has passed it: one rule, no other effect
def lvl():
    N_=LV.node_tree.nodes; LV.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(.30,1,.18,1); K=LV.node_tree.links.new; g=N_.new("ShaderNodeNewGeometry"); sp=N_.new("ShaderNodeSeparateXYZ"); K(g.outputs["Position"],sp.inputs[0]); hv=N_.new("ShaderNodeValue"); m=lambda k,a,b:(lambda q:([K(z,q.inputs[i]) if not isinstance(z,(int,float)) else setattr(q.inputs[i],"default_value",z) for i,z in enumerate((a,b))],setattr(q,"operation",k),q.outputs[0])[2])(N_.new("ShaderNodeMath"))
    lev=m("MULTIPLY",m("SUBTRACT",hv.outputs[0],m("ADD",m("MULTIPLY",m("FLOOR",m("DIVIDE",m("SUBTRACT",sp.outputs["Y"],475.5),21.),0.),21.),486.)),.55); on=m("GREATER_THAN",lev,m("SUBTRACT",sp.outputs["Z"],2.0)); K(m("MULTIPLY",on,1.25),N_["Principled BSDF"].inputs["Emission Strength"]); return hv.outputs[0]
HV=lvl(); nboxes([((sd*14.2,y,4.4+k*4.3),(.3,BW-5.5,2.9)) for y in cy for sd in(-1,1) for k in range(5)],LV)
for f in range(-1,N+2): key(HV,f,heady(f)+26)
LT=mat("line",(.75,.9,1),0,.5,em=0,emc=(.70,.88,1),fog=False); LS=LT.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
o1=set(bpy.data.objects); RW=mat("ringw",(.02,.03,.03),0,.5,em=4,emc=(.8,.9,1),fog=False); ct=platform_open(RW); e,we,_=rigcar(); e.location=(200,0,0); bpy.context.view_layer.update(); PC=(0,857,.25); group(Matrix.Translation(PC)@Matrix.Rotation(math.pi/2,4,"Z"),o1)
o1=set(bpy.data.objects); campus_near(); cutpaving(ct)
sun((-.72,-.55,.46),4.6,(1,.78,.56),.02); area((-160,840,110),(0,880,10),90,90000,(.8,.89,1),60)
for y in range(520,740,44): area((0,y,57),(0,y,0),16,26000,(.80,.88,1),40)
for sd in(-1,1): area((sd*9,602,30),(sd*22,602,10),250,30000,(.85,.92,1),6)
cab=Live("cable",mat('braid',(.030,.034,.042),.1,.30,coat=.4)); GLW=flow('energy',(1,.66,.28),'Y',30,.5,3.2,0,.2); fil=Live('fil',GLW); cap=Live("cap",STEEL); core=Live("core",CU); NP=900
def win(f): y0=cy_(f)-7; h=heady(f); u=np.linspace(0,1,NP); return y0+(h-y0)*(u if h-y0<45 else (.45*u+.55*u**3.2) if h-y0<140 else (.22*u+.78*u**3.4))
def cy_(f): return pch([(-1,96.5),(0,96.8),(1.3,101.5),(2.2,117),(3.2,190),(3.6,245),(4.85,435),(6.05,588),(7.15,715),(7.75,762),(8.15,783),(9.5,792)],Tn(f))
def mk(f,y): p=cpath(y,f); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]); return p,s-s[-1]
def rawcam(f):
    t=T(f); y=cy_(f); xo=pch([(0,-1.0),(1.2,-1.25),(2.2,-2.6),(3.4,4.2),(4.7,-3.0),(6,2.4),(7.3,-3.4),(8.5,-4.5),(9.5,-9),(10.5,-11)],t); zo=pch([(0,1.05),(1.2,1.35),(2.2,2.8),(3.4,3.0),(4.7,3.4),(6,2.6),(7.3,2.6),(8.6,3.4),(9.6,6.2),(10.5,7.2)],t)
    b=cpath(np.array([y]),f)[0]; gx=b[0]+xo; gz=float(np.max(ground(gx+np.array([-2.,0,2]),y+np.array([0.,4,9]))))*(y<440); z=max(b[2]+zo,gz+(.55 if t<1.6 else 1.6)); la=pch([(0,1.5),(1.2,2.1),(2.4,26),(6,24),(8.4,30),(9.6,30),(10.5,28)],t); q=cpath(np.array([y+la]),f)[0]
    tx,tz=q[0]*1.,q[2]+pch([(0,-.1),(1.2,.0),(2.4,3),(6,2.4),(8.4,2.5),(9.6,2.5),(10.5,2)],t); d_=ss(10.2,12.8,t); gx+=2.2*d_; z-=1.0*d_; tz-=1.6*d_; w=ss(9,10,t); tx=tx*(1-w)+2.5*w; roll=.055*math.sin(t*2.1)*ss(2,3,t)*(1-ss(8.4,9.4,t)); lens=pch([(0,42),(1.1,38),(2.4,20),(3,17),(6,16),(8.4,19),(10.5,25)],t)
    return (gx,y,z),(tx,q[1],tz),(math.sin(roll),0,math.cos(roll)),lens,pch([(0,1.25),(1.2,1.9),(2.6,14),(8.4,20),(9.6,28),(10.5,30)],t),pch([(0,.012),(1.4,.006),(2.6,.0015),(8.4,.002),(10.5,.004)],t)
def smooth_path(sig=9): # a heavy camera head: it floats over the dunes instead of copying them
    F0,F1=-40,N+40; raw=[rawcam(f) for f in range(F0,F1)]; A=np.array([[*r_[0],*r_[1]] for r_ in raw]); w=np.exp(-.5*(np.arange(-4*sig,4*sig+1)/sig)**2); w/=w.sum(); G=lambda a:np.convolve(np.pad(a,4*sig,mode="edge"),w,"valid"); fr=np.arange(F0,F1); k=sa(8,28,fr)*(1-sa(NOUT-14,NOUT+8,fr)); B=A.copy()
    for c in(2,5): B[:,c]=G(A[:,c])
    B[:,4]=A[:,1]+G(A[:,4]-A[:,1]); B[:,0]=path(A[:,1])+G(A[:,0]-path(A[:,1])); B[:,3]=path(B[:,4])+G(A[:,3]-path(A[:,4])) # smooth the hand, never the pursuit
    gr_=np.array([float(np.max(ground(x+np.array([-2.,0,2]),y+np.array([0.,5,10]))))*(y<440)+1.0 for x,y in B[:,:2]])
    cz=np.array([float(np.max(cpath(y+np.array([-4.,0,4,8]),f)[:,2])) for y,f in zip(B[:,1],fr)]); gr_=np.maximum(gr_,cz+3.4*np.exp(-((B[:,0]-path(B[:,1]))/3.6)**4)-9*(1-sa(16,54,fr))) # never fly through the cable
    for _ in range(30): B[:,2]+=G(np.maximum(0,gr_-B[:,2]))*1.6
    B[:,5]+=0; B=A*(1-k[:,None])+B*k[:,None]; return {int(f):(b,r_) for f,b,r_ in zip(fr,B,raw)}
SP=smooth_path()
def camf(f): b,r_=SP[int(f)]; return look(b[:3],b[3:],r_[2],*r_[3:])
camkeys(camf,N)
def step(f):
    y=win(f); dy=heady(f+1)-heady(f); y1=y+dy; p0,s0=mk(f,y); p1,s1=mk(f+1,y1); up=np.array([0,0,1.]); v0,q=jacket(p0,s0,R,up); v1,_=jacket(p1,s1,R,up); cab.set(v0,v1,q,f)
    def cp(p,s): # blunt steel collar with bare copper showing
        l=np.array([-2.4,-2.38,-2.2,-.12,0,0,-.1]); r=np.array([.72,.84,.88,.88,.82,.70,.66]); c=np.stack([np.interp(l,s,p[:,i]) for i in range(3)],1); t=p[-1]-p[-4]; t/=np.linalg.norm(t); c=p[-1]+l[:,None]*t; a=np.cross(t,up); a/=np.linalg.norm(a); b=np.cross(a,t); return tubes(c,np.tile(a,(7,1)),np.tile(b,(7,1)),r,48),tubes(np.array([p[-1]-.12*t+(.52*math.cos(k)*a+.52*math.sin(k)*b)*(k>0)+e*t for k in np.linspace(0,2*np.pi,9)[0:] for e in(-.6,0,.001)]),np.tile(a,(27,1)),np.tile(b,(27,1)),np.array([.20,.20,.0]*9),14)
    a0,b0=cp(p0,s0); a1,b1=cp(p1,s1); cap.set(a0,a1,quads(7,48),f); fq=np.concatenate([quads(3,14)+k*42 for k in range(9)]); core.set(b0,b1,fq,f)
    # the energy inside the cable: thin threads of warm light woven into the sleeve, running forward
    def threads(p,s): _,a,b=basis(p,up); return np.concatenate([tubes(p+(np.cos(q_+s/(R*5)*np.pi/2.6)*R*1.0)[:,None]*a+(np.sin(q_+s/(R*5)*np.pi/2.6)*R*1.0)[:,None]*b,a,b,np.full(len(p),.036),5) for q_ in np.arange(4)*np.pi/2])
    fil.set(threads(p0,s0),threads(p1,s1),quads(len(p0),5,4),f)
run(N,step)
