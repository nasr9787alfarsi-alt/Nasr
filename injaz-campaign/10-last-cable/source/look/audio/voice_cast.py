# original voices cast from a written description only; no recording of any person is given to the engine
import sys,time,os,torch,numpy as np,soundfile as sf,inspect
NT=int(os.environ.get("NT","2")); torch.set_num_threads(NT)
if not hasattr(torch.jit,"script"): torch.jit.script=lambda f=None,*a,**k:f
from voxcpm import VoxCPM
m=VoxCPM.from_pretrained("openbmb/VoxCPM2",load_denoiser=False,**({"optimize":False} if "optimize" in inspect.signature(VoxCPM.from_pretrained).parameters else {}))
t=m.tts_model; t.float(); t.config.dtype="float32"
for q in(t.base_lm,t.residual_lm): q.setup_cache(1,2048,t.device,torch.float32)
torch.set_grad_enabled(False)
T="ماذا لو أصبح شحن سيارتك، بلا أسلاك؟ تقنية تفتح آفاقًا جديدة، للشحن الذكي! إنفينيتي ڤولْت. طاقة الشمس، بلا أسلاك!"
D={"e":"A warm charismatic Arab woman in her thirties, professional commercial voice actress, clear and bright, sincere excitement, smiling, natural breathing, expressive intonation, speaking to a friend with real enthusiasm",
"f":"Female Arabic brand film narrator, elegant, confident, warm rich voice, inspiring, genuine emotion, smooth connected speech, natural and human",
"g":"امرأة عربية، معلقة إعلانات محترفة، صوت دافئ وواضح وواثق، حماس صادق، أداء طبيعي ومعبر كأنها تتحدث مع صديق",
"h":"Young Arab man, natural friendly clear voice, sincere excitement, smiling, speaking like a real person sharing amazing news, natural breaths, lively melody",
"a":"A charismatic Arab man in his late thirties, professional TV commercial announcer, strong projected chest voice, warm and bright, thrilled and smiling, big rising and falling melody, stretches the important words",
"b":"Arabic advertising voice-over artist, male, confident and proud, energetic, passionate, very expressive intonation, building excitement, full resonant warm voice",
"c":"Male car commercial narrator, powerful, enthusiastic, inspiring, dynamic pitch, dramatic emphasis, smooth connected delivery, warm rich voice",
"d":"رجل عربي، معلق إعلانات تلفزيونية محترف، صوت دافئ قوي وواثق، متحمس جدًا وملهم، أداء معبر ونبرة صاعدة وهابطة"}
for job in sys.argv[1:]:
    k,s,c=job.split(":"); torch.manual_seed(int(s)); np.random.seed(int(s)); t0=time.time(); w=m.generate(text=f"({D[k]}){T}",cfg_value=float(c),inference_timesteps=10); sf.write(f"w/{k}_{s}.wav",w,m.tts_model.sample_rate); print("DONE",job,round(len(w)/48000,1),round(time.time()-t0),flush=True)
