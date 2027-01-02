import sys,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,stft
r,x=wavfile.read(sys.argv[1]); x=x.mean(1)/32768
f,t,Z=stft(x,r,nperseg=1024,noverlap=1024-96); P=np.abs(Z); fl=np.maximum(0,np.diff(20*np.log10(P+1e-4),axis=1))[f>250].mean(0); t=t[1:]
for n,k in zip("1234",(15,45,75,105)):
    s=k/24; w=(t>s-.06)&(t<s+.06); i=np.argmax(fl*w); a=lambda u,v:20*np.log10(np.sqrt((x[int(u*r):int(v*r)]**2).mean())+1e-9); hp=sosfilt(butter(4,250,"high",fs=r,output="sos"),x); b=lambda u,v:20*np.log10(np.sqrt((hp[int(u*r):int(v*r)]**2).mean())+1e-9)
    print("question",n,"frame time",round(s,3),"attack at",round(t[i],3),"rise above 400 Hz: +%.1f dB"%(b(s,s+.12)-b(s-.12,s-.01)))
s=int(150/24*r); print("silence after the cut: peak",np.abs(x[s:s+int(.39*r)]).max(),"before",round(np.abs(x[s-4800:s]).max(),2))
