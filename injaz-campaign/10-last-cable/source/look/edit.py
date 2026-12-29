"""Joins the animation test: shots + text layers + ending + guide voice. usage: python3 edit.py SHOTDIR PLATES RING.png VOICE.wav OUT.mp4 [step]"""
import sys,os,subprocess,wave,numpy as np,cv2
D,PL,RING,VO,OUT=sys.argv[1:6]; ST=int(sys.argv[6]) if len(sys.argv)>6 else 1; W,H=540,960; FPS=24
SHOTS=[("1",0,96),("2",96,72),("3",168,96),("4",264,96),("5",360,162),("6",522,102)]; END=624; TOT=720; BL=10; XF=14 # the last coil dissolves into the ending
VOICE=[(.375,3.70,.35),(4.11,6.60,4.15),(6.99,10.20,7.10),(11.35,13.80,11.45),(15.98,20.58,16.60),(20.99,25.21,21.45),(25.75,27.42,26.00),(27.65,29.62,27.80)] # source from, to -> new start; provisional
TX=[("s1",6,90),("s2",101,162),("s3",174,260),("s4",290,352),("tx",432,516),("arrow",446,516),("rx",458,516),("s5",438,518),("s6",530,602),("name",638,999),("tag",646,999),("stu",654,999)]
def ss(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def pre(p): a=cv2.imread(p,-1).astype(np.float32); al=a[...,3:]/255 if a.shape[2]==4 else np.ones_like(a[...,:1]); a=np.concatenate([a[...,:3]*al,al],2); return cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA) # premultiplied
P={k:pre(f"{PL}/{k}.png") for k in("s1","s2","s3","s4","s5","s6","tx","rx","arrow","logo","name","tag","stu","mark","bg")}
rg=cv2.imread(RING,-1); assert rg.shape[2]==4; yy,xx=np.mgrid[0:1920,0:1080]; rr=np.hypot(xx-540,yy-960); mk=np.clip((640-rr)/210,0,1)[...,None]; al=rg[...,3:]/255.*mk; RG=np.concatenate([rg[...,:3]*al,al],2).astype(np.float32)
def over(b,l,o): return b*(1-l[...,3:]*o)+l[...,:3]*o
def load(sh,f):
    for g in [f]+[f+d*s for d in range(1,5) for s in(-1,1)]:
        p=f"{D}/s{sh}_{g:04d}.png"
        im=cv2.imread(p) if g>=0 and os.path.exists(p) else None
        if im is not None: break
    im=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32); im=(im-127.5)*1.06+127.5; g=im@np.array([.114,.587,.299],np.float32); return np.clip(g[...,None]+(im-g[...,None])*1.08,0,255)
def ending(f): # copper turn unwinds a little and settles, the untouched logo appears inside it
    n=f-(END-XF); b=P["bg"][...,:3].copy(); t=1-(1-min(1,n/36))**3; sc=(.80+.20*t)*.5; an=180-70*(1-t); M=cv2.getRotationMatrix2D((540,960),an,sc); M[0,2]+=270-540; M[1,2]+=410-960
    b=over(b,cv2.warpAffine(RG,M,(W,H),flags=cv2.INTER_AREA if sc<.45 else cv2.INTER_LINEAR),1.); return over(b,P["logo"],ss(8,24,n))
def frame(f):
    if f<END:
        sh,a,n=next(s for s in SHOTS if s[1]<=f<s[1]+s[2]); im=load(sh,f-a); i=[q[0] for q in SHOTS].index(sh)
        if i and f-a<BL: p_=SHOTS[i-1]; k=ss(-1,BL,f-a); im=load(p_[0],p_[2]+f-a)*(1-k)+im*k
        if f>=END-XF: k=ss(0,XF,f-(END-XF)); im=im*(1-k)+ending(f)*k
    else: im=ending(f)
    for k,a,b in TX:
        if a<=f<b: im=over(im,P[k],ss(0,9,f-a+1)*(1-ss(0,7,f-(b-8)) if b<900 else 1))
    return np.clip(over(im,P["mark"],1 if f<END-XF else 0),0,255).astype(np.uint8)
if __name__=="__main__":
    w=wave.open(VO); sr=w.getframerate(); v=np.frombuffer(w.readframes(-1),np.int16).reshape(-1,w.getnchannels()).mean(1)/32768; a=np.zeros(30*sr)
    for s,e,t in VOICE: x=v[int(s*sr):int(e*sr)].copy(); n=int(.012*sr); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n); i=int(t*sr); x=x[:len(a)-i]; a[i:i+len(x)]+=x
    w=wave.open(OUT+".wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a/abs(a).max()*.8*32767).astype(np.int16).tobytes()); w.close()
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS/ST),"-i","-","-i",OUT+".wav","-c:v","libx264","-crf","17","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-t","30","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
    for f in range(0,TOT,ST): p.stdin.write(frame(f).tobytes())
    p.stdin.close(); p.wait(); os.remove(OUT+".wav")
