"""Sound mix for 'A Lesson Begins' (all synthesised except the Kokoro voices).

Usage: python3 lesson_audio.py EVENTS_JSON OUT.wav [DUR]
Voices from events.json (t0, wav), footsteps at the animation's foot plants, subtle music bed,
room tone, cloth/gesture swishes and a soft whoosh for the closing camera move. 48 kHz stereo.
"""
import json, sys
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

EV, OUT = sys.argv[1], sys.argv[2]
DUR = float(sys.argv[3]) if len(sys.argv) > 3 else 15.0
SR = 48000
N = int(DUR * SR)
rng = np.random.default_rng(11)
ev = json.load(open(EV))


def lp(x, f, o=2):
    return sosfilt(butter(o, f / (SR / 2), "low", output="sos"), x)


def hp(x, f, o=2):
    return sosfilt(butter(o, f / (SR / 2), "high", output="sos"), x)


def bp(x, f1, f2, o=2):
    return sosfilt(butter(o, [f1 / (SR / 2), f2 / (SR / 2)], "band", output="sos"), x)


def add(buf, t, sig, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i + len(sig) <= 0:
        return
    if i < 0:
        sig = sig[-i:]; i = 0
    j = min(N, i + len(sig))
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i:j, 0] += sig[: j - i] * gain * l * 1.414
    buf[i:j, 1] += sig[: j - i] * gain * r * 1.414


def note(m):
    return 440 * 2 ** ((m - 69) / 12)


# ---------------------------------------------------------------- room impulse (small treated training hall)
def room_ir(dur=0.7, rt=0.45):
    n = int(dur * SR)
    t = np.arange(n) / SR
    ir = rng.standard_normal(n) * np.exp(-6.9 * t / rt)
    ir = lp(ir, 5200)
    ir[: int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))
    ir /= np.sqrt(np.sum(ir ** 2))
    return ir


IR = room_ir()

# ---------------------------------------------------------------- dialogue
vox = np.zeros((N, 2))
duck = np.zeros(N)
PAN = {"T": 0.18, "E": -0.25}
for l in ev["lines"]:
    a, sr = sf.read(l["wav"])
    if a.ndim > 1:
        a = a.mean(1)
    assert sr == SR
    a = a / (np.max(np.abs(a)) + 1e-9) * 0.5
    wet = fftconvolve(a, IR)[: len(a) + int(0.5 * SR)]
    dry = np.concatenate([a, np.zeros(len(wet) - len(a))])
    sig = dry + 0.11 * wet
    add(vox, l["t0"], sig, 1.0, PAN[l["spk"]])
    i0, i1 = int(l["t0"] * SR), min(N, int((l["t0"] + l["dur"]) * SR))
    duck[max(0, i0 - int(0.15 * SR)):i1] = 1.0
# smooth duck envelope
k = np.ones(int(0.25 * SR)) / int(0.25 * SR)
duck = np.convolve(duck, k, mode="same")

# ---------------------------------------------------------------- music bed (warm, understated)
mus = np.zeros((N, 2))
t = np.arange(N) / SR
chords = [(0.0, [50, 57, 62, 66]), (3.75, [47, 54, 59, 62]), (7.5, [43, 50, 55, 59]), (11.25, [45, 52, 57, 61])]  # D  Bm  G  A
for ci, (c0, ch) in enumerate(chords):
    c1 = chords[ci + 1][0] if ci + 1 < len(chords) else DUR
    n = int((c1 - c0 + 1.2) * SR)
    tt = np.arange(n) / SR
    e = np.minimum(1, tt / 0.9) * np.minimum(1, np.maximum(0, (c1 - c0 + 1.2 - tt) / 1.2))
    for m in ch:
        f = note(m)
        for side, det in ((-1, -0.0018), (1, 0.0021)):
            s = np.sin(2 * np.pi * f * (1 + det) * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt + 0.3) + 0.12 * np.sin(2 * np.pi * 3 * f * tt)
            s = lp(s * e, 1600)
            add(mus, c0, s, 0.018, 0.55 * side)
    # bass note
    fb = note(ch[0] - 12)
    sb = np.sin(2 * np.pi * fb * tt) * e
    add(mus, c0, sb, 0.03, 0.0)
