"""Revised 30 s test version, 720x1280, 24 fps. usage: assemble2.py NEW_FRAMES ORIGINAL_FRAMES TEXT_DIR AUDIO.wav OUT.mp4 [notext]"""
import sys,subprocess,os
from PIL import Image
from rev_timeline import *
N,O,X,WAV,OUT=sys.argv[1:6]; W,H=720,1280
def ld(p): return Image.open(p).convert("RGB").resize((W,H),Image.LANCZOS)
names="s1 s2 s3 s4 cap rx tx s5 logo name tag stu label".split(); tx={k:Image.open(f"{X}/y-{k}.png").convert("RGBA").resize((W,H),Image.LANCZOS) for k in names}
SEG=[("open",A0,B0,"stageOPEN_"),("chase",B0,C0,"chase2_"),("coil",C0,D0,"coil2_"),("hero",D0,E0,"stageHERO_"),("go",E0,F0,"stageGO_")]
def raw(i,k): return ld(f"{N}/{SEG[i][3]}{k:04d}.png")
def src(f):
    if f>=F0:
        im=ld(f"{O}/r2/s10_0000.png")          # original coil plate, reused exactly as rendered
        if f<F0+XF: im=Image.blend(raw(4,f-E0),im,(f-F0+1)/(XF+1))
        return im
    for i,(_,a,b,_p) in enumerate(SEG):
        if a<=f<b:
            im=raw(i,f-a)
            if i==3 and f<a+XC: im=Image.blend(raw(2,f-C0),im,(f-a+1)/(XC+1))
            return im
def fade(f,a,b,i=7,o=6): return max(0,min(1,(f-a)/i,(b-f)/o))
def frame(f):
    im=src(f); L=F0+LOGO
    if f>=L-12: im=Image.blend(im,Image.new("RGB",(W,H),(1,32,63)),min(1,max(0,(f-(L-11))/10)))
    im=im.convert("RGBA")
    def put(k,a):
        if a<=0: return
        t=tx[k].copy(); t.putalpha(t.getchannel("A").point(lambda v:int(v*a))); im.alpha_composite(t)
    if f>=L: put("logo",min(1,(f-L)/12))
    if "notext" not in sys.argv:
        for k,a,b in TX: put(k,fade(f,a,b))
    put("label",.85); return im.convert("RGB")
if __name__=="__main__":
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","24","-i","-","-i",WAV,"-c:v","libx264","-crf","17","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-t","30","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex:
        for im in ex.map(frame,range(720),chunksize=12): p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
