"""Original score + sound design + dialogue mix, all synthesised (no third-party audio).

Usage: python3 audio.py WORK OUT.wav
"""
import json, sys, wave
import numpy as np
from scipy.signal import butter, lfilter, sosfilt

WORK, OUT = sys.argv[1], sys.argv[2]
SR = 48000
TL = json.load(open(f"{WORK}/timeline.json"))
DUR = TL["duration"] + 0.5
N = int(DUR * SR)
rng = np.random.default_rng(3)
S = {s["vis"]: s for s in TL["shots"]}


def lp(x, f, o=2):
    return sosfilt(butter(o, f / (SR / 2), "low", output="sos"), x)


def hp(x, f, o=2):
    return sosfilt(butter(o, f / (SR / 2), "high", output="sos"), x)


def bp(x, f1, f2, o=2):
    return sosfilt(butter(o, [f1 / (SR / 2), f2 / (SR / 2)], "band", output="sos"), x)


def env(n, a, r):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    if na:
        e[:na] = np.linspace(0, 1, na) ** 2
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e


def add(buf, start, sig, gain=1.0):
    i = int(start * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    if buf.ndim == 2:
        buf[i:j] += sig[: j - i, None] * gain if sig.ndim == 1 else sig[: j - i] * gain
    else:
        buf[i:j] += sig[: j - i] * gain


def note(m):
    return 440 * 2 ** ((m - 69) / 12)


def saw(f, n, det=0.0):
    t = np.arange(n) / SR
    out = np.zeros(n)
    for d in (-det, 0, det):
        ph = (t * f * (1 + d) + rng.random()) % 1
        out += 2 * ph - 1
    return out / 3


def pad(chord, dur, bright=900, gain=0.12):
    n = int(dur * SR)
    x = sum(saw(note(m), n, 0.004) for m in chord) / len(chord)
    x = lp(x, bright, 2)
    return x * env(n, min(1.5, dur / 3), min(1.8, dur / 3)) * gain


def pluck(m, dur=1.2, gain=0.1):
    n = int(dur * SR); t = np.arange(n) / SR
    f = note(m)
    x = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t))
    return x * np.exp(-t * 4.5) * env(n, 0.004, 0.05) * gain


def kick(gain=0.5):
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 42 + 70 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * gain


def boom(gain=0.7, dur=2.5):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 30 + 50 * np.exp(-t * 6)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6)
    nz = lp(rng.standard_normal(n), 300) * np.exp(-t * 5) * 0.6
    return (x + nz) * gain


def whoosh(dur=1.4, gain=0.5, up=False):
    n = int(dur * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n)
    out = np.zeros(n); seg = 2048
    for i in range(0, n, seg):
        k = i / n
        fc = 300 + 5000 * (k if up else (1 - k))
        out[i:i + seg] = bp(x[i:i + seg + 0], max(80, fc * 0.5), min(20000, fc * 1.5), 1)[: len(out[i:i + seg])]
    sh = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2
    return out * sh * gain


def blip(f=1320, gain=0.06):
    n = int(0.09 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 45) * gain


music = np.zeros(N)
sfx = np.zeros(N)
amb = np.zeros(N)

# ---------------- score: sections follow the edit ----------------
Dm, Bb, F, C, Gm, A = [50, 57, 62, 65], [46, 58, 62, 65], [53, 57, 60, 65], [48, 55, 60, 64], [43, 55, 58, 62], [45, 57, 61, 64]
Dsus = [50, 57, 62, 64]
sec = lambda v: (S[v]["start"], S[v]["end"])

# 1) Mystery: low drone + sparse high bell
a, _ = sec("aerial"); b = S["reveal"]["end"]
add(music, a, pad([38, 45, 50], b - a + 2, 500, 0.16))
for k, m in enumerate([74, 77, 81, 76, 74, 69]):
    add(music, a + 1 + k * 2.6, pluck(m, 2.5, 0.05))

# 2) Meet: warm progression
a = S["meet_teacher"]["start"]; b = S["meet_talk"]["end"]
prog = [Dm, Bb, F, C]
cl = (b - a) / 8
for k in range(8):
    add(music, a + k * cl, pad(prog[k % 4], cl + 1.5, 1100, 0.10))
