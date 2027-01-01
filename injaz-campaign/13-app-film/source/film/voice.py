"""Arabic narration on the film timeline. Same voice and finishing as The Last Cable. Lines come from two takes of one narrator, joined only in silences."""
import sys,wave,subprocess,re,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from scipy.ndimage import maximum_filter1d,uniform_filter1d
OUT=sys.argv[1]; SR=48000; N=30*SR; g=np.random.default_rng(5)
flt=lambda x,f,t="band",o=2:sosfilt(butter(o,f,t,fs=SR,output="sos"),x); db=lambda x:10**(x/20)
TK={}
for k in("old_g1","g2"): x,r=sf.read(f"../../vo/ap/{k}.wav"); assert r==SR; TK[k]=x/np.percentile(np.abs(x[np.abs(x)>.02]),98)*.4
L_=[("old_g1",.02,1.41,.85,0),("g2",1.77,2.90,2.60,0),("old_g1",2.91,3.77,4.06,0),("old_g1",4.11,5.07,5.23,0),("old_g1",5.54,5.90,6.95,-2.5),("old_g1",6.35,6.87,8.02,0),("old_g1",7.33,8.95,9.15,0),("old_g1",9.36,10.22,11.55,0),("old_g1",10.63,11.37,14.05,0),("old_g1",11.58,12.32,15.05,0),("old_g1",12.80,14.08,17.15,0),("old_g1",14.39,15.57,19.70,0),("old_g1",15.93,17.63,21.75,0),("old_g1",17.89,19.57,24.30,0),("old_g1",19.91,20.81,28.38,0)]
vo=np.zeros(N)
for k,a,b,p,gn in L_:
    pre,post=min(.10,a),.17; x=TK[k][int((a-pre)*SR):int((b+post)*SR)].copy(); q=int(.05*SR); w_=.5-.5*np.cos(np.pi*np.arange(q)/q); x[:q]*=w_ if a>.05 else 1; x[-2*q:]*=(.5+.5*np.cos(np.pi*np.arange(2*q)/(2*q))); j=int((p-pre)*SR); m=min(N-j,len(x)); vo[j:j+m]+=x[:m]*db(gn)
vo=flt(vo,100,"high"); vo=vo+.12*flt(vo,[180,330])+.08*flt(vo,[2200,4200])+.08*flt(vo,9500,"high",1)-.08*flt(vo,[380,650])
def env(x,a,r):
    p=np.sqrt(uniform_filter1d(x**2,int(.012*SR))+1e-12)[::48]; y=np.empty_like(p); s=0.; ka,kr=np.exp(-1/(a*1000)),np.exp(-1/(r*1000))
    for i,q in enumerate(p): k=ka if q>s else kr; s=k*s+(1-k)*q; y[i]=s
    return np.interp(np.arange(len(x)),np.arange(len(p))*48,y)
def comp(x,th,ra,a,r): e=20*np.log10(env(x,a,r)+1e-9); return x*db(-np.maximum(0,e-th)*(1-1/ra))
vo/=np.percentile(np.abs(vo[np.abs(vo)>.02]),99); vo*=.5; ref=20*np.log10(np.sqrt((vo[np.abs(vo)>.03]**2).mean())); vo=comp(vo,ref-1,2.,.012,.16); vo=comp(vo,ref+3,3.,.003,.07)
sb=flt(vo,[5800,11500]); se=env(sb,.002,.05); th=np.percentile(se[se>1e-4],93); vo-=sb*(1-np.minimum(1,(th/(se+1e-9))**.6))
L=int(.30*SR); q=np.arange(L)/SR; rm=np.stack([flt(flt(g.normal(0,1,L),5000,"low",1),300,"high",1)*np.exp(-q/.055)*(q>.012) for _ in(0,1)]); rm/=np.sqrt((rm**2).sum(1,keepdims=True)); x=np.stack([vo,vo])+.10*np.stack([fftconvolve(vo,rm[c])[:N] for c in(0,1)])
x[:,int(6.25*SR):int(6.80*SR)]=0; np.save(OUT,x.astype("f4")); print("voice ready",x.shape,round(float(abs(x).max()),2))
