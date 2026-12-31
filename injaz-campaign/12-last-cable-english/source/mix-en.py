"""Voice placement and final mix (female narration, take f_1). The narration is one continuous take: only the silences between sentences are lengthened, no word is moved inside a sentence, no pitch or speed change.
usage: mix.py TAKE.wav STEMDIR OUT.wav"""
import sys,wave,subprocess,json,re,numpy as np
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve,resample_poly
from scipy.ndimage import maximum_filter1d,uniform_filter1d,gaussian_filter1d
from tl import *
V,D,OUT=sys.argv[1:4]; SR=48000; N=30*SR; tt=np.arange(N)/SR; g=np.random.default_rng(5)
flt=lambda x,f,t="band",o=2:sosfilt(butter(o,f,t,fs=SR,output="sos"),x); db=lambda x:10**(x/20)
# English version: narration already placed and finished by place.py; everything after this is the approved Arabic mix
VO=np.load(V).astype(float); vo=VO.mean(0); LINES=[(.60,3.35),(4.05,6.0),(7.02,9.4),(11.62,13.9),(15.95,19.3),(21.32,24.95),(26.10,27.15),(27.55,29.4)]; ref=20*np.log10(np.sqrt((vo[np.abs(vo)>.03]**2).mean()))
def env(x,a,r):
    p=np.sqrt(uniform_filter1d(x**2,int(.012*SR))+1e-12)[::48]; y=np.empty_like(p); s=0.; ka,kr=np.exp(-1/(a*1000)),np.exp(-1/(r*1000))
    for i,q in enumerate(p): k=ka if q>s else kr; s=k*s+(1-k)*q; y[i]=s
    return np.interp(np.arange(len(x)),np.arange(len(p))*48,y)
def comp(x,th,ra,a,r): e=20*np.log10(env(x,a,r)+1e-9); return x*db(-np.maximum(0,e-th)*(1-1/ra))
mu=np.load(f"{D}/music.npy").astype(float); fx=np.load(f"{D}/sfx.npy").astype(float)
# ducking from the voice itself: looks 120 ms ahead, holds through words, releases slowly; deepest in the speech band
a=env(vo,.01,.18); act=np.clip((20*np.log10(a+1e-9)-(ref-22))/12,0,1); h=int(.70*SR); act=maximum_filter1d(act[::48],h//48); act=gaussian_filter1d(act,150); act=np.interp(np.arange(N)-0,np.arange(len(act))*48,act)
def duck(x,full,band,top=0.): h=flt(x,3000,"high",1); x=x-h*(1-db(-top*act)); b=flt(x,[260,5200],o=1); return (x-b*(1-db(-band*act)))*db(-full*act) # consonants need the top free too
key=np.zeros(N) # word-by-word help was for two Arabic words
KD=0; GM,GF=float(sys.argv[4]) if len(sys.argv)>4 else 1.45,float(sys.argv[5]) if len(sys.argv)>5 else .80; GV=1.0
ride=np.interp(tt,[0,11.4,11.7,13.3,13.7,14.25,14.36,15.0,15.9,25.5,25.62,25.95,26.2,27.1,28],[0,0,-3.2,-3.2,0,0,-2.6,-2.0,0,0,-1.2,-1.5,-2.2,-1.5,0]); fx=duck(fx,2.6,4.0,6.)*db(ride-3.5*key-np.interp(tt,[15.75,15.95,19.2,19.5,20.75,21.1],[0,3.5,3.5,-1.5,-1.5,0])); mu=mu-flt(mu,2600,'high',1)*.30; mu=duck(mu,5.5,7.5,4.)*db(ride*.8-3.*key-np.interp(tt,[15.7,16.,19.2,19.6],[0,1.8,1.8,0])); x=VO*GV*.74+mu*GM+fx*GF
def meter(p): t=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",p,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr; t=t[t.rindex("Summary"):]; return [float(re.search(k+r":\s+(-?[\d.]+)",t).group(1)) for k in("I","LRA","Peak")]
def save(p,x): w=wave.open(p,"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.round((x+g.uniform(-.5,.5,x.shape)/32768).T*32767).clip(-32768,32767).astype("<i2").tobytes()); w.close()
def limit(x,c): # look-ahead limiter on the 4x oversampled peak
    pk=np.abs(resample_poly(x,4,1,axis=1)).max(0)[:N*4].reshape(-1,4).max(1); gr=np.minimum(1,c/(pk+1e-9)); k=int(.004*SR); gr=-maximum_filter1d(-gr,2*k+1); return x*uniform_filter1d(gr,k),20*np.log10(gr.min())
bass=flt(x,120,"low"); x=x-bass+np.repeat(bass.mean(0,keepdims=True),2,0); y=x*db(-3)
for _ in range(4):
    z,red=limit(y,db(-1.5)); save(OUT,z); I,LRA,TP=meter(OUT); 
    if abs(I+14.8)<.15: break
    y*=db(-14.8-I)
rel=y/(x+1e-12) if 0 else float(np.sqrt((y**2).mean()/(x**2).mean()))
for n_,s in(("voice",VO*GV*.74),("music",mu*GM),("effects",fx*GF)): np.save(f"{D}/bus_{n_}.npy",(s*rel).astype("f4")); save(f"{D}/bus_{n_}.wav",np.clip(s*rel,-1,1))
print("integrated %.1f LUFS  range %.1f LU  true peak %.1f dBTP  limiter %.1f dB"%(I,LRA,TP,red)); print("lines",LINES)
bed=(mu*GM+fx*GF)*rel; vv=VO*GV*.74*rel; r=lambda s,a,b:20*np.log10(np.sqrt((s[:,int(a*SR):int(b*SR)]**2).mean())+1e-9); sp=[flt(s,[300,4000]) for s in(vv,mu*GM*rel,fx*GF*rel)]
for a,b in LINES: print(f"{a:5.2f}-{b:5.2f} voice over music {r(sp[0],a,b)-r(sp[1],a,b):5.1f} dB, over effects {r(sp[0],a,b)-r(sp[2],a,b):5.1f} dB (speech band)")
st=[r(z,a,a+1) for a in np.arange(0,29.5,1)]; print("level per second",[round(q) for q in st])
