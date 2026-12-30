"""Integrated review edit of The Last Cable: 720 frames, 1080x1920, cut on the 96 bpm grid shared with music and effects (tl.py).
One continuous camera flight: neighbouring scenes share the same camera path around every join, so each join is a change of light, not of place.
3D frames are drawn at 810x1440 (named by film frame) and enlarged; Arabic text and logo are placed at full 1080x1920. usage: python3 edit4.py SHOTDIR PLATES RING.png OUT.mp4 [frame,frame,.. -> stills in folder OUT]"""
import sys,os,subprocess,numpy as np,cv2
D,PL,RING,OUT=sys.argv[1:5]; W,H,FPS=1080,1920,24
LN=[90,75,75,105,150,105,120]; AT=[sum(LN[:i]) for i in range(8)] # scene starts; 7 = logo
def ss(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t
def pre(p): a=cv2.imread(p,-1).astype(np.float32); al=a[...,3:]/255 if a.shape[2]==4 else np.ones_like(a[...,:1]); a=np.concatenate([a[...,:3]*al,al],2); return cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA)
P={k:pre(f"{PL}/{k}.png") for k in("s1","s2","s3","s4","s5","s6","tx","rx","logo","name","tag","stu","mark","bg")}; NAVY=P["bg"][...,:3]
rg=cv2.imread(RING,-1); yy,xx=np.mgrid[0:1920,0:1080]; mk=np.clip((640-np.hypot(xx-540,yy-960))/210,0,1)[...,None]; al=rg[...,3:]/255.*mk; RG=np.concatenate([rg[...,:3]*al,al],2).astype(np.float32)
Y,X=np.mgrid[0:H,0:W].astype(np.float32); CX,CY,RS=540,740,1.25
def over(b,l,o=1.): return b*(1-l[...,3:]*o)+l[...,:3]*o
RNG={1:(0,97),2:(83,167),3:(156,245),4:(235,354),5:(337,504),6:(487,600)}
def load(s,F):
    a,b=RNG[s]; F=min(max(F,a),b)
    for g in [F]+[F+d*k for d in range(1,9) for k in(-1,1)]:
        im=cv2.imread(f"{D}/s{s}_{g:04d}.png") if g>=0 and os.path.exists(f"{D}/s{s}_{g:04d}.png") else None
        if im is not None: break
    nat=im.shape[1]==W; im=(im if nat else cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4)).astype(np.float32); im=im+(.18 if nat else .38)*(im-cv2.GaussianBlur(im,(0,0),.9 if nat else 1.2)); im=(im-127.5)*1.06+127.5; g=im@np.array([.114,.587,.299],np.float32); return np.clip(g[...,None]+(im-g[...,None])*1.08,0,255)
def warp(im,M,b=cv2.BORDER_REFLECT_101): return cv2.warpAffine(im,np.float32(M),(W,H),flags=cv2.INTER_LINEAR,borderMode=b)
def zoom(cx,cy,z,tx,ty): return [[z,0,tx-cx*z],[0,z,ty-cy*z]]
def blurred(fn,f,n=9,sh=.6): return sum(fn(f+sh*(k/(n-1)-.5)) for k in range(n))/n
JN={2:(88,93),3:(158,165),4:(237,244),6:(489,502)} # first and last mixed frame of each join; both sides show the same view
def join(n,F): a,b=JN[n]; k=ss(a-1,b+1,F); return load(n-1,F)*(1-k)+load(n,F)*k
CC=lambda F:(np.interp(F,[336,345,350,356],[455,450,425,390]),np.interp(F,[336,345,350,356],[1080,1100,1090,1100]))
def dusk(F): # 4 to 5: camera, coil and car carry on; daylight draws in from the edges of the picture towards the coil, the copper is the last thing to change
    cx,cy=CC(F); d=np.hypot((X-cx)/560,(Y-cy)/420); e=float(np.interp(F,[337,346.5,354.4],[3.6,1.05,-.9])); m=np.clip((d-e)/.9,0,1); m=(m*m*(3-2*m))[...,None]; return load(4,F)*(1-m)+load(5,F)*m
