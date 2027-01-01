# the same narrator (voice B) in simple spoken Standard Arabic. stage c: a relaxed chat; stage s: the film lines continuing from that chat
import sys,time,os,torch,numpy as np,soundfile as sf,inspect
torch.set_num_threads(4)
if not hasattr(torch.jit,"script"): torch.jit.script=lambda f=None,*a,**k:f
from voxcpm import VoxCPM
m=VoxCPM.from_pretrained("openbmb/VoxCPM2",load_denoiser=False,**({"optimize":False} if "optimize" in inspect.signature(VoxCPM.from_pretrained).parameters else {}))
t=m.tts_model; t.float(); t.config.dtype="float32"
for q in(t.base_lm,t.residual_lm): q.setup_cache(1,2048,t.device,torch.float32)
torch.set_grad_enabled(False); from fus_text import C,TX,SC
def save(n,w,t0): sf.write(n,w,m.tts_model.sample_rate); print("DONE",n,round(len(w)/m.tts_model.sample_rate,1),round(time.time()-t0),flush=True)
for job in sys.argv[1:]:
    p=job.split(":"); s=int(p[-1]); torch.manual_seed(s); np.random.seed(s); t0=time.time()
    if p[0]=="c": save(f"fus/c{p[1]}_{s}.wav",m.generate(text=f"({C}){TX[p[1]]}",cfg_value=2.,inference_timesteps=14,reference_wav_path="nat/d1_1.wav"),t0)
    else: r=f"fus/c{p[1]}.wav"; save(f"fus/{p[2]}_{p[1]}_{s}.wav",m.generate(text=SC[p[2]],prompt_wav_path=r,prompt_text=TX[p[1][0]],reference_wav_path=r,cfg_value=1.8,inference_timesteps=14),t0)
