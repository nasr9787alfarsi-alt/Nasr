# THE HERO MOMENT, 7 s: sleeve releases > strands bloom > cable reels itself into an upright copper ring > ring opens into a tunnel > snaps flat
N=168; FL=0.; sig=(P["R_out"]-P["R_in"])/P["turns"]; w0=sig*.47; ns=16; sr=w0*math.sin(math.pi/ns)/(1+math.sin(math.pi/ns)); cr0=w0-sr; TH=2*np.pi*P["turns"]
tt=np.linspace(0,TH,40001); rt=P["R_in"]+w0+(P["R_out"]-P["R_in"]-2*w0)*tt/TH; st=np.concatenate([[0],np.cumsum((rt[1:]+rt[:-1])/2*np.diff(tt))]); SL=st[-1]
s_=np.concatenate([np.arange(0,SL,.105),np.arange(SL,SL+30,.11),np.arange(SL+30,SL+150,.6)]); s_=s_-0; UP=np.array([0,-1.,0]); KS=6
def state(f):
    wind=pch([(0,0),(24,0),(40,.045),(62,.24),(84,.68),(98,.95),(106,1),(170,1)],f); g={}
    g["sf"]=wind*SL; g["tilt"]=ss(110,140,f)*math.pi/2; snap=ss(137,143,f); wob=math.exp(-max(0,f-143)/4)*math.cos((f-143)*1.15)*.10*(f>=143); g["A"]=ss(100,124,f)*(1-snap)-wob*.6
    g["zc"]=pch([(0,17.5),(104,17.5),(128,15),(143,5),(152,w0+.35),(170,w0+.35)],f); g["spin"]=pch([(0,0),(106,0),(120,1.2),(143,2.3),(156,2.45),(170,2.45)],f)
    g["F"]=ss(12,38,f)*(1-ss(92,105,f)); g["peel"]=16*ss(3,30,f); g["sink"]=ss(104,122,f); return g
def tailpath(rf,z0): # leaves the ring at its lowest point, eases to the floor, runs off into the dark
    u=np.linspace(0,1,300)[:,None]; p0=np.array([0,0,z0-rf]); p1=np.array([30,7,.62]); m0=np.array([34,0,1.2]); m1=np.array([24,14,0.]); h=(2*u**3-3*u*u+1)*p0+(u**3-2*u*u+u)*m0+(-2*u**3+3*u*u)*p1+(u**3-u*u)*m1; v=np.linspace(0,1,300)[1:,None]; e=p1+np.array([24,14,0.])/27.8*170*v+np.array([14,-6,0])*np.sin(v*5)*v; return np.concatenate([h,e])
def center(f):
    g=state(f); sf=g["sf"]; laid=s_<=sf+1e-6; th=np.interp(s_,st,tt); thf=np.interp(sf,st,tt); r=np.interp(th,tt,rt); u=th/TH; an=-np.pi/2-(thf-th)+g["spin"]; A=g["A"]; rr=r*(1+.42*A*u); ax=A*(u-.35)*34
    b=g["tilt"]; xl,yl=rr*np.cos(an),rr*np.sin(an); p=np.stack([xl,yl*math.sin(b)-ax*math.cos(b),g["zc"]+yl*math.cos(b)+ax*math.sin(b)],1); upv=np.tile([0,-math.cos(b),math.sin(b)],(len(s_),1))
    G=tailpath(np.interp(thf,tt,rt),g["zc"] if f<106 else 17.5); gl=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=1))]); l=s_-sf; T=~laid; q=np.stack([np.interp(l[T],gl,G[:,i]) for i in range(3)],1); q[:,2]-=g["sink"]*16+300*ss(121,126,f); q[:,0]+=g["sink"]*26; p[T]=q; upv[T]=[0,-1,0]
    bump=np.where(T,np.sin(np.pi*np.clip((l-.6)/16,0,1))**2,0); cr=cr0*(1+g["F"]*15*bump); return p,upv,cr,l,g
def strands(f):
    p,up,cr,l,g=center(f); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; a=np.cross(t,up); a/=np.linalg.norm(a,axis=1)[:,None]+1e-9; b=np.cross(a,t); ph=2*np.pi*s_/11; ph=np.where(l>0,ph-0,ph); k=1+.9*(cr/cr0-1)/10; k=np.where((g['sink']>0)&(l>-.16)&(l<.4),1e-4,k)
    # open the lay where the strands bloom, so they read as arcs rather than springs
    tw=np.ones_like(s_)*2*np.pi/11; tw=tw/(1+g["F"]*1.2*np.where(l>0,np.sin(np.pi*np.clip((l-.6)/16,0,1)),0)); ph=np.concatenate([[0],np.cumsum((tw[1:]+tw[:-1])/2*np.diff(s_))])
    return np.concatenate([tubes(p+(np.cos(ph+2*np.pi*i/ns)*cr)[:,None]*a+(np.sin(ph+2*np.pi*i/ns)*cr)[:,None]*b,a,b,sr*1.06*k,KS) for i in range(ns)])
FQ=quads(len(s_),KS,ns)
jl=np.concatenate([np.arange(0,34,.11),np.arange(34,150,.5)])
def sleeve(f):
    g=state(f); thf=np.interp(g["sf"],st,tt); G=tailpath(np.interp(thf,tt,rt),17.5); gl=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=1))]); l=jl+g["peel"]; q=np.stack([np.interp(l,gl,G[:,i]) for i in range(3)],1); q[:,2]-=g["sink"]*16+300*ss(121,126,f); q[:,0]+=g["sink"]*26; fl=1+.55*g["F"]*np.exp(-jl/1.3); return *jacket(q,jl+g["sf"],.56,UP,fl),q
