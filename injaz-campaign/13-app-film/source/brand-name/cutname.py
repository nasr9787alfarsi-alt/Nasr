import sys,numpy as np,soundfile as sf,re
T={"n_5":3.22,"e_9":2.54,"e_1":2.85,"m_8":2.62}
V={l.split()[0][:-4]:float(re.findall(r"\[([\d.]+)\]",l)[0]) for l in open("nm_all.txt") if re.findall(r"\[([\d.]+)\]",l)}
for k,a in T.items():
    y,s=sf.read(f"nm/{k}.wav"); E=lambda t0,t1:20*np.log10(np.sqrt((y[int(t0*s):int(t1*s)]**2).mean())+1e-6)
    st=.01; lv=np.array([E(t,t+st) for t in np.arange(a-.35,len(y)/s-st,st)]); tt=np.arange(a-.35,len(y)/s-st,st); pk=lv.max()
    i0=next(i for i in range(int(.35/st),0,-1) if lv[i]<pk-45 or i==1); last=np.where(lv>pk-42)[0][-1]
    hp=np.diff(y); h=[20*np.log10(np.sqrt((hp[int(t*s):int((t+st)*s)]**2).mean())+1e-6) for t in tt]
    print(k,"start",round(tt[i0],2),"v",V[k],"end",round(tt[last]+st,2),"file end",round(len(y)/s,2),"levels after v:"," ".join(f"{v-pk:.0f}" for v in lv[np.searchsorted(tt,V[k]+.1):last+3:1]))
    b=min(len(y)/s,tt[last]+.06); z=y[int((tt[i0]-.01)*s):int(b*s)].copy(); n=int(.008*s); z[:n]*=np.linspace(0,1,n); m=int(.03*s); z[-m:]*=np.linspace(1,0,m); z*=10**(-16/20)/np.sqrt((z[abs(z)>.02]**2).mean()); z=z/max(1,abs(z).max()/.95); sf.write(f"nm/cut_{k}.wav",np.r_[np.zeros(int(.25*s)),z,np.zeros(int(.35*s))],s)