for k in range(int((b - a) / 0.5)):
    ch = prog[int(k * 0.5 / cl) % 4]
    add(music, a + k * 0.5, pluck(ch[(k % 3) + 1] + 12, 0.9, 0.035))

# 3) Geology: deep, slow, wonder
a = S["geo_block"]["start"]; b = S["cluster"]["end"]
prog = [Dsus, Gm, Bb, A]
cl = (b - a) / 6
for k in range(6):
    add(music, a + k * cl, pad(prog[k % 4], cl + 2, 800, 0.12))

# 4) Challenge: tension ostinato + pulse
a = S["pores"]["start"]; b = S["bar10"]["end"]
add(music, a, pad([38, 45, 48, 53], b - a + 1.5, 600, 0.12))
bpm = 92; beat = 60 / bpm
k = 0
while a + k * beat / 2 < b:
    tt = a + k * beat / 2
    add(music, tt, pluck([62, 65, 62, 69, 62, 65, 62, 68][k % 8], 0.45, 0.04))
    if k % 2 == 0:
        add(music, tt, kick(0.22 if k % 4 == 0 else 0.12))
    k += 1

# 5) Solution: opening up, arpeggios
a = S["inject_a"]["start"]; b = S["bar30"]["end"]
prog = [F, C, Dm, Bb]
cl = (b - a) / 6
for k in range(6):
    add(music, a + k * cl, pad(prog[k % 4], cl + 1.5, 1500, 0.10))
for k in range(int((b - a) / 0.25)):
    ch = prog[int(k * 0.25 / cl) % 4]
    add(music, a + k * 0.25, pluck(ch[k % 4] + 12, 0.6, 0.03))

# 6) Industrial story: driving pulse
a = S["drive"]["start"]; b = S["map_176"]["end"]
prog = [Dm, Bb, F, C]
cl = (b - a) / 8
for k in range(8):
    add(music, a + k * cl, pad(prog[k % 4], cl + 1.5, 1300, 0.09))
k = 0; beat = 60 / 100
while a + k * beat / 2 < b:
    tt = a + k * beat / 2
    ch = prog[int((tt - a) / cl) % 4]
    add(music, tt, pluck(ch[k % 4] + 12, 0.5, 0.03))
    if k % 2 == 0:
        add(music, tt, kick(0.16))
    k += 1

# 7) Results + finale: swell and resolve to D major
a = S["counter54"]["start"]; b = S["logo"]["end"]
add(music, a, pad([50, 57, 62, 65, 69], S["counter54"]["end"] - a + 1, 1600, 0.12))
f0 = S["finale"]["start"]
for k, ch in enumerate([Bb, F, C, [50, 57, 62, 66, 69]]):
    add(music, f0 + k * 2.7, pad(ch, 4.2 if k < 3 else (b - f0 - 8.1), 1700, 0.13))
for k in range(int((S["finale"]["end"] - f0) / 0.3)):
    add(music, f0 + k * 0.3, pluck([62, 66, 69, 74][k % 4] + 12, 0.8, 0.025))
add(music, S["logo"]["start"] + 0.1, pad([50, 57, 62, 66, 69, 74], 4.0, 2200, 0.12))

# ---------------- sound design ----------------
def wind(a, b, gain=0.05):
    n = int((b - a) * SR)
    x = bp(rng.standard_normal(n), 200, 1400, 2)
    m = 0.6 + 0.4 * np.sin(np.arange(n) / SR * 0.7) * np.sin(np.arange(n) / SR * 0.23)
    add(amb, a, x * m * env(n, 1.0, 1.0) * gain)


for v in ("aerial", "dive", "meet_teacher", "meet_arrive", "meet_talk", "finale"):
    wind(S[v]["start"], S[v]["end"] + 0.4, 0.05)
for v in ("drive", "rhip", "h2s"):
    a, b = sec(v); n = int((b - a) * SR); t = np.arange(n) / SR
    hum = (np.sin(2 * np.pi * 100 * t) * 0.3 + lp(rng.standard_normal(n), 400)) * env(n, 0.5, 0.5)
    add(amb, a, hum * 0.04)
