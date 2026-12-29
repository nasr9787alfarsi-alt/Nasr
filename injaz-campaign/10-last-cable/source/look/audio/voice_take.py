import sys,time,os,torch,numpy as np,soundfile as sf,inspect
torch.set_num_threads(4)
if not hasattr(torch.jit,"script"): torch.jit.script=lambda f=None,*a,**k:f
from voxcpm import VoxCPM
m=VoxCPM.from_pretrained("openbmb/VoxCPM2",load_denoiser=False,**({"optimize":False} if "optimize" in inspect.signature(VoxCPM.from_pretrained).parameters else {}))
t=m.tts_model; t.float(); t.config.dtype="float32"
for q in(t.base_lm,t.residual_lm): q.setup_cache(1,2048,t.device,torch.float32)
torch.set_grad_enabled(False)
T="ماذا لو أصبح شحن سيارتك، بلا أسلاك؟ من ضوء الشمس، تبدأ الطاقة. تُخزَّن، لتكون جاهزة للاستخدام. وعبر الحث الكهرومغناطيسي، تنتقل الطاقة لا سِلكيًّا، من منصة الشحن إلى السيارة. تقنية تفتح آفاقًا جديدة للشحن الذكي! إنفينيتي ڤولْت. طاقة الشمس، بلا أسلاك."
E="What if charging your car... needed no cables at all? Imagine it! You simply park, and the energy finds you. This is the future we believe in, and it starts today."
ST="warm, sincere, confident and passionate, natural conversational rhythm, genuinely excited, inspiring"
for job in sys.argv[1:]:
    k,s=job.split(":"); torch.manual_seed(int(s)); np.random.seed(int(s)); t0=time.time()
    if k=="s": a=dict(text=f"({ST}){T}",reference_wav_path="e/b_1.wav")
    if k=="r": a=dict(text=T,reference_wav_path="e/b_1.wav")
    if k=="p": a=dict(text=T,prompt_wav_path="e/b_1.wav",prompt_text=E,reference_wav_path="e/b_1.wav")
    w=m.generate(cfg_value=2.0,inference_timesteps=14,**a); sf.write(f"two/{k}_{s}.wav",w,m.tts_model.sample_rate); print("DONE",job,round(len(w)/48000,1),round(time.time()-t0),flush=True)
