"""Arabic narration on the film timeline. Same voice and finishing as The Last Cable. Lines come from two takes of one narrator, joined only in silences."""
import sys,wave,subprocess,re,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from scipy.ndimage import maximum_filter1d,uniform_filter1d
OUT=sys.argv[1]; SR=48000; N=42*SR; g=np.random.default_rng(5)
flt=lambda x,f,t="band",o=2:sosfilt(butter(o,f,t,fs=SR,output="sos"),x); db=lambda x:10**(x/20)
K="../../vo/tk/"; TK={}
def ltas(x): # smooth long-term spectrum of the speech, third-octave steps
    from scipy.signal import welch
    f,p=welch(x[np.abs(x)>1e-4],SR,nperseg=4096); c=np.geomspace(120,11000,22); return c,np.array([10*np.log10(p[(f>=q/1.2)&(f<q*1.2)].mean()+1e-15) for q in c])
def load(k): x,r=sf.read(f"{K}{k}.wav"); assert r==SR; return x/np.percentile(np.abs(x[np.abs(x)>.02]),98)*.4
NM=("F12","B5","C5","H12","E3","E2","E5"); RAW={k:load(k) for k in NM}; LT_={k:ltas(x)[1] for k,x in RAW.items()}; CF=ltas(RAW["F12"])[0]; MEAN=np.mean(list(LT_.values()),0)
from scipy.signal import firwin2
for k,x in RAW.items(): # bring the takes to one tone colour, gently
    d=uniform_filter1d(MEAN-LT_[k],3); d=np.clip((d-d.mean())*.7,-3.5,3.5); h=firwin2(2047,np.r_[0,CF,SR/2],db(np.r_[d[0],d,d[-1]]),fs=SR); TK[k]=fftconvolve(x,h,"same"); print(k,"tone correction dB",np.round(d[::3],1))
def faster(x,r): # same pitch, slightly shorter
    sf.write("_a.wav",x,SR,subtype="FLOAT"); subprocess.run(["ffmpeg","-y","-v","error","-i","_a.wav","-af",f"rubberband=tempo={r}:formant=preserved:pitchq=quality","-c:a","pcm_f32le","_b.wav"],check=True); return sf.read("_b.wav")[0]
TK["Q4"]=faster(TK["F12"][int(5.30*SR):],1.08)
from tm import U
O=lambda f:U(f)/24
L_=[("F12",.02,1.41,.85,0),("F12",2.10,3.25,2.60,0),("F12",4.04,4.90,4.06,0),("Q4",.13,1.17,5.13,0),("B5",.03,.36,7.15,-2),("B5",.62,1.06,8.45,0),("B5",1.36,2.90,9.95,-1),("C5",.01,.95,O(277),2),("C5",1.49,2.21,O(337),0),("C5",2.54,3.29,O(361),0),("C5",3.82,5.23,O(412),0),("C5",5.70,6.93,O(473),0),("H12",.02,1.61,O(520),0),("H12",2.25,4.26,O(583),0),("E3",.03,1.03,32.95,0),("E2",1.59,2.98,34.50,0),("E5",3.16,4.01,38.42,0)]
q=[(p,p+b-a) for _,a,b,p,_ in L_]; print("gaps",[round(q[i+1][0]-q[i][1],2) for i in range(len(q)-1)],"starts",[round(a,2) for a,_ in q])
import json; json.dump([(p,p+b-a) for _,a,b,p,_ in L_],open('vt.json','w'))
vo=np.zeros(N)
for k,a,b,p,gn in L_:
    pre,post=min(.10,a),.17; x=TK[k][int((a-pre)*SR):int((b+post)*SR)].copy(); q=int(.05*SR); w_=.5-.5*np.cos(np.pi*np.arange(q)/q); x[:240]*=np.linspace(0,1,240); x[:q]*=w_ if a>.05 else 1; x[-2*q:]*=(.5+.5*np.cos(np.pi*np.arange(2*q)/(2*q))); j=int((p-pre)*SR); m=min(N-j,len(x)); vo[j:j+m]+=x[:m]*db(gn)
vo=flt(vo,100,"high"); vo=vo+.26*flt(vo,[170,340])+.08*flt(vo,[2200,4200])+.08*flt(vo,9500,"high",1)-.08*flt(vo,[380,650])
def env(x,a,r):
    p=np.sqrt(uniform_filter1d(x**2,int(.012*SR))+1e-12)[::48]; y=np.empty_like(p); s=0.; ka,kr=np.exp(-1/(a*1000)),np.exp(-1/(r*1000))
    for i,q in enumerate(p): k=ka if q>s else kr; s=k*s+(1-k)*q; y[i]=s
    return np.interp(np.arange(len(x)),np.arange(len(p))*48,y)
def comp(x,th,ra,a,r): e=20*np.log10(env(x,a,r)+1e-9); return x*db(-np.maximum(0,e-th)*(1-1/ra))
vo/=np.percentile(np.abs(vo[np.abs(vo)>.02]),99); vo*=.5; ref=20*np.log10(np.sqrt((vo[np.abs(vo)>.03]**2).mean())); vo=comp(vo,ref-1,2.,.012,.16); vo=comp(vo,ref+3,3.,.003,.07)
sb=flt(vo,[5800,11500]); se=env(sb,.002,.05); th=np.percentile(se[se>1e-4],93); vo-=sb*(1-np.minimum(1,(th/(se+1e-9))**.6))
L=int(.30*SR); q=np.arange(L)/SR; rm=np.stack([flt(flt(g.normal(0,1,L),5000,"low",1),300,"high",1)*np.exp(-q/.055)*(q>.012) for _ in(0,1)]); rm/=np.sqrt((rm**2).sum(1,keepdims=True)); x=np.stack([vo,vo])+.07*np.stack([fftconvolve(vo,rm[c])[:N] for c in(0,1)])
x[:,int(6.25*SR):int(7.0*SR)]=0; np.save(OUT,x.astype("f4")); print("voice ready",x.shape,round(float(abs(x).max()),2))
