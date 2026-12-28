"""How much of the giant cable is really on screen, frame by frame: projection plus line-of-sight against the dunes. usage: cable_visible.py DIR"""
import bpy,re,sys,math,numpy as np
from mathutils import Matrix,Vector
src=open(sys.argv[1]+'/film.py').read(); ch=open(sys.argv[1]+'/chase.py').read(); ns={}
exec("import math,numpy as np\nfrom mathutils import Matrix,Vector\n"+src[src.index("def ss("):src.index("RUB=")]+src[src.index("def look("):src.index("def camkeys")],ns)
exec(ch[ch.index("N="):ch.index("xs=np.concatenate")],ns); exec(ch[ch.index("def cy_("):ch.index("def mk(")],ns); exec(ch[ch.index("def rawcam("):ch.index("for m_ in bpy")],ns)
out=[]; M=[]
for f in range(0,250):
    m,lens,_,_=ns["camf"](f); M.append((m,lens)); inv=np.array(m.inverted()); c=np.array(m.translation)
    h=ns["heady"](f); y=c[1]+np.geomspace(1.5,90,70); y=y[y<h]; p=ns["cpath"](y,f); p[:,2]+=.6; q=(inv@np.c_[p,np.ones(len(p))].T).T; d=-q[:,2]; ok=d>.5; k=lens/18; X=q[:,0]/np.maximum(d,.1)*k*16/9; Y=q[:,1]/np.maximum(d,.1)*k
    ins=ok&(abs(X)<.96)&(abs(Y)<.98); t=np.linspace(.06,.94,24)[:,None,None]; R=c+(p-c)*t; g=ns["ground"](R[...,0].ravel(),R[...,1].ravel()).reshape(R.shape[:2]); los=((R[...,2]-g)>-.05).all(0)|(p[:,1]>600); v=ins&los
    w=.7*2/np.maximum(d,.1)*k*16/9/2; out.append((float(np.ptp(Y[v]))/2*100 if v.sum()>1 else 0,float(w[v].max()*100) if v.any() else 0))
o=np.array(out); bad=np.where((o[:,0]<18)|(o[:,1]<9))[0]; bad=bad[bad>24]
print("cable height on screen %, every 6:",o[::6,0].round().astype(int).tolist()); print("cable width on screen %, every 6:",o[::6,1].round().astype(int).tolist()); print("frames where the cable is weak:",bad.tolist())

dm=[]
for f in range(0,250): c=np.array(M[f][0].translation); y=np.linspace(c[1]-12,min(c[1]+12,ns["heady"](f)),200); p=ns["cpath"](y,f); dm.append(float(np.linalg.norm(p-c,axis=1).min()))
dm=np.array(dm); print("closest the lens comes to the cable centre (cable radius 0.7):",dm[30:].min().round(2),"at frame",30+int(dm[30:].argmin()))