# soft plucked motif (marimba-like), sparse
motif = [(0.6, 74), (1.35, 78), (2.1, 81), (4.35, 78), (5.1, 74), (8.1, 79), (8.85, 83), (9.6, 81),
         (11.85, 76), (12.6, 81), (13.35, 85), (14.1, 86)]
for t0, m in motif:
    n = int(1.6 * SR); tt = np.arange(n) / SR; f = note(m)
    s = (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 4 * f * tt) * np.exp(-tt * 18)) * np.exp(-tt * 3.2)
    s[: 96] *= np.linspace(0, 1, 96)
    add(mus, t0, s, 0.028, 0.35 * np.sin(m))
# gentle music reverb
for c in range(2):
    mus[:, c] += 0.35 * fftconvolve(mus[:, c], room_ir(2.2, 1.8))[:N]
fade = np.minimum(1, t / 1.2) * np.minimum(1, (DUR - t) / 1.4)
mus *= (fade * (1 - 0.55 * duck))[:, None]

# ---------------------------------------------------------------- footsteps
fx = np.zeros((N, 2))


def footstep(kind, strength=1.0):
    n = int(0.22 * SR); tt = np.arange(n) / SR
    noise = rng.standard_normal(n)
    if kind == "E":     # safety boots on concrete: heel thud + rubber scuff
        thud = np.sin(2 * np.pi * 95 * tt) * np.exp(-tt * 38)
        scuff = bp(noise, 900, 4200) * np.exp(-tt * 45)
        s = 0.9 * thud + 0.35 * scuff
    else:               # leather shoes: crisper heel click, lighter
        thud = np.sin(2 * np.pi * 130 * tt) * np.exp(-tt * 50)
        click = bp(noise, 2200, 7000) * np.exp(-tt * 90)
        s = 0.55 * thud + 0.5 * click
    s = s / np.max(np.abs(s))
    return np.concatenate([s, np.zeros(int(0.3 * SR))]) * strength


for st in ev["steps"]:
    who = st["who"]
    g = (0.16 if st.get("walk") else 0.08) * (0.85 + 0.3 * rng.random())
    pan = PAN[who] if not st.get("walk") else max(-0.8, -0.8 + (st["t"] - 4.3) / 3.2 * 0.55)
    sig = footstep(who)
    wet = fftconvolve(sig, IR)[: len(sig)]
    add(fx, st["t"] - 0.02, sig + 0.25 * wet, g, pan)


# cloth swishes for the big gestures, whoosh for the closing crane
def swish(dur, gain, f1=500, f2=2500):
    n = int(dur * SR); tt = np.arange(n) / SR
    e = np.sin(np.pi * tt / dur) ** 2
    return bp(rng.standard_normal(n), f1, f2) * e * gain


for t0, d, g, p in ((1.75, 0.45, 0.03, 0.15), (7.45, 0.4, 0.035, -0.3), (11.05, 0.5, 0.035, 0.2), (12.8, 0.35, 0.025, -0.3)):
    add(fx, t0, swish(d, 1.0), g, p)
n = int(2.6 * SR); tt = np.arange(n) / SR
wh = bp(rng.standard_normal(n), 250, 1800) * (np.sin(np.pi * tt / 2.6) ** 2)
add(fx, 12.4, wh, 0.03, 0.0)

# ---------------------------------------------------------------- room tone (HVAC hum + air)
air = lp(rng.standard_normal((N, 2)), 900, 2) * 0.006
hum = (np.sin(2 * np.pi * 60 * t) * 0.002 + np.sin(2 * np.pi * 120 * t) * 0.0012)[:, None]
amb = (air + hum) * np.minimum(1, t / 0.6)[:, None] * np.minimum(1, (DUR - t) / 0.8)[:, None]

mix = vox * 0.9 + mus + fx + amb
peak = np.max(np.abs(mix))
mix = np.tanh(mix / peak * 1.1) / np.tanh(1.1) * 0.89
sf.write(OUT, mix.astype(np.float32), SR, subtype="PCM_24")
print("wrote", OUT, "peak", round(float(peak), 3))
