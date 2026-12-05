"""Synthesise the 'A Lesson Begins' test dialogue. Usage: python3 make_test_voices.py KOKORO_DIR OUT_DIR"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
import lipsync
LINES = [("T", "Welcome. Today, we're going to explore something remarkable."),
         ("E", "Good morning, Professor!"),
         ("T", "Ah, right on time. Everything's ready, over there."),
         ("E", "Then let's begin.")]
kdir, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
lipsync.init(kdir)
res = []
for i, (s, t) in enumerate(LINES):
    f = f"{out}/line{i}.wav"
    dur, env, vis, ph = lipsync.synth(s, t, f)
    res.append({"spk": s, "text": t, "wav": f, "dur": round(dur, 3), "env": env, "vis": vis, "ph": ph})
    print(s, round(dur, 2), t, ph)
json.dump(res, open(f"{out}/lines.json", "w"))
