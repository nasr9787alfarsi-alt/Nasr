# stage 2: the film lines spoken in one continuous, relaxed take that continues from the chat (same person, same mood)
import sys,time,os,torch,numpy as np,soundfile as sf,inspect
torch.set_num_threads(4)
if not hasattr(torch.jit,"script"): torch.jit.script=lambda f=None,*a,**k:f
from voxcpm import VoxCPM
m=VoxCPM.from_pretrained("openbmb/VoxCPM2",load_denoiser=False,**({"optimize":False} if "optimize" in inspect.signature(VoxCPM.from_pretrained).parameters else {}))
t=m.tts_model; t.float(); t.config.dtype="float32"
for q in(t.base_lm,t.residual_lm): q.setup_cache(1,2048,t.device,torch.float32)
torch.set_grad_enabled(False)
from nat1_text import TX
T="لَحْظة... تخيّل، كل الإجابات في مكان واحد. ما تحتاج تدوّر، ولا تحتار. تعرف كل شيء، قبل ما توصل. كل هَذي الأسئلة... إجابتها في تطبيقنا. إنفينيتي ڤولت."
O="لَحْظة... تخيّل، كل الإجابات في مكان واحد."; Z="كل هَذي الأسئلة... إجابتها في تطبيقنا. إنفينيتي ڤولت."; M="ما تحتاج تدوّر، ولا تحتار. تِعْرِف كل شيء، قَبْل ما توصل."
for job in sys.argv[1:]: # reference clip : its text : seed
    c,k,s,w_=(job+":T").split(":")[:4]; torch.manual_seed(int(s)); np.random.seed(int(s)); t0=time.time()
    w=m.generate(text=dict(T=T,O=O,Z=Z,M=M)[w_],prompt_wav_path=f"nat/{c}.wav",prompt_text=TX[k],reference_wav_path=f"nat/{c}.wav",cfg_value=1.8,inference_timesteps=14); n=f"nat/{w_}_{c}_{s}.wav"; sf.write(n,w,m.tts_model.sample_rate); print("DONE",n,round(len(w)/m.tts_model.sample_rate,1),round(time.time()-t0),flush=True)
