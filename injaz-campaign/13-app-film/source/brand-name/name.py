# finds errors in the brand name only; says nothing about how beautiful a take is. prints the sounds a phone recogniser hears, freely, without being told the word
import sys,os,glob,json,torch,librosa,numpy as np,warnings; warnings.filterwarnings("ignore"); torch.set_num_threads(3)
from transformers import Wav2Vec2ForCTC
d=glob.glob(os.path.expanduser("~/.cache/huggingface/hub/models--facebook--wav2vec2-xlsr-53-espeak-cv-ft/snapshots/*"))[0]
m=Wav2Vec2ForCTC.from_pretrained(d).eval(); V=json.load(open(d+"/vocab.json")); I={v:k for k,v in V.items()}; bl=m.config.pad_token_id
for p in sys.argv[1:] or sorted(glob.glob("nm/*.wav")):
    y=librosa.load(p,sr=16000)[0]; n=len(y)/16000; y=(y-y.mean())/(y.std()+1e-7); y=np.r_[np.zeros(3200),y,np.zeros(3200)].astype("f4")
    with torch.no_grad(): a=m(torch.tensor(y)[None]).logits[0].argmax(-1).tolist()
    o=[];l=None
    for t,c in enumerate(a):
        if c!=l and c!=bl: o.append((I[c],round(t*.02-.2,2)))
        l=c
    print(os.path.basename(p),f"{n:.1f}s"," ".join(x for x,_ in o),"| v at",[t for x,t in o if x=="v"][-1:],"end",o[-1][1] if o else None,flush=True)
