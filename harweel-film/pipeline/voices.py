"""Synthesize every dialogue line with Piper and build the master timeline.

Usage: python3 voices.py VOICE_MODEL_DIR WORK_DIR
Writes WORK_DIR/vo/*.wav (48 kHz mono) and WORK_DIR/timeline.json
"""
import json, os, subprocess, sys, wave
import numpy as np
from script import SHOTS, VOICES, PACE, GAP

FPS = 30
SR = 48000
vdir, work = sys.argv[1], sys.argv[2]
os.makedirs(f"{work}/vo", exist_ok=True)


def synth(spk, text, out):
    raw = out + ".raw.wav"
    subprocess.run(["python3", "-m", "piper", "-m", f"{vdir}/{VOICES[spk]}.onnx",
                    "-f", raw, "--length-scale", str(PACE[spk]),
                    "--sentence-silence", "0.12"],
                   input=text.encode(), check=True, capture_output=True)
    # resample + gentle broadcast EQ/compression; slightly different tone per character
    eq = ("highpass=f=90,equalizer=f=180:t=q:w=1:g=2,equalizer=f=3500:t=q:w=1.2:g=2.5,"
          "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,"
          "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
          "silenceremove=start_periods=1:start_threshold=-45dB,areverse")
    if spk == "T":
        eq = "asetrate=22050*0.97,aresample=22050,atempo=1.0309," + eq  # a touch deeper/warmer
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", eq,
                    "-ar", str(SR), "-ac", "1", out], check=True)
    os.remove(raw)
    with wave.open(out) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    # per-frame RMS envelope -> mouth openness 0..1
    hop = SR // FPS
    n = len(a) // hop + 1
    env = np.array([np.sqrt(np.mean(a[i*hop:(i+1)*hop]**2) + 1e-9) for i in range(n)])
    env = np.clip((20*np.log10(env) + 42) / 26, 0, 1)
    return len(a) / SR, env.round(3).tolist()


t = 0.0
timeline = []
for sid, vis, lines, hold in SHOTS:
    shot = {"id": sid, "vis": vis, "start": round(t, 3), "lines": []}
    t += 0.35
    for k, (spk, text) in enumerate(lines):
        if spk is None:
            continue
        f = f"{work}/vo/{sid}_{k}.wav"
        dur, env = synth(spk, text, f)
        shot["lines"].append({"spk": spk, "text": text, "wav": f, "start": round(t, 3),
                              "dur": round(dur, 3), "env": env})
        t += dur + GAP
    t += hold
    shot["end"] = round(t, 3)
    timeline.append(shot)
    print(f"{sid:6s} {vis:14s} {shot['start']:7.2f} -> {shot['end']:7.2f}")

json.dump({"fps": FPS, "duration": round(t, 3), "shots": timeline}, open(f"{work}/timeline.json", "w"))
print("TOTAL", round(t, 2), "s")
