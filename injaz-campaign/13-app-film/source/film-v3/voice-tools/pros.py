# delivery measures per take (diagnostics only): pace, pitch movement, sentence-final pitch and fade, pauses, similarity to the original narrator
import sys,os,glob,numpy as np,librosa,warnings; warnings.filterwarnings("ignore")
def feat(y,sr=16000):
    f,v,c=librosa.pyin(y,fmin=110,fmax=420,sr=sr,frame_length=1024,hop_length=160); e=librosa.feature.rms(y=y,frame_length=512,hop_length=160)[0]; n=min(len(f),len(e)); return f[:n],v[:n],20*np.log10(e[:n]/e.max()+1e-5)
def timbre(y): m=librosa.feature.mfcc(y=y,sr=16000,n_mfcc=20,hop_length=160); e=librosa.feature.rms(y=y,hop_length=160)[0]; n=min(m.shape[1],len(e)); return m[1:,:n][:,e[:n]>.1*e.max()].mean(1)
R=timbre(librosa.load("ap/old_g1.wav",sr=16000)[0])
for p in sys.argv[1:]:
    y=librosa.load(p,sr=16000)[0]; f,v,e=feat(y); on=e>-32; i=np.where(on)[0]; seg=[];s=i[0];q=i[0]
    for k in i[1:]:
        if k-q>22: seg.append((s,q)); s=k
        q=k
    seg.append((s,q)); o=[]
    for a,b in seg:
        z=f[a:b+1]; z=z[~np.isnan(z)]
        if len(z)<8: o.append(f"{a/100:.2f}-{b/100:.2f} (unvoiced)"); continue
        st=lambda x:12*np.log2(x); t=z[-max(4,len(z)//5):]; o.append(f"{a/100:.2f}-{b/100:.2f} med{np.median(z):.0f} rng{st(np.percentile(z,93))-st(np.percentile(z,7)):.0f} end{st(t.mean())-st(np.median(z)):+.0f}")
    print(os.path.basename(p),f"timbre distance {np.linalg.norm(timbre(y)-R):.0f} |"," ; ".join(o),flush=True)
