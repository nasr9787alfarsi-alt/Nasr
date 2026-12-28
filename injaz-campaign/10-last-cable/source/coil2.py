# revised setting for coil.py: every keyframe of the cable, strands, coil and camera is the original; only time is tightened and the ring now lands inside the charging platform
exec(open(__file__.replace('film.py','rev_common.py')).read())
path=lambda y:np.asarray(y,float)*0
# THE HERO MOMENT, 7 s: sleeve releases > strands bloom > cable reels itself into an upright copper ring > ring opens into a tunnel > snaps flat
N=NF=int(os.environ.get('NF','96')); FL=0.; Z0=-.9; FM=lambda f:pch([(-2,1),(0,3),(20,36),(60,101),(74,137),(83,152),(NF,169),(NF+2,169)],f) # film frame to original frame
sig=(P["R_out"]-P["R_in"])/P["turns"]; w0=sig*.47; ns=16; sr=w0*math.sin(math.pi/ns)/(1+math.sin(math.pi/ns)); cr0=w0-sr; TH=2*np.pi*P["turns"]
tt=np.linspace(0,TH,40001); rt=P["R_in"]+w0+(P["R_out"]-P["R_in"]-2*w0)*tt/TH; st=np.concatenate([[0],np.cumsum((rt[1:]+rt[:-1])/2*np.diff(tt))]); SL=st[-1]
s_=np.concatenate([np.arange(0,SL,.105),np.arange(SL,SL+30,.11),np.arange(SL+30,SL+150,.6)]); s_=s_-0; UP=np.array([0,-1.,0]); KS=6
def state(f):
    wind=pch([(0,0),(24,0),(40,.045),(62,.24),(84,.68),(98,.95),(106,1),(170,1)],f); g={}
    g["sf"]=wind*SL; g["tilt"]=ss(110,140,f)*math.pi/2; snap=ss(137,143,f); wob=math.exp(-max(0,f-143)/4)*math.cos((f-143)*1.15)*.10*(f>=143); g["A"]=ss(100,124,f)*(1-snap)-wob*.6
    g["zc"]=pch([(0,17.5),(104,17.5),(128,15),(143,5),(152,w0-.42),(170,w0-.42)],f); g["spin"]=pch([(0,0),(106,0),(120,1.2),(143,2.3),(156,2.45),(170,2.45)],f)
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
GLW=mat("threads",(.02,.02,.02),0,.5,em=1.6,emc=(1,.62,.26),fog=False); fil=Live("fil",GLW); cop=Live("strands",CU); jac=Live("sleeve",RUB); col=Live("collar",STEEL)
# the platform from the chase, at this scene's scale; the coil falls into its open recess
o1=set(bpy.data.objects); RW=mat("ringw",(.02,.03,.03),0,.5,em=3.2,emc=(.8,.9,1),fog=False); ct=platform_open(RW)
e,we,_=rigcar(); e.location=(190,0,0); bpy.context.view_layer.update(); K1=Matrix.Rotation(math.pi/2,4,"Z"); group(K1,o1); o1=set(bpy.data.objects); campus_near(); group(Matrix.Translation((0,-857,-.25)),o1); cutpaving(ct)
bpy.context.view_layer.update(); KK=Matrix.Scale(1/CS,4)
for o in [o for o in bpy.data.objects if o.type!="LIGHT" and o.name not in("strands","sleeve","collar","fil") and not o.parent and o.type!="CAMERA"]: o.matrix_world=KK@o.matrix_world
[setattr([n for n in m.node_tree.nodes if n.type=="MATH" and n.operation=="MULTIPLY" and not n.inputs[1].is_linked][0].inputs[1],"default_value",-.00045*CS) for m in CAMP]
sun((-.72,-.55,.46),4.2,(1,.78,.56),.02); area((-34,34,40),(0,0,14),18,26000,(.70,.84,1),5); area((44,-14,34),(0,0,12),5,24000,(1,.72,.48),40); area((-34,-34,22),(0,0,12),5,12000,(.62,.80,1),44); area((-30,-6,52),(0,0,0),6,15000,(1,.90,.80),70)
def camf(f_):
    f=FM(f_)
    P0=[pch([(0,a),(22,b),(60,c),(100,d),(112,e)],f) for a,b,c,d,e in((-5.5,-8.5,-16,-3,0),(-11,-17,-39,-47,-46),(15.5,14.5,9,13,16.5))]; T0=[pch([(0,a),(22,b),(60,c),(100,d),(112,e)],f) for a,b,c,d,e in((3.2,4.5,5,1.2,0),(0,0,0,0,0),(12.8,12.8,13.5,15.5,16.5))]
    g=state(f); b=g["tilt"]; ax=np.array([0,-math.cos(b),math.sin(b)]); y=np.array([0,math.sin(b),math.cos(b)]); d=pch([(100,47),(124,21),(136,17),(143,24),(154,44),(168,49)],f); c=np.array([0,0,g["zc"]]); off=y*pch([(100,0),(143,0),(168,-13)],f); P1=c+ax*d+off; T1=c-ax*10*(1-ss(136,150,f)); w=ss(100,113,f); p=np.array(P0)*(1-w)+P1*w; t=np.array(T0)*(1-w)+T1*w; lens=pch([(0,30),(30,27),(70,30),(104,32),(124,19),(138,18),(152,34),(168,36)],f)
    tip=np.linalg.norm(p-np.array([0,0,12.6])); fo=tip*(1-w)+w*pch([(100,47),(124,22),(138,24),(150,43),(168,50)],f); u=np.array([0,0,1.])*(1-ss(108,116,f))+y*ss(108,116,f); return look(p,t,u,lens,max(4,fo),.0045)
camkeys(camf,N)
def step(f):
    a,b=FM(f),FM(f+1); cop.set(strands(a),strands(b),FQ,f); v0,q0,p0=sleeve(a); v1,_,p1=sleeve(b); jac.set(v0,v1,q0,f)
    def thr(p,f): _,a_,b_=basis(p,UP); s=jl+state(f)["sf"]; return np.concatenate([tubes(p+(np.cos(q_+s*.45)*.575)[:,None]*a_+(np.sin(q_+s*.45)*.575)[:,None]*b_,a_,b_,np.full(len(p),.024),5) for q_ in np.arange(4)*np.pi/2])
    fil.set(thr(p0,a),thr(p1,b),quads(len(jl),5,4),f)
    def c(p): p=p[:14]; _,a,b=basis(p,UP); return tubes(p,a,b,np.interp(np.arange(14),[0,1,11,13],[.45,.70,.70,.60]),40)
    col.set(c(p0),c(p1),quads(14,40),f)
S.render.motion_blur_shutter=.28; run(N,step)
