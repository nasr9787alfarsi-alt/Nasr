# narration takes, same narrator; exact script, vowel marks added only as pronunciation guidance
import sys,time,os,torch,numpy as np,soundfile as sf,inspect
NT=int(os.environ.get("NT","4")); torch.set_num_threads(NT)
if not hasattr(torch.jit,"script"): torch.jit.script=lambda f=None,*a,**k:f
from voxcpm import VoxCPM
m=VoxCPM.from_pretrained("openbmb/VoxCPM2",load_denoiser=False,**({"optimize":False} if "optimize" in inspect.signature(VoxCPM.from_pretrained).parameters else {}))
t=m.tts_model; t.float(); t.config.dtype="float32"
for q in(t.base_lm,t.residual_lm): q.setup_cache(1,2048,t.device,torch.float32)
torch.set_grad_enabled(False)
Q="natural Gulf Arabic woman, professional voice artist, warm, curious, precise clear Arabic articulation, every letter pronounced, unhurried, genuine emotion"
W="natural Gulf Arabic woman, professional voice artist, warm, calm, confident, precise clear Arabic articulation, every letter pronounced, unhurried, genuine emotion"
T={"A":(Q,"وين أقرب محطّة شحن؟ هل المحطّة متاحة؟ كم بتكلّفني؟ وكم بتاخذ وقت؟"),
"B":(W,"لَحْظَة... تخيّل، كلّ الإجابات في مكان واحد."),
"C":(W,"أقرب محطّة. المُتاحة، والمَشْغُولة. التَّكلِفة التَّقديريّة. والوَقْت المُتَوَقَّع."),
"D":(W,"لا تبحث عن محطّة الشَّحْن، اِعْرِف كلّ شيء قبل ما توصل!"),
"E":(W,"كلّ هذي الأسئلة... إجابتها في تطبيقنا. إنفينيتي ڤولت."),
"F":(Q,"وين أقرب محطّة شحن؟ هل المحطّة متاحة؟ كم بِتْكَلِّفْني؟ وكم بِتاخِذْ وَقْتْ؟"),
"G":(Q,"وين أقرب محطة شحن؟ هل المحطة متاحة؟ كم بتكلفني؟ وكم بِتاخُذْ وَقْت؟"),
"H":(W,"لا تَبْحَثْ عَنْ محطّة الشحن، اِعْرِفْ كلّ شيء قَبْل ما توصل!"),
"I":(W,"كلّ هٰذِي الأَسْئِلة... إجابَتُها في تَطْبيقِنا. إنفينيتي ڤولت."),
"J":(W,"كل هَذي الأسئلة... إجابتْها في تطبيقنا. إنفينيتي ڤولت."),
"b":(W,"لحظة من فضلك. لحظة! تخيّل، كل الإجابات في مكان واحد."),
"c":(W,"أقرب محطة. المتاحة، والمشغولة. التكلفة التقديرية. والوقت المتوقع للشحن."),
"d":(W,"لا تبحث عن محطة الشحن، اعرف كل شيء قبل ما توصل!")}
os.makedirs("tk",exist_ok=True)
for job in sys.argv[1:]:
    k,s=job.split(":")
    if os.path.exists(f"tk/{k}{s}.wav"): continue
    torch.manual_seed(int(s)); np.random.seed(int(s)); t0=time.time(); w=m.generate(text=f"({T[k][0]}){T[k][1]}",reference_wav_path="full/f_1.wav",cfg_value=2.0,inference_timesteps=14); sf.write(f"tk/{k}{s}.wav",w,m.tts_model.sample_rate); print("DONE",job,round(len(w)/m.tts_model.sample_rate,1),round(time.time()-t0),flush=True)
