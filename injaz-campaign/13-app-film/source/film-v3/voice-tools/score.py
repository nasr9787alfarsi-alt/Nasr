# compare every take with the intended sounds, word by word, by forced alignment on the espeak-phone model.
# gop = mean log-prob of the intended phone over its aligned frames, minus the best competitor there (0 = the model hears exactly the intended sound)
import sys,os,json,glob,torch,librosa,numpy as np,warnings; warnings.filterwarnings("ignore"); torch.set_num_threads(int(os.environ.get("NT","2")))
import torchaudio.functional as AF
from transformers import Wav2Vec2ForCTC,Wav2Vec2FeatureExtractor
d=glob.glob(os.path.expanduser("~/.cache/huggingface/hub/models--facebook--wav2vec2-xlsr-53-espeak-cv-ft/snapshots/*"))[0]
m=Wav2Vec2ForCTC.from_pretrained(d).eval(); V=json.load(open(d+"/vocab.json")); I={v:k for k,v in V.items()}; bl=m.config.pad_token_id
S={"A":"wen:w eː n|aqrab:a q r a b|mahattat:m a ħ a tˤ a t|shahn:ʃ a ħ n|hal:h a l|almahatta:a l m a ħ a tˤ a|mutaha:m u t aː ħ a|kam:k a m|btkallifni:b t k a l i f n iː|wakam:w a k a m|btakhudh:b t aː x u ð|waqt:w a q t",
"B":"lahza:l a ħ ðˤ a|takhayyal:t x a j a l|kull:k u l|alijabat:i l i dʒ aː b aː t|fi:f iː|makan:m a k aː n|wahid:w aː ħ i d",
"C":"aqrab:a q r a b|mahatta:m a ħ a tˤ a|almutaha:a l m u t aː ħ a|walmashghula:w a l m a ʃ ɣ uː l a|attaklifa:a t a k l i f a|attaqdiriyya:a t a q d iː r i j a|walwaqt:w a l w a q t|almutawaqqa3:a l m u t a w a q a ʕ",
"D":"la:l aː|tabhath:t a b ħ a θ|3an:ʕ a n|mahattat:m a ħ a tˤ a t|ashshahn:a ʃ a ħ n|i3rif:i ʕ r i f|kull:k u l|shay:ʃ a j|qabl:q a b l|ma:m a|tusal:t uː sˤ a l",
"E":"kull:k u l|hadhi:h aː ð i|alas'ila:a l a s ʔ i l a|ijabatha:i dʒ aː b a t h a|fi:f iː|tatbiqna:t a tˤ b iː q n a|infinity:ɪ n f ɪ n ɪ t i|volt:v oː l t"}
for a in "bcd": S[a]=S[a.upper()]
S["O"]=S["B"]; S["MID"]="ma:m a|tihtaj:t i ħ t aː j|tdawwar:t d a w i r|wala:w a l aː|tihtar:t i ħ t aː r|ta3rif:t i ʕ r i f|kull:k u l|shay:ʃ a j|qabl:q a b l|ma:m a|tusal:t uː sˤ a l"; S["Z"]=S["E"]; S["M"]=S["MID"]; S["T"]=S["B"]+"|"+S["MID"]+"|"+S["E"].replace("kull:","kull2:").replace("fi:","fi2:")
S["F"]=S["G"]=S["A"]; S["H"]=S["D"]; S["I"]=S["J"]=S["E"]
EQ={"tˤ":["tˤ","tʕ","t","d"],"ðˤ":["ðˤ","dˤ","ð","z","d"],"sˤ":["sˤ","s"],"eː":["eː","ei","eɪ","e","iː"],"oː":["oː","o","ɔ","oʊ","əʊ"],"ɣ":["ɣ","ʁ","r"],"r":["r","ɹ","ɾ","ʁ"],"a":["a","æ","ɐ","ʌ","ə","ɑ","ɛ","aː","e"],"aː":["aː","a","æ","ɑː","ɑ"],"i":["i","ɪ","iː","e","ə"],"iː":["iː","i"],"u":["u","ʊ","uː","o","ə"],"uː":["uː","u"],"q":["q","k"],"x":["x","χ","k"],"ɪ":["ɪ","i","iː","ə"],"θ":["θ","s","f"],"ð":["ð","z","d"],"v":["v","f"],"ħ":["ħ","h"],"ʕ":["ʕ"],"ʔ":["ʔ"],"dʒ":["dʒ","ʒ","ɟ"],"j":["j","i","iː"]}
# only true realisations count as right; the near-miss ones above are listed apart
STRICT={"ðˤ":["ðˤ","dˤ","ð"],"θ":["θ"],"ð":["ð"],"ħ":["ħ"],"q":["q"],"x":["x","χ"],"ɣ":["ɣ","ʁ"],"v":["v"]}
def run(f,key):
    y=librosa.load(f,sr=16000)[0]; y=(y-y.mean())/(y.std()+1e-7); y=np.r_[np.zeros(3200),y,np.zeros(3200)].astype("f4")
    with torch.no_grad(): L=m(torch.tensor(y)[None]).logits[0].log_softmax(-1)
    W=[w.split(":") for w in S[key].split("|")]; ph=[];own=[]
    for k,(n,p) in enumerate(W):
        for q in p.split(): ph.append(q);own.append(k)
    u=sorted(set(ph)); acc=[[V[z] for z in STRICT.get(q,EQ.get(q,[q])) if z in V] or [V[z] for z in EQ[q] if z in V] for q in u]
    # build a small matrix: blank + one column per intended phone class
    E=torch.stack([L[:,bl]]+[L[:,a].logsumexp(-1) for a in acc],1); tg=torch.tensor([[u.index(q)+1 for q in ph]]); al,_=AF.forced_align(E[None],tg,blank=0); al=al[0].tolist()
    nb=L.clone(); nb[:,bl]=-99; idx=-1;pr=0;fr=[[] for _ in ph]
    for t,c in enumerate(al):
        if c and c!=pr: idx+=1
        if c: fr[idx].append(t)
        pr=c
    out=[]
    for k,(n,_) in enumerate(W):
        g=[];x=[]
        for j,q in enumerate(ph):
            if own[j]==k: t=max(fr[j],key=lambda t:float(E[t,u.index(q)+1])); w=slice(max(0,t-1),t+2); s=float((E[w,u.index(q)+1]-nb[w].max(-1)[0]).max()); g.append(min(0,s)); x.append((q,round(s,1),I[int(nb[t].argmax())]))
        a,b=fr[own.index(k)][0]*.02-.2,fr[len(own)-1-own[::-1].index(k)][-1]*.02-.2+.02
        out.append((n,float(np.mean(g)),float(min(g)),a,b,[f"{q}→{h}({s})" for q,s,h in x if s<-1.5]))
    return out
if __name__=="__main__":
    for a in sys.argv[1:]:
        f,k=a.split("@"); o=run(f,k); print(f"{os.path.basename(f)} mean {np.mean([z[1] for z in o]):.2f} worst {min(z[2] for z in o):.1f} | "+" ".join(f"{z[0]}[{z[3]:.2f}-{z[4]:.2f}]{z[1]:.1f}"+("!"+",".join(z[5]) if z[5] else "") for z in o),flush=True)
