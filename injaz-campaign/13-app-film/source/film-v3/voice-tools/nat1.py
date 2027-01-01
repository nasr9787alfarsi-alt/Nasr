# stage 1: the narrator chatting, unscripted, to capture a relaxed performance
import sys,time,os,torch,numpy as np,soundfile as sf,inspect
torch.set_num_threads(4)
if not hasattr(torch.jit,"script"): torch.jit.script=lambda f=None,*a,**k:f
from voxcpm import VoxCPM
m=VoxCPM.from_pretrained("openbmb/VoxCPM2",load_denoiser=False,**({"optimize":False} if "optimize" in inspect.signature(VoxCPM.from_pretrained).parameters else {}))
t=m.tts_model; t.float(); t.config.dtype="float32"
for q in(t.base_lm,t.residual_lm): q.setup_cache(1,2048,t.device,torch.float32)
torch.set_grad_enabled(False); os.makedirs("nat",exist_ok=True)
C="Gulf Arab woman in her early thirties chatting with a close friend, relaxed, warm, soft smile in her voice, spontaneous, natural breaths, uneven conversational rhythm, intimate close microphone, not an announcer"
TX={"1":"إي والله، أمس كنت راجعة البيت، والبطارية شوي وتخلص... وقعدت أفكّر، وين أروح الحين؟ بعدين قلت لنفسي، لا تخافين، أكيد في محطة قريبة.",
"2":"تدري شو أحلى شي؟ إنك ما تشيل هم. يعني، تطلع من بيتك وأنت مرتاح، وكل شي واضح قدّامك... بس كذا، بكل بساطة."}
for job in sys.argv[1:]:
    k,s=job.split(":"); torch.manual_seed(int(s)); np.random.seed(int(s)); t0=time.time(); r=dict(reference_wav_path="full/f_1.wav") if k[0]=="s" else {}
    w=m.generate(text=f"({C}){TX[k[1]]}",cfg_value=float(k[2:] or 2)/ (10 if k[2:] else 1),inference_timesteps=14,**r); sf.write(f"nat/{k}_{s}.wav",w,m.tts_model.sample_rate); print("DONE",job,round(len(w)/m.tts_model.sample_rate,1),round(time.time()-t0),flush=True)
