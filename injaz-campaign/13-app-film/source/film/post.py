"""Finishing: soft bloom, light grain, labels, original logo and closing text, all at 1080x1920. usage: post.py FRAMESDIR OUT.mp4 [AUDIO.wav] [f0 f1]"""
import sys,json,subprocess,numpy as np,cv2,os
cv2.setNumThreads(2); D,OUT=sys.argv[1:3]; AU=sys.argv[3] if len(sys.argv)>3 else None; A,B=(int(sys.argv[4]),int(sys.argv[5])) if len(sys.argv)>5 else (0,720); W,H=1080,1920
HERE=os.path.dirname(os.path.abspath(__file__)); META=json.load(open(HERE+"/meta.json")); g=np.random.default_rng(1)
def ss(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
rd=lambda n:cv2.imread(f"{HERE}/t/{n}.png",cv2.IMREAD_UNCHANGED).astype(np.float32)/255
T={k:rd(k) for k in("lab1","lab2","e1","e2","e3","logo")}
def over(im,o,cx,cy,al,sc=1.):
    if al<=0: return
    if sc!=1: o=cv2.resize(o,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_CUBIC)
    h,w=o.shape[:2]; x,y=int(round(cx-w/2)),int(round(cy-h/2)); x0,y0=max(0,x),max(0,y); x1,y1=min(W,x+w),min(H,y+h); o=o[y0-y:y1-y,x0-x:x1-x]; a=np.clip(o[...,3:],0,1)*al; im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-a)+o[...,:3]*a
GR=[cv2.GaussianBlur(g.normal(0,1,(H,W)).astype(np.float32),(0,0),.7)[...,None]*.0085 for _ in range(6)]
cmd=["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","24","-i","-"]+(["-i",AU] if AU else [])+["-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-vf","scale=out_color_matrix=bt709"]+(["-c:a","aac","-b:a","256k","-shortest"] if AU else [])+["-movflags","+faststart",OUT]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE) if OUT.endswith(".mp4") else None
for f in range(A,B):
    k=f
    while not os.path.exists(f"{D}/{k:04d}.png"): k-=1
    im=cv2.imread(f"{D}/{k:04d}.png").astype(np.float32)/255; s=cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA); hi=np.clip(s-.62,0,None)*1.6; bl=cv2.GaussianBlur(hi,(0,0),3)*.35+cv2.GaussianBlur(hi,(0,0),12)*.40
    im=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4); im=np.clip(im+.35*(im-cv2.GaussianBlur(im,(0,0),1.6)),0,1); im=1-(1-im)*(1-np.clip(cv2.resize(bl,(W,H),interpolation=cv2.INTER_CUBIC),0,1)); im+=GR[f%6]
    over(im,T["lab1"],W/2,236,ss(258,266,f)*(1-ss(276,284,f))); over(im,T["lab2"],W/2,236,ss(276,284,f)*(1-ss(604,614,f)))
    if f>=656: # the closing composition: positions follow the ring
        x,y,r=META[str(f)]; x*=W; y*=H; r*=W; a=ss(666,680,f); over(im,T["logo"],x,y,a,2*r*.985/T["logo"].shape[1]*(.94+.06*a))
        for n,yy,t0 in(("e1",1000,676),("e2",1118,682),("e3",1210,688)): a=ss(t0,t0+12,f); over(im,T[n],W/2,yy+14*(1-a),a)
    q=(np.clip(im,0,1)*255+.5).astype(np.uint8)
    if p: p.stdin.write(q.tobytes())
    else: cv2.imwrite(f"{OUT}/{f:04d}.jpg",q,[1,92])
if p: p.stdin.close(); p.wait()
