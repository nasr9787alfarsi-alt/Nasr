# original voices cast from a written description only; no recording of any person is given to the engine
import sys,time,os,torch,numpy as np,soundfile as sf,inspect
NT=int(os.environ.get("NT","2")); torch.set_num_threads(NT)
if not hasattr(torch.jit,"script"): torch.jit.script=lambda f=None,*a,**k:f
from voxcpm import VoxCPM
m=VoxCPM.from_pretrained("openbmb/VoxCPM2",load_denoiser=False,**({"optimize":False} if "optimize" in inspect.signature(VoxCPM.from_pretrained).parameters else {}))
t=m.tts_model; t.float(); t.config.dtype="float32"
for q in(t.base_lm,t.residual_lm): q.setup_cache(1,2048,t.device,torch.float32)
torch.set_grad_enabled(False)
T="ماذا لو أصبح شحن سيارتك بلا أسلاك؟ من ضوء الشمس تبدأ الطاقة. تُخزَّن لتكون جاهزة للاستخدام. وعبر الحثّ الكهرومغناطيسي، تنتقل الطاقة لا سِلكيًّا من منصة الشحن إلى السيارة! تقنية تفتح آفاقًا جديدة للشحن الذكي! إنفينيتي ڤولْت. طاقة الشمس، بلا أسلاك!"
ST={"e":"warm, sincere excitement, smiling, natural breathing, smooth connected speech, clear articulation","f":"elegant, confident, inspiring, genuine excitement, natural breathing, smooth connected speech, expressive intonation, clear articulation"}
for job in sys.argv[1:]:
    k,s=job.split(":"); torch.manual_seed(int(s)); np.random.seed(int(s)); t0=time.time(); w=m.generate(text=f"({ST[k]}){T}",reference_wav_path=f"w/{k}_1.wav",cfg_value=2.0,inference_timesteps=14); sf.write(f"full/{k}_{s}.wav",w,m.tts_model.sample_rate); print("DONE",job,round(len(w)/48000,1),round(time.time()-t0),flush=True)
