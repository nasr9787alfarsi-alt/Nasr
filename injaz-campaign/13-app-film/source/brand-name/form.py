# the vowel of VOLT: loudest-pole resonances averaged over the vowel, start third and end third. 'oh' = low F1 falling; 'aw' (vault) = high F1
import sys,re,librosa,numpy as np,parselmouth
for l in sys.stdin:
    n=l.split()[0]; q=re.findall(r"\[([\d.]+)\]",l)
    if not q: continue
    t=float(q[0]); s=parselmouth.Sound("nm/"+n); F=s.to_formant_burg(.005,5,5500,.03,50); g=lambda k,a,b:np.nanmedian([F.get_value_at_time(k,x) for x in np.linspace(a,b,10)])
    print(n,"F1 %.0f>%.0f F2 %.0f>%.0f"%(g(1,t+.06,t+.10),g(1,t+.14,t+.18),g(2,t+.06,t+.10),g(2,t+.14,t+.18)))
