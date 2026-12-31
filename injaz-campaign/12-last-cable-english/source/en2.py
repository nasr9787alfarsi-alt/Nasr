# original voices cast from a written description only; no recording of any person is given to the engine
import sys,time,os,torch,numpy as np,soundfile as sf,inspect
NT=int(os.environ.get("NT","2")); torch.set_num_threads(NT)
if not hasattr(torch.jit,"script"): torch.jit.script=lambda f=None,*a,**k:f
from voxcpm import VoxCPM
m=VoxCPM.from_pretrained("openbmb/VoxCPM2",load_denoiser=False,**({"optimize":False} if "optimize" in inspect.signature(VoxCPM.from_pretrained).parameters else {}))
t=m.tts_model; t.float(); t.config.dtype="float32"
for q in(t.base_lm,t.residual_lm): q.setup_cache(1,2048,t.device,torch.float32)
torch.set_grad_enabled(False)
T="What if you could charge your car... without a cable? It all begins with sunlight. Stored, and ready when you need it. Then, through electromagnetic induction, power moves wirelessly, from the platform to your car! Technology that opens new horizons, for smart charging! Infinity Volt. Solar power... no cable."
ST={"c":"elegant, confident, inspiring, warm rich voice, genuine emotion, smooth connected speech, expressive intonation, unhurried cinematic brand film narration","a":"elegant, confident, inspiring, genuine excitement, natural breathing, smooth connected speech, expressive intonation, clear articulation","b":"warm rich low voice, confident, cinematic, intimate, genuine emotion, natural breathing, smooth connected speech, expressive intonation, fluent native English"}
R={"a":"w/f_1.wav","b":"full/f_1.wav","c":"full/f_1.wav"}
for job in sys.argv[1:]:
    k,s=job.split(":"); torch.manual_seed(int(s)); np.random.seed(int(s)); t0=time.time(); w=m.generate(text=f"({ST[k]}){T}",reference_wav_path=R[k],cfg_value=2.0,inference_timesteps=14); sf.write(f"en/{k}{s}.wav",w,m.tts_model.sample_rate); print("DONE",job,round(len(w)/m.tts_model.sample_rate,1),round(time.time()-t0),flush=True)
