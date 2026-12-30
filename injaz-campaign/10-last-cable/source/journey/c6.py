# image position and size of the coil for film frames 570-600, from the shared camera path
import re,numpy as np,math
a=open("code3/anim3.py").read(); exec(a[a.index("def ss("):a.index("def cams(")]); SH="6"; LEN={"6":120}
exec(open("code3/journey.py").read().split("def cams(")[0]); Fs=np.arange(-30,660)
A=gsm(np.array([[pch([(k[0],v) for k in JB for v in [(*k[1],*k[2],k[3],k[4],k[5])[j]]],F) for j in range(9)] for F in Fs]),3); RO=.262+.0415*8
for F in range(570,601):
    v=A[F+30]; p,t,l=v[:3],v[3:6],v[6]; z=(p-t)/np.linalg.norm(p-t); x=np.cross([0,0,1],z); x/=np.linalg.norm(x); y=np.cross(z,x); s=l/24*1920
    q=np.array([[RO*math.cos(b),RO*math.sin(b),-.02] for b in np.linspace(0,6.283,360)])-p; X=540+s*(q@x)/-(q@z); Y=960-s*(q@y)/-(q@z)
    print(F,round((X.max()+X.min())/2,1),round((Y.max()+Y.min())/2,1),round((X.max()-X.min())/2,1),round((Y.max()-Y.min())/2,1))
