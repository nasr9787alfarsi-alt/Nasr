# the four cards as the camera sees them: smallest clear gap between neighbours in every frame (share of picture height; below zero = overlap)
import numpy as np
exec("") 
def box(f,k):
    p,w,r=PN[k].fn(f); M=R3(r) if not isinstance(r,Quaternion) else r.to_matrix(); c,q=campose(f); T=q.to_matrix().transposed(); h=w*(320/1100.+.072)/2; W_=w*1.072/2; o=[]
    for x,z in((-W_,-h),(W_,-h),(W_,h),(-W_,h)): v=T@(Vector(p)+M@Vector((x,0,z))-c); o.append((v.x/-v.z*9/16*0+v.x/-v.z*1.0,v.y/-v.z))
    return np.array(o)
def sep(a,b): # signed distance between two convex quads
    best=-9
    for P_ in(a,b):
        for i in range(4):
            e=P_[(i+1)%4]-P_[i]; n=np.array([e[1],-e[0]])/np.linalg.norm(e)
            if n@(P_.mean(0)-P_[i])>0: n=-n
            O_=b if P_ is a else a; best=max(best,((O_-P_[i])@n).min())
    return best
R=[]
for n in range(20,232,2):
    f=TW(n); ks=[k for k,e in zip(Q,ENT) if n>=e+12]
    for a,b in zip(ks[:-1],ks[1:]): R.append((sep(box(f,a),box(f,b)),a+b,n))
for pr in("q1q2","q2q3","q3q4"):
    L=sorted(x for x in R if x[1]==pr and x[2]<215); print("GAP",pr,"smallest (px at 1920):",[(round(x[0]/1.0*1920),x[2]) for x in L[:3]])