cop=Live("strands",CU); jac=Live("sleeve",RUB); col=Live("collar",STEEL)
sky([(0,(.001,.003,.008)),(.47,(.003,.008,.02)),(.5,(.012,.03,.065)),(.56,(.006,.016,.04)),(1,(.004,.010,.024))]); fogcol((.01,.03,.07)); fog(.0012)
box((0,0,-.5),(900,900,1),GLASS,0)
lathe([(P["R_out"]+1.1,.02),(P["R_out"]+1.1,.10),(P["R_out"]+1.5,.10),(P["R_out"]+1.5,.02)],STEEL)
LT=mat("line",(.75,.9,1),0,.5,em=5,emc=(.70,.88,1),fog=False); LG=mat("lineg",(.4,1,.3),0,.5,em=0,emc=(.36,1,.20),fog=False)
def arc(a0,a1,m,r=P["R_out"]+1.9): q=np.linspace(a0,a1,140); p=np.stack([r*np.cos(q),r*np.sin(q),np.full_like(q,.10)],1); _,a,b=basis(p,np.array([0,0,1.])); mesh("arc",tubes(p,a,b,np.full(140,.055),6),quads(140,6),m)
PRE=41 if os.environ.get("PRE") else 0 # 41 extra frames before the take: cable draws back from the car while the sensor's arc draws itself
if PRE: ARC=Live("arc",LT)
else: arc(math.pi*.02,math.pi*.98,LT)
def arcv(F): q=np.linspace(math.pi*.98,math.pi*(.98-.96*max(.004,ss(-39,-14,F))),140); p=np.stack([(P["R_out"]+1.9)*np.cos(q),(P["R_out"]+1.9)*np.sin(q),np.full_like(q,.10)],1); _,a,b=basis(p,np.array([0,0,1.])); return tubes(p,a,b,np.full(140,.055),6)
def back(F): return np.array([1.0,8.5,1.8])*(1-ss(-52,-16,F))
car(Matrix.Translation((6,78,0))); nboxes([((6,50.5,11),(118,.12,.16))],LT)
area((-34,34,40),(0,0,14),18,30000,(.70,.84,1),5); area((44,-14,34),(0,0,12),3,30000,(1,.72,.48),40); area((-34,-34,22),(0,0,12),2.4,15000,(.62,.80,1),44); area((0,96,60),(0,78,40),130,42000,(.6,.78,1),8); area((-30,-6,52),(0,0,0),3.5,15000,(1,.90,.80),70)
def camf(f):
    P0=[pch([(0,a),(22,b),(60,c),(100,d),(112,e)],f) for a,b,c,d,e in((-5.5,-8.5,-16,-3,0),(-11,-17,-39,-47,-46),(15.5,14.5,9,13,16.5))]; T0=[pch([(0,a),(22,b),(60,c),(100,d),(112,e)],f) for a,b,c,d,e in((3.2,4.5,5,1.2,0),(0,0,0,0,0),(12.8,12.8,13.5,15.5,16.5))]
    g=state(f); b=g["tilt"]; ax=np.array([0,-math.cos(b),math.sin(b)]); y=np.array([0,math.sin(b),math.cos(b)]); d=pch([(100,47),(124,21),(136,17),(143,24),(154,44),(168,49)],f); c=np.array([0,0,g["zc"]]); off=y*pch([(100,0),(143,0),(168,-13)],f); P1=c+ax*d+off; T1=c-ax*10*(1-ss(136,150,f)); w=ss(100,113,f); p=np.array(P0)*(1-w)+P1*w; t=np.array(T0)*(1-w)+T1*w; lens=pch([(0,30),(30,27),(70,30),(104,32),(124,19),(138,18),(152,34),(168,36)],f)
    tip=np.linalg.norm(p-np.array([0,0,12.6])); fo=tip*(1-w)+w*pch([(100,47),(124,22),(138,24),(150,43),(168,50)],f); u=np.array([0,0,1.])*(1-ss(108,116,f))+y*ss(108,116,f); return look(p,t,u,lens,max(4,fo),.0045)
def camp(f): # arrives at rest exactly where the take begins
    F=f-PRE; M_,l,fo,k=camf(max(F,0)); e=(min(F,0)/41)**2; M_=M_.copy(); M_.translation+=Vector((-1.6*e,-3.4*e,1.5*e)); return M_,l,fo+3*e,k
if PRE: N=PRE
camkeys(camp,N)
def step(f):
    F=f-PRE; o0,o1=back(F),back(F+1)
    if PRE: ARC.set(arcv(F),arcv(F+1),quads(140,6),f)
    cop.set(strands(max(F,0))+o0,strands(max(F+1,0))+o1,FQ,f); v0,q0,p0=sleeve(max(F,0)); v1,_,p1=sleeve(max(F+1,0)); v0=v0+o0; v1=v1+o1; p0=p0+o0; p1=p1+o1; jac.set(v0,v1,q0,f)
    def c(p): p=p[:14]; _,a,b=basis(p,UP); return tubes(p,a,b,np.interp(np.arange(14),[0,1,11,13],[.45,.70,.70,.60]),40)
    col.set(c(p0),c(p1),quads(14,40),f)
run(N,step)
