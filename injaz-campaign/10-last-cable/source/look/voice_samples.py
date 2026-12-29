"""Voice samples A/B/C: VoxCPM2 (Apache-2.0), original synthetic voices, same script for all. Run in a venv with voxcpm; usage: python voice_samples.py C:21"""
import sys,time,os,torch,numpy as np,soundfile as sf,inspect
torch.set_num_threads(4)
if not hasattr(torch.jit,"script"): torch.jit.script=lambda f=None,*a,**k:f
from voxcpm import VoxCPM
m=VoxCPM.from_pretrained("openbmb/VoxCPM2",load_denoiser=False,**({"optimize":False} if "optimize" in inspect.signature(VoxCPM.from_pretrained).parameters else {}))
t=m.tts_model; t.float(); t.config.dtype="float32"
for q in(t.base_lm,t.residual_lm): q.setup_cache(1,2048,t.device,torch.float32)
torch.set_grad_enabled(False)
SCRIPT="ماذا لو أصبحَ شحنُ سيارتِك... بلا أسلاك؟ مِن ضوءِ الشمس... تبدأُ الطاقة. تُخزَّن، لتكونَ جاهزةً للاستخدام. وعبرَ الحثِّ الكهرومغناطيسي، تنتقلُ الطاقةُ لاسلكيًّا، من منصّةِ الشحن... إلى السيارة. تقنيةٌ تفتحُ آفاقًا جديدةً للشحنِ الذكي. إنفينيتي فولت. طاقةُ الشمس... بلا أسلاك."
STY={
"A":"deep, calm, elegant and powerful cinematic narrator, slow pace, dramatic pauses",
"B":"energetic, dynamic, inspiring, engaging, lively pace, controlled excitement",
"C":"deep, confident, passionate, emotionally engaged, building energy, strong presence, expressive"}
os.makedirs("h",exist_ok=True)
for job in sys.argv[1:]:
    k,s=job.split(":"); torch.manual_seed(int(s)); np.random.seed(int(s)); t=time.time()
    w=m.generate(text=f"({STY[k]}){SCRIPT}",reference_wav_path=f"x4/own{k}.wav",cfg_value=float(os.environ.get("CFG","2.0")),inference_timesteps=int(os.environ.get("ST","10")))
    sr=m.tts_model.sample_rate; sf.write(f"h/{k}_{s}.wav",w,sr); print('DONE',k,s,round(len(w)/sr,1),"s audio, took",round(time.time()-t),flush=True)
