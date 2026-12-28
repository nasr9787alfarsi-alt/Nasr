import bpy
import re,sys,math,numpy as np
src=open(sys.argv[1]+'/film.py').read(); ch=open(sys.argv[1]+'/chase.py').read()
from mathutils import Matrix,Vector
ns={}; exec("import math,numpy as np\nfrom mathutils import Matrix,Vector\n"+src[src.index("def ss("):src.index("RUB=")]+src[src.index("def look("):src.index("def camkeys")],ns)
i=ch.index("camkeys(camf,N)"); g="\n".join(l for l in ch.split("\n") if l.startswith(("N=","    ","def nz","Y1","def ground","def path","R=","def T","def heady","def rear","ALIVE","def cpath","def cy_")) )
for nm in("def nz","def dune","def path","def ground","def T(","def heady","def rear","def cpath","def cy_","def rawcam","def smooth_path"):
    a=ch.index(nm); b=re.search(r"\n(?=\S)",ch[a:]).start()+a; exec(ch[a:b],ns) if nm!="def cpath" else (exec(ch[ch.index("ALIVE="):ch.index("\n",ch.index("ALIVE="))],ns),exec(ch[a:b],ns))
    if nm=="def nz": exec(ch.split("\n")[1],ns); ns["Y1"]=620.; ns["R"]=.70
ns["N"]=306; ns["SP"]=ns["smooth_path"](); exec("def camf(f): b,r_=SP[int(f)]; return look(b[:3],b[3:],r_[2],*r_[3:])",ns)
M=[ns["camf"](f) for f in range(0,304)]; p=np.array([m[0].translation[:] for m in M]); d=np.array([(m[0].to_3x3()@Vector((0,0,-1)))[:] for m in M]); lens=np.array([m[1] for m in M])
v=np.linalg.norm(np.diff(p,axis=0),axis=1); acc=np.linalg.norm(np.diff(p,2,axis=0),axis=1); rot=np.degrees(np.arccos(np.clip((d[1:]*d[:-1]).sum(1),-1,1))); ra=np.abs(np.diff(rot))
fov=2*np.degrees(np.arctan(18/lens[1:])); print("speed peak",v.max().round(2),"at",v.argmax()); print("turn/frame peak deg",rot.max().round(2),"at",rot.argmax()," % of view height",(rot/fov*100).max().round(1)); print("turn-rate jumps >0.5deg/frame^2:",[(i,round(float(ra[i]),2)) for i in np.where(ra>.5)[0]]); vv=np.diff(p[:,2]); print("vertical bob peak",np.abs(np.diff(vv)).max().round(3),"at",np.abs(np.diff(vv)).argmax(), "transition 134-170 turn max",rot[134:170].max().round(2),"vert acc",np.abs(np.diff(vv))[134:170].max().round(3)); print("frames with vertical acc>.12",np.where(np.abs(np.diff(vv))>.12)[0].tolist())

gap=[p[f][2]-float(ns["ground"](p[f][0],p[f][1])) for f in range(0,140) if p[f][1]<600]; print("lowest clearance above sand",round(min(gap),2),"highest",round(max(gap),2)); print("max height above cable",max(p[f][2]-ns["cpath"](np.array([p[f][1]]),f)[0][2] for f in range(30,200)).round(2))