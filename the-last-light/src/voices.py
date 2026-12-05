"""Generate the two character voices for THE LAST LIGHT.

LUMI : Piper en_US-hfc_female, pitched +3 semitones (formants shifted) -> small, bright, young.
NOAH : Piper en_GB-alba, pitched +1 semitone (formants preserved) -> soft, lower than Lumi.

Each line is built from phrase fragments so pauses/hesitations are directed, not left to the TTS.
Outputs 48 kHz mono WAVs + a JSON with start times and a lip-sync envelope (24 fps).
"""
import json, os, subprocess, sys, wave
import numpy as np

VOICES = sys.argv[1]  # dir with .onnx models
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
TMP = os.path.join(OUT, "_tmp"); os.makedirs(TMP, exist_ok=True)
SR = 48000
FPS = 24

CAST = {
    "lumi": dict(model="en_US-hfc_female-medium", pitch=1.189, formant="shifted"),
    "noah": dict(model="en_GB-alba-medium", pitch=1.06, formant="preserved"),
}

# (id, speaker, start_sec, [(text, length_scale, noise_w, pause_after)], extra ffmpeg filter)
LINES = [
    ("l1", "lumi", 5.75, [("Hey...", 1.25, 0.8, 0.38), ("are you okay?", 1.08, 0.8, 0)], ""),
    ("n1", "noah", 9.85, [("I...", 1.35, 1.0, 0.30), ("I can't find my way home.", 1.22, 1.0, 0)],
     "vibrato=f=5.5:d=0.18"),
    ("l2", "lumi", 14.45, [("Don't worry.", 1.1, 0.8, 0.30), ("I'll help you.", 1.08, 0.8, 0)], ""),
    ("n2", "noah", 22.55, [("But...", 1.25, 0.9, 0.22), ("your light is fading!", 1.08, 0.9, 0)],
     "vibrato=f=5:d=0.08"),
    ("l3", "lumi", 25.55, [("Then let's make it count.", 1.12, 0.8, 0)], ""),
    ("n3", "noah", 36.0, [("You brought me home...", 1.28, 0.8, 0)], ""),
    ("l4", "lumi", 39.75, [("That's what light", 1.32, 0.9, 0.12), ("is for.", 1.35, 0.9, 0)],
     "vibrato=f=4:d=0.06,volume=0.85"),
]


def read_wav(p):
    w = wave.open(p)
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return x, w.getframerate()


def write_wav(p, x, sr=SR):
    x = np.clip(x, -1, 1)
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def trim(x, thr=0.008):
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        return x
    a = max(0, idx[0] - int(0.01 * SR)); b = min(len(x), idx[-1] + int(0.04 * SR))
    return x[a:b]


def breath(dur, amp):
    """Soft inhale: band-limited noise with a swell envelope."""
    n = int(dur * SR)
    rng = np.random.default_rng(7)
    noise = rng.standard_normal(n)
    spec = np.fft.rfft(noise)
    f = np.fft.rfftfreq(n, 1 / SR)
    spec *= np.exp(-((f - 1800) / 1400) ** 2)
    b = np.fft.irfft(spec, n)
    b /= np.abs(b).max() + 1e-9
    env = np.sin(np.linspace(0, np.pi, n)) ** 1.5
    return b * env * amp


meta = []
for lid, spk, start, frags, extra in LINES:
    c = CAST[spk]
    pieces = []
    for i, (text, ls, nw, pause) in enumerate(frags):
        raw = os.path.join(TMP, f"{lid}_{i}_raw.wav")
        subprocess.run([sys.executable, "-m", "piper", "-m", os.path.join(VOICES, c["model"] + ".onnx"),
                        "-f", raw, "--length-scale", str(ls), "--noise-w-scale", str(nw),
                        "--noise-scale", "0.62"], input=text.encode(), check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        proc = os.path.join(TMP, f"{lid}_{i}.wav")
        af = (f"aresample={SR},rubberband=pitch={c['pitch']}:formant={c['formant']}:pitchq=quality,"
              "highpass=f=90,equalizer=f=3200:t=q:w=1.2:g=2.5,equalizer=f=250:t=q:w=1:g=-2")
        if spk == "lumi":
            af += ",equalizer=f=6000:t=q:w=1:g=2"
        if extra:
            af += "," + extra
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", af, "-ar", str(SR), "-ac", "1", proc],
                       check=True)
        x, _ = read_wav(proc)
        pieces.append(trim(x))
        if pause:
            pieces.append(np.zeros(int(pause * SR), np.float32))
    pre = breath(0.32, 0.035 if spk == "lumi" else 0.03)
    if lid in ("l4", "n1"):
        pre = breath(0.42, 0.06)  # exhausted / shaky inhale
    gap = np.zeros(int(0.06 * SR), np.float32)
    y = np.concatenate([pre, gap] + pieces).astype(np.float32)
    y /= np.abs(y).max() + 1e-9
    y *= 0.89
    write_wav(os.path.join(OUT, f"{lid}.wav"), y)
    real_start = start - (len(pre) + len(gap)) / SR  # speech itself begins at `start`
    # lip-sync envelope at FPS (speech only: zero during the breath)
    hop = SR // FPS
    env = []
    for k in range(0, len(y), hop):
        seg = y[k:k + hop]
        v = float(np.sqrt((seg ** 2).mean()))
        env.append(v)
    env = np.array(env)
    env[: int((len(pre) + len(gap)) / hop)] = 0
    env = np.clip(env / (np.percentile(env[env > 0], 90) + 1e-9), 0, 1.2)
    env = np.convolve(env, [0.25, 0.5, 0.25], "same")
    meta.append(dict(id=lid, speaker=spk, start=round(real_start, 3), speech_start=start,
                     dur=round(len(y) / SR, 3), env=[round(float(v), 3) for v in env]))
    print(f"{lid} {spk} start {real_start:.2f}  dur {len(y)/SR:.2f}  ends {real_start+len(y)/SR:.2f}")

with open(os.path.join(OUT, "dialogue.json"), "w") as f:
    json.dump(meta, f)
