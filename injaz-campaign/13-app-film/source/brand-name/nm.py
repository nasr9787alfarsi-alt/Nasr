# new takes of the brand name by the same narrator (voice B), written in English so that English sounds are used
import re
src=open("fus.py").read(); exec(src[:src.index("def save(")].replace("from fus_text import C,TX,SC",""))
R="fus/c1_2.wav"; S="Arab woman in her early thirties, speaking clear international English, warm, confident, calm, proud, close microphone"
T={"a":"Infinity Volt.","b":"This is Infinity Volt.","c":"Our name is easy to remember. Infinity Volt.","d":f"({S})Infinity Volt.","e":f"({S})The future of charging starts here. Infinity Volt.","f":f"({S})We are a student company from Oman, and our name is... Infinity Volt."}
T.update(v=f"({S})The future of charging starts here. Infinity Vault.",g="This is Infinity Vohlt.",h=f"({S})This is Infinity Voalt.",i=f"({S})Infinity Vohlt.",j=f"({S})One bolt, one jolt, one volt. Infinity Volt.",k=f"({S})The future of charging starts here. Infinity Vohlt.",l="This is... Infinity Volt.",m=f"({S})Drive further, with confidence. Infinity Volt.",n=f"({S})The road is yours, and so is the energy. Infinity Volt.")
for job in sys.argv[1:]:
    k,s=job.split(":"); s=int(s); n=f"nm/{k}_{s}.wav"
    if os.path.exists(n): continue
    torch.manual_seed(s); np.random.seed(s); t0=time.time(); w=m.generate(text=T[k],reference_wav_path=R,cfg_value=2.,inference_timesteps=14); sf.write(n,w,m.tts_model.sample_rate); print("DONE",n,round(len(w)/m.tts_model.sample_rate,1),round(time.time()-t0),flush=True)