# whoosh into the ground, flash, title boom
add(sfx, S["dive"]["end"] - 1.3, whoosh(1.6, 0.35))
add(sfx, S["reveal"]["start"] + 0.05, boom(0.45, 2.0))
add(sfx, S["reveal"]["start"] + 3.2, boom(0.55, 3.0))
add(sfx, S["reveal"]["start"] + 3.0, whoosh(0.8, 0.15, up=True))
# truck
for (a, d) in ((S["meet_arrive"]["start"], 3.0), (S["drive"]["start"], S["drive"]["end"] - S["drive"]["start"])):
    n = int(d * SR); t = np.arange(n) / SR
    eng = lp(saw(48, n, 0.01) + 0.5 * rng.standard_normal(n), 260) * env(n, 0.4, 0.8)
    add(sfx, a, eng * 0.12)
add(sfx, S["meet_arrive"]["end"] - 0.6, blip(220, 0.08))  # door
# UI blips for labels / chips
for v, ts in (("geo_block", [0.3, 0.7, 1.2, 1.6, 2.0]), ("reveal", [1.6, 2.2]), ("cluster", [0.4, 1.1, 1.8, 2.5]),
              ("pores", [0.2]), ("pressure", [0.0]), ("h2s", [0.0, 0.8]), ("bar10", [0.2, 0.4]),
              ("bar30", [0.3, 1.5]), ("drive", [0.6]), ("rhip", [0.5]), ("inject_a", [0.3, 1.0, 2.4]),
              ("inject_b", [0.4]), ("counter54", [0.2])):
    for x in ts:
        add(sfx, S[v]["start"] + x, blip(1320 if x else 990, 0.05))
# number impacts
add(sfx, S["geo_time"]["start"] + 3.4, boom(0.35, 2.0))
add(sfx, S["pressure"]["start"] + 2.6, boom(0.3, 1.6))
add(sfx, S["counter54"]["start"] + 3.8, boom(0.45, 2.5))
add(sfx, S["meet_teacher"]["start"] + 4.8, boom(0.25, 1.5))
# gas hiss under the injection scenes
for v in ("inject_a", "inject_b"):
    a, b = sec(v); n = int((b - a) * SR)
    add(amb, a, hp(rng.standard_normal(n), 3000) * env(n, 0.6, 0.6) * 0.012)
# pressure creak
a = S["pressure"]["start"]; n = int(3 * SR)
add(sfx, a + 0.4, lp(rng.standard_normal(n), 150) * env(n, 1.5, 0.5) * 0.2)
# logo shimmer
lo = S["logo"]["start"]
for k, m in enumerate([86, 90, 93, 98]):
    add(sfx, lo + 0.3 + k * 0.08, pluck(m, 2.5, 0.03))
add(sfx, lo + 0.2, boom(0.25, 2.5))

# ---------------- dialogue + ducking ----------------
vo = np.zeros(N)
for s in TL["shots"]:
    for ln in s["lines"]:
        with wave.open(ln["wav"]) as w:
            a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        add(vo, ln["start"], a, 1.0)
act = lp(np.abs(vo) > 0.01, 3.0, 1)
act = np.clip(act * 3, 0, 1)
duck = 1 - 0.55 * act
music *= duck
sfx_d = sfx * (1 - 0.3 * act)

# global fade out
fo = int(1.5 * SR)
music[-fo:] *= np.linspace(1, 0, fo)

L = vo * 0.95 + music * 0.6 + sfx_d + amb
R_ = vo * 0.95 + music * 0.6 + sfx_d + amb
# subtle stereo width for music/ambience
dl = int(0.012 * SR)
R_[dl:] += (music[:-dl] * 0.17 + amb[:-dl] * 0.4)
L += music * 0.17 + amb * 0.4
st = np.stack([L, R_], 1)
st /= max(1e-6, np.abs(st).max()) / 0.89
pcm = (st * 32767).astype(np.int16)
with wave.open(OUT, "w") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("audio", OUT, DUR)
