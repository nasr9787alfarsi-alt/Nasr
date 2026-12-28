# storyboard stills. argv[7] = under | slit | contact | leave
K=sys.argv[7]; w0=(P["R_out"]-P["R_in"])/P["turns"]*.47; S.render.use_motion_blur=False
LT=mat("line",(.75,.9,1),0,.5,em=5,emc=(.70,.88,1),fog=False); LG=mat("lineg",(.4,1,.3),0,.5,em=4,emc=(.40,1,.22),fog=False)
def arc(a0,a1,m,r=11.9): q=np.linspace(a0,a1,200); p=np.stack([r*np.cos(q),r*np.sin(q),np.full_like(q,.10)],1); _,a,b=basis(p,np.array([0,0,1.])); mesh("arc",tubes(p,a,b,np.full(200,.055),6),quads(200,6),m)
sky([(0,(.001,.003,.008)),(.47,(.003,.008,.02)),(.5,(.012,.03,.065)),(.56,(.006,.016,.04)),(1,(.004,.010,.024))]); fog(0)
OY=-15 if K=="align" else 0
if K!="contact": box((0,0,-.5),(1200,1200,1),GLASS,0); coil(w0+.02,loc=(0,OY))
zr=w0+.02+1.25
def veil(n,size): # grains drift only inside the slit between the faces; density follows the computed axial field
    r=np.linspace(.3,10,400); B=np.abs(Bfield(r,np.full(400,.6))[1]); pr=B*r; pr/=pr.sum(); R=rng.choice(r,n,p=pr)+rng.normal(0,.03,n); a=np.round(rng.random(n)*130)/130*2*np.pi+rng.normal(0,.004,n); z=w0*2+.05+rng.random(n)*(1.25-2*w0-.1); grains(np.stack([R*np.cos(a),R*np.sin(a),z],1),rng.uniform(.5,1.1,n)*size,GR,"veil")
if K in("under","slit","align"):
    zz=zr+(1.6 if K=="align" else 0); coil(zz,True); lathe([(0,.0),(10.6,.0),(11,.3),(11,1.3),(15,3.2),(15,6)],mat("pod",(.02,.022,.026),.4,.35),z=zz+w0+.05)
if K=="under": arc(0,2*math.pi,LG)
if K=="align": car(Matrix.Translation((14,8,2.4))); area((-26,-34,2.2),(0,0,3),16,5200,(.65,.82,1),2); area((24,-30,2),(0,0,3),14,3600,(1,.66,.4),2); area((0,34,6),(0,0,2),50,9000,(.5,.72,1),4); area((0,0,120),(14,0,40),150,60000,(.6,.78,1),8); m=look((-9,-43,3.0),(1.5,-3,3.6),(0,0,1),30,34,.004)
if K=="under":
    car(Matrix.Translation((14,0,1.2))); veil(5000,.03); area((-50,-60,3),(0,0,1),26,9000,(.65,.82,1),3); area((60,60,4),(0,0,1),40,12000,(1,.66,.4),4); area((0,0,95),(14,0,40),150,60000,(.6,.78,1),8); area((-14,-22,3.2),(0,0,1.2),3,900,(1,.8,.62),2)
    m=look((-9,-30,2.7),(1.2,0,2.0),(0,0,1),34,22,.004)
if K=="slit":
    veil(15000,.0068); area((-14,16,.8),(0,0,.8),5,2600,(.6,.8,1),1.2); area((9,-16,1.0),(0,0,.8),3,900,(1,.66,.4),1); area((0,30,2),(0,0,.8),30,3000,(.55,.75,1),2)
    m=look((-2.2,-11.6,.98),(0,0,.80),(0,0,1),30,3.2,.004)
if K=="contact": # relay contacts, macro: two conditions arrive, the gap closes
    SV=mat("silver",(.86,.84,.80),1,.16,bump=6)
    for s,y in((-1,0),(1,0)): lathe([(0,s*-.02),(1.2,s*.05),(2.0,s*.25),(2.4,s*.62),(2.5,s*1.0),(2.5,s*1.9)],SV,z=s*.10+0); box((s*0+5*s*0,3.2,s*2.35),(4.2,12,.7),CU,.12)
    box((0,0,-5.2),(200,200,1),GLASS,0)
    for z,mt in((-3.1,LG),(3.1,LT)): nboxes([((0,9.3,z*.94),(.10,12,.04))],mt)
    area((-9,-6,5),(0,0,0),4,700,(.65,.82,1),9); area((9,-3,-1),(0,0,0),3,420,(1,.66,.4),8); area((0,14,0),(0,0,0),12,900,(.4,.65,1),.8)
    m=look((-4.6,-8.8,1.5),(.2,0,.0),(0,0,1),40,9.2,.012)
if K=="leave":
    arc(0,2*math.pi,LG); car(Matrix.Translation((66,96,0))@Matrix.Rotation(math.radians(28),4,"Z")); area((-34,34,30),(0,0,0),24,16000,(.7,.84,1),6); area((60,170,90),(60,96,30),120,90000,(.6,.78,1),8); area((-50,60,30),(40,90,20),20,26000,(1,.66,.42),50)
    m=look((-16,-52,21),(13,18,8),(0,0,1),24,56,.003)
co.matrix_world=m[0]; cam.lens=m[1]; cam.dof.focus_distance=m[2]; cam.dof.aperture_fstop=m[1]/1000/(2*m[3]*m[2]); go(OUT)
