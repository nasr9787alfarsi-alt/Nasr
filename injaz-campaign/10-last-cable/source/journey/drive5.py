"""Final production render of The Last Cable: 1080x1920, two workers of two cores, clean stop before the time limit, finished frames backed up to a temporary branch."""
import os,subprocess as sp,threading,time,cv2
L="/tmp/claude-0/s/422613509628/scratchpad/lk"; O=L+"/an5"; B=L+"/bak"; BR="claude/last-cable-frames-backup"; os.makedirs(O,exist_ok=True); T0=time.time(); END=T0+6600
J=[(5,337,504,12,1),(4,262,354,7,2),(4,235,261,12,1),(6,487,600,12,1),(1,0,97,12,1),(3,156,245,12,1),(2,83,167,12,1)]
P=lambda s,f:f"{O}/s{s}_{f:04d}.png"
Q=[(s,n,sb,fs[i:i+14]) for s,a,b,n,sb in J for fs in[[f for f in range(a,b+1) if not os.path.exists(P(s,f))]] for i in range(0,len(fs),14)]; K=threading.Lock()
def lane(c):
    while time.time()<END-240:
        with K:
            if not Q: return
            s,n,sb,fs=Q.pop(0)
        r=sp.run(["taskset","-c",c,"python3","anim3.py",str(s),O,"1080",str(n),"0","0","1",",".join(map(str,fs))],cwd=L+"/code5",env=dict(os.environ,ASSETS=L,SUB=str(sb),DEADLINE=str(END)),stdout=open(f"{O}/log{s}","a"),stderr=sp.STDOUT)
        if r.returncode: print("FAIL",s,fs[0],flush=True)
def g(*a): return sp.run(["git",*a],cwd=B,capture_output=True,text=True,timeout=600)
def backup():
    n=0
    for q in sorted(os.listdir(O)):
        d=f"{B}/{q[:-4]}.jpg"
        if q.endswith(".png") and q.count(".")==1 and not os.path.exists(d) and time.time()-os.path.getmtime(f"{O}/{q}")>5:
            i=cv2.imread(f"{O}/{q}")
            if i is not None and i.shape[:2]==(1920,1080): cv2.imwrite(d,i,[cv2.IMWRITE_JPEG_QUALITY,97,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); n+=1
    if n:
        g("add","-A"); g("commit","-qm",f"Temporary backup of finished frames (+{n})\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01QdPZFWxbtsaGuusb7SKvUM"); r=g("push","-q","origin",BR); print("backup",n,"ok" if r.returncode==0 else r.stderr[-300:],flush=True)
W=[threading.Thread(target=lane,args=(c,)) for c in("0,1","2,3")]; [w.start() for w in W]; t=time.time()
while any(w.is_alive() for w in W):
    time.sleep(5)
    if time.time()-t>1500: t=time.time(); backup()
backup(); print("frames",sum(q.endswith(".png") for q in os.listdir(O)),"of 675",flush=True)
