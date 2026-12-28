"""Low-resolution 30 s test assembly, 720x1280, 24 fps. usage: assemble.py FRAMES_ROOT OUT.mp4 [safe]"""
import sys,os,subprocess,numpy as np
from PIL import Image,ImageFilter
T,O=sys.argv[1:3]; SAFE="safe" in sys.argv; W,H=720,1280; g=np.random.default_rng(3)
def ld(p): return Image.open(p).convert("RGB").resize((W,H),Image.LANCZOS)
tx={k:Image.open(f"{T}/x-{k}.png").convert("RGBA").resize((W,H),Image.LANCZOS) for k in "t1 t2 t3 t4 v1 v2 v3 v4 logo name tag stu label safe".split()}
ir=ld(f"{T}/r/ir_0270.png")
def irf(k): # the sensor's view: a half-second push, a soft pulse of reflected infrared
    z=1+.05*k/14; a=ir.resize((int(W*z),int(H*z)),Image.LANCZOS); x,y=(a.width-W)//2,(a.height-H)//2; a=np.asarray(a.crop((x,y,x+W,y+H)).convert("L"),float)/255; yy,xx=np.mgrid[0:H,0:W]; d=np.hypot(xx-360,yy-1150)/1150; a=np.clip(a*1.5,0,1)**.6*.75+.10+.38*np.exp(-((d-k/9)/.10)**2)*(d<.75)+g.normal(0,.045,a.shape); a=np.clip(a,0,1)[...,None]; return Image.fromarray((np.clip(np.array([.03,0,.004])*(1-a)+np.array([1,.30,.24])*a,0,1)*255).astype("u1"))
def src(f):
    if f<248: return ld(f"{T}/f2/h{f:04d}.png")
    if f<262: return irf(f-248)
    if f<303: return ld(f"{T}/p/p{f-262:04d}.png")
    for a,p,q in((303,"n/c",""),(471,"r2/s7a_",""),(507,"r2/s7b_",""),(529,"r2/s8_",""),(611,"r2/s9_","")):
        n={303:168,471:36,507:22,529:82,611:43}[a]
        if a<=f<a+n: return ld(f"{T}/{p}{f-a:04d}.png")
    return ld(f"{T}/r2/s10_0000.png")
def fade(f,a,b,i=7,o=6): return max(0,min(1,(f-a)/i,(b-f)/o))
TX=[("t1",36,84),("v1",52,136),("t2",270,300),("v2",276,302),("t3",490,526),("t4",541,582),("v3",552,606),("name",681,999),("tag",688,999),("stu",694,999)]
def frame(f):
    im=src(f)
    if f>=654: # coil goes dark, the untouched logo fades up in the same place
        im=Image.blend(im,Image.new("RGB",(W,H),(1,32,63)),min(1,max(0,(f-659)/10)))
    im=im.convert("RGBA")
    def put(k,a):
        if a<=0: return
        t=tx[k].copy(); t.putalpha(t.getchannel("A").point(lambda v:int(v*a))); im.alpha_composite(t)
    if f>=670: put("logo",min(1,(f-670)/12))
    for k,a,b in TX: put(k,fade(f,a,b))
    put("label",.8)
    if SAFE: put("safe",1)
    return im.convert("RGB")
if __name__=="__main__":
    fs=range(720); p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","24","-i","-","-i",f"{T}/scratch.wav","-c:v","libx264","-crf","18","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",O],stdin=subprocess.PIPE)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex:
        for im in ex.map(frame,fs,chunksize=12): p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