C6T=np.array([[float(v) for v in l.split()] for l in open(os.environ['C6'])])
def logo(e,f): # 6 to 7: the real coil turns, its inner turns leave, the last turn stays as the ring. Only then the logo appears, once
    n=f-e; g=load(6,f); q=ss(-24,4,n); cx,cy,rx,ry=[float(np.interp(f,C6T[:,0],C6T[:,q_])) for q_ in(1,2,3,4)]; R=334*RS; sx,sy=lerp(1,R/rx,q),lerp(1,R/ry,q); tx,ty=lerp(cx,CX,q),lerp(cy,CY,q); im=warp(g,[[sx,0,tx-cx*sx],[0,sy,ty-cy*sy]]); d=np.hypot((X-tx)/(rx*sx),(Y-ty)/(ry*sy)); k=ss(-22,0,n)
    m=np.clip((d-1.0)/.10,0,1)*k; hole=lerp(.0,1.06,ss(-8,16,n)); inn=np.clip((hole-d)/.10+.5,0,1) if n>-12 else 0*d; inn=np.maximum(inn*ss(-12,-8,n),np.clip((.42-d)/.06,0,1)*k); m=np.maximum(m,inn)[...,None]; im=im*(1-m)+NAVY*m
    if n<=-8: return im
    an=lambda t:130*ss(-12,18,t); im=blurred(lambda t:warp(im,cv2.getRotationMatrix2D((float(tx),float(ty)),an(t),1),cv2.BORDER_REPLICATE),f-e,7,.8)
    t=ss(-4,36,n); M=cv2.getRotationMatrix2D((540,960),180-60*(1-t),RS); M[0,2]+=CX-540; M[1,2]+=CY-960; ring=cv2.warpAffine(RG,M,(W,H),flags=cv2.INTER_AREA); dd=np.hypot(X-CX,Y-CY)
    pu=ss(12,22,n)*(1-ss(28,80,n)); im=im+(np.exp(-(dd/600)**2)*(16*ss(10,24,n)+46*pu))[...,None]*np.float32([.55,.85,.40])
    sw=(np.arctan2(Y-CY,X-CX)-(-2.6+ss(14,56,n)*7.2)+np.pi)%(2*np.pi)-np.pi; gl=(np.exp(-(sw/.34)**2)*ss(14,20,n)*(1-ss(46,56,n)))[...,None]; ring[...,:3]=np.minimum(ring[...,:3]*(1+1.5*gl),ring[...,3:]*255); im=over(im,ring,ss(2,16,n))
    for k_,a in(("name",22),("tag",34),("stu",46)): im=over(im,P[k_],ss(a,a+12,n))
    im=over(im,P["logo"],ss(12,25,n)); return warp(im,zoom(540,960,1+.035*max(0,n-20)/100,540,960),cv2.BORDER_REPLICATE)
TX=[(1,"s1",8,78),(2,"s2",18,56),(3,"s3",10,66),(4,"s4",22,90),(5,"s5",66,143),(5,"tx",60,143),(5,"rx",78,143),(6,"s6",12,80)]
def frame(f):
    s=next(i for i in range(7) if AT[i]<=f<AT[i+1])+1; e=AT
    n=next((n for n,(a,b) in JN.items() if a<=f<=b),0)
    if n: im=join(n,f)
    elif 338<=f<=354: im=dusk(f)
    elif f-e[6]>=-22: im=logo(e[6],f)
    else: im=load(s,f)
    for k,p,a,b in TX:
        n=f-e[k-1]
        if a<=n<b: im=over(im,P[p],ss(0,9,n-a+1)*(1-ss(0,8,n-(b-8))))
    return np.clip(im,0,255).astype(np.uint8)
def one(f): cv2.setNumThreads(1); return frame(f).tobytes()
if __name__=="__main__":
    import multiprocessing as mp
    if len(sys.argv)>5:
        os.makedirs(OUT,exist_ok=True); fs=[int(a) for a in sys.argv[5].split(",")]
        with mp.Pool(int(os.environ.get("J",3))) as pool:
            for f,b in zip(fs,pool.imap(one,fs)): cv2.imwrite(f"{OUT}/{f:04d}.jpg",np.frombuffer(b,np.uint8).reshape(H,W,3))
    else:
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","slow","-crf","15","-level","4.2","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-vf","scale=out_color_matrix=bt709","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
        with mp.Pool(int(os.environ.get("J",4))) as pool:
            for b in pool.imap(one,range(720),4): p.stdin.write(b)
        p.stdin.close(); p.wait()
