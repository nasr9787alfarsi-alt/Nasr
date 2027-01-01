# how alive is the delivery? spread of pace between phrases, spread of pauses, pitch movement, loudness movement, breath noise in the gaps
import sys,os,numpy as np,librosa,warnings; warnings.filterwarnings("ignore")
for p in sys.argv[1:]:
    y=librosa.load(p,sr=16000)[0]; e=librosa.feature.rms(y=y,frame_length=512,hop_length=160)[0]; d=20*np.log10(e/np.percentile(e,97)+1e-5); on=d>-30; f,v,c=librosa.pyin(y,fmin=100,fmax=450,sr=16000,frame_length=1024,hop_length=160); z=f[~np.isnan(f)]
    ed=np.flatnonzero(np.diff(on.astype(int))); gaps=[(b-a)/100 for a,b in zip(ed[:-1],ed[1:]) if not on[a+1] and b-a>12]; o=librosa.onset.onset_detect(y=y,sr=16000,hop_length=160,units="time"); io=np.diff(o); io=io[io<.6]
    sil=(d<-24)&(d>-55); S=abs(librosa.stft(y,n_fft=512,hop_length=160))[:, :len(d)]; br=20*np.log10((S[40:160][:,sil[:S.shape[1]]].mean()+1e-9)/(S[:, on[:S.shape[1]]].mean()+1e-9)) if sil.any() else 0
    print(os.path.basename(p),"dur %.1f"%(len(y)/16000),"| pitch med %.0f sd %.1f st"%(np.median(z),np.std(12*np.log2(z/np.median(z)))),"| pauses",[round(q,2) for q in gaps],"| rhythm variation %.2f"%(io.std()/io.mean()),"| loudness sd %.1f dB"%d[on].std(),"| breath in gaps %.0f dB"%br)
