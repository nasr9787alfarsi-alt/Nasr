"""Scene 01 soundtrack: synthesised sound design + original score + narration mix (no third-party audio).

Layers (all generated here):
  wind (stereo, gusting) - low drone - score (D minor pads, soft discovery motif) - distant plant hum + flare roar (shot 1B)
  - close pipe resonance + metal ticks (1C) - 1D transition: rising shimmer as the section line draws, a short whoosh as the
  camera dives through the surface, a deep soft impact at the cut (f252 = 10.46 s), then the world goes "underground"
  (surface ambience low-passed away, resonant earth drone, slow descending shimmer with the light sweeping down the layers)
  - NARRATOR (Kokoro bm_lewis; placeholder synthetic voice until a human narrator records the line)
Narration: HP 80 Hz, gentle compression, short exterior reverb, loudness -19 LUFS; music/ambience ducked ~8 dB under speech.
Master: about -16 LUFS integrated, peak limited to -1 dBFS.
Usage: python3 sc01_audio.py OUT.wav [VOICE_DIR]
"""
import sys, os
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
import pyloudnorm as pyln

OUT = sys.argv[1]
SR = 48000
DUR = 12.0
N = int(DUR * SR)
t = np.arange(N) / SR
rng = np.random.default_rng(1997)
KDIR = "/tmp/claude-0/s/573770385256/scratchpad/v2/tools"
LINE = "Deep beneath the deserts of southern Oman... lies a remarkable engineering story."
NAR_AT = 4.2
CUT = 251 / 24.0  # first frame of the opened section (f252) in seconds


def filt(x, kind, f, o=2):
    f = np.atleast_1d(f) / (SR / 2)
    return sosfilt(butter(o, f if len(f) > 1 else f[0], kind, output="sos"), x)


def smooth_rand(n, rate, seed):
    r = np.random.default_rng(seed)
    k = int(DUR * rate) + 3
    pts = r.random(k)
    return np.interp(np.linspace(0, k - 3, n), np.arange(k), pts)


def env(a, b, fade_in, fade_out):
    e = np.clip((t - a) / max(fade_in, 1e-3), 0, 1) * np.clip((b - t) / max(fade_out, 1e-3), 0, 1)
    return e * e * (3 - 2 * e)


def stereo(l, r=None):
    return np.stack([l, l if r is None else r], 1)


mix_amb = np.zeros((N, 2)); mix_mus = np.zeros((N, 2)); mix_fx = np.zeros((N, 2))

# --- wind: two decorrelated band-limited noises with slow gusts, from silence
for ch, seed in ((0, 1), (1, 2)):
    n = np.random.default_rng(seed).normal(0, 1, N)
    body = filt(n, "band", (180, 1100)) * (0.55 + 0.45 * smooth_rand(N, 0.35, seed + 10))
    whistle = filt(n, "band", (1800, 4200), 4) * 0.25 * smooth_rand(N, 0.6, seed + 20) ** 2
    mix_amb[:, ch] += (body + whistle) * 0.11 * env(0.0, 12.5, 2.6, 0.1) * (1 - 0.35 * env(8.0, 10.6, 0.4, 0.4))

# --- low drone (D) swelling in
dr = sum(a * np.sin(2 * np.pi * f * t + p) for a, f, p in ((1.0, 73.42, 0), (0.5, 110.0, 1.1), (0.25, 146.83, 2.0)))
dr *= (0.75 + 0.25 * np.sin(2 * np.pi * 0.11 * t)) * env(0.8, 12.5, 3.5, 0.1)
mix_mus += stereo(filt(dr, "low", 400) * 0.05)


def note(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def pad(chord, a, b, gain, bright=900):
    out = np.zeros(N)
    for m in chord:
        for d in (-0.004, 0.0, 0.0045):
            ph = (t * note(m) * (1 + d) + rng.random()) % 1
            out += 2 * ph - 1
    out = filt(out, "low", bright, 2) * env(a, b, 1.2, 1.0) * gain
    return out


# --- score: D minor add9 -> Bb maj7 -> Gm add9 (unresolved, leads into Scene 02)
p = pad([50, 57, 62, 64, 65], 1.6, 5.0, 0.020) + pad([46, 53, 57, 62, 69], 3.8, 8.2, 0.024, 1100) + pad([43, 50, 55, 57, 62, 70], 7.0, 12.6, 0.026, 1300)
mix_mus[:, 0] += p; mix_mus[:, 1] += np.roll(p, 240)
# soft discovery motif (bell-like, decaying sines with slight inharmonic partial)
for at, m, g in ((4.6, 69, 0.05), (5.25, 74, 0.045), (5.9, 76, 0.045), (7.1, 77, 0.05), (8.3, 76, 0.04), (9.6, 74, 0.04), (10.9, 69, 0.05)):
    i = int(at * SR); L = int(3.2 * SR); tt = np.arange(L) / SR
    s = (np.sin(2 * np.pi * note(m) * tt) + 0.3 * np.sin(2 * np.pi * note(m) * 2.76 * tt) * np.exp(-tt * 3)) * np.exp(-tt * 1.4) * (1 - np.exp(-tt * 200))
    j = min(N, i + L)
    pan = 0.5 + 0.3 * np.sin(at)
    mix_mus[i:j, 0] += s[: j - i] * g * (1 - pan) * 2 * 0.6
    mix_mus[i:j, 1] += s[: j - i] * g * pan * 2 * 0.6

# underground filter: after the cut the surface world is heard as if through the earth
under = np.clip((t - CUT) / 0.25, 0, 1)
# --- distant plant: mains hum + rumble + flare roar, rising as the camera approaches (shot 1B), receding for close-ups
hum = sum(a * np.sin(2 * np.pi * f * t) for a, f in ((1, 100), (0.5, 150), (0.35, 200), (0.2, 300)))
rum = filt(rng.normal(0, 1, N), "low", 160, 2)
roar = filt(rng.normal(0, 1, N), "band", (60, 420), 2) * (0.8 + 0.2 * smooth_rand(N, 4, 7))
plant = (hum * 0.02 + rum * 0.25 + roar * 0.18) * (env(2.6, 12.5, 2.6, 0.1) * 0.9) * (1 - 0.5 * env(7.0, 12.5, 0.3, 0.1))
mix_amb += stereo(plant * 0.5, np.roll(plant, 600) * 0.5)

# --- shot 1C: close pipe resonance (flow inside the line) + two thermal metal ticks
res = filt(rng.normal(0, 1, N), "band", (190, 260), 4) * 0.5 + filt(rng.normal(0, 1, N), "band", (2200, 5200), 2) * 0.12
res *= env(7.0, 10.4, 0.25, 0.4)
mix_fx += stereo(res * 0.10, np.roll(res, 200) * 0.10)
for at, pan in ((7.55, 0.3), (8.45, 0.7)):
    i = int(at * SR); L = int(0.25 * SR); tt = np.arange(L) / SR
    k = (np.sin(2 * np.pi * 3100 * tt) * 0.6 + np.sin(2 * np.pi * 4780 * tt) * 0.4) * np.exp(-tt * 38) * 0.05
    mix_fx[i:i + L, 0] += k * (1 - pan) * 2; mix_fx[i:i + L, 1] += k * pan * 2

# --- shot 1D: section line draws (rising shimmer), dive (whoosh), cut (deep soft impact), underground (earth drone)
a, b = 9.2, CUT
seg_t = np.clip((t - a) / (b - a), 0, 1)
sh = np.zeros(N)
for k, f0 in enumerate((1318.5, 1760.0, 2349.3, 2637.0)):  # E6 A6 D7 E7 partials, gliding up slightly
    sh += np.sin(2 * np.pi * f0 * (t + 0.02 * seg_t ** 2) + k) * (0.5 + 0.5 * np.sin(2 * np.pi * (5 + k) * t))
sh *= env(a, b + 0.05, 0.6, 0.08) * seg_t * 0.010
mix_fx += stereo(sh, np.roll(sh, 180))
nz = rng.normal(0, 1, N)
x = np.zeros(N)
blk = 1024
w0, w1 = 9.75, CUT + 0.1
for i0 in range(int(w0 * SR), int(w1 * SR), blk):
    tc = (i0 / SR - w0) / (w1 - w0)
    fc = 600 + 4200 * tc ** 2
    e0 = min(N, i0 + blk)
    x[i0:e0] = filt(nz[i0 - 4096:e0], "band", (fc * 0.5, fc), 2)[-(e0 - i0):]
w = x * env(w0, w1, 0.5, 0.05) * 0.20
mix_fx += stereo(w, np.roll(w, 300))
i = int(CUT * SR); L = N - i; tt = np.arange(L) / SR
boom = np.sin(2 * np.pi * (48 - 12 * tt) * tt) * np.exp(-tt * 1.8) * (1 - np.exp(-tt * 80)) * 0.34
boom += filt(rng.normal(0, 1, L), "low", 300, 2) * np.exp(-tt * 9) * 0.25
mix_fx[i:, 0] += boom; mix_fx[i:, 1] += boom
# earth drone: low resonant fifths with slow beating, under the revealed layers
ed = sum(a_ * np.sin(2 * np.pi * f * t + p_) for a_, f, p_ in ((1.0, 55.0, 0), (0.6, 82.4, 0.7), (0.35, 110.3, 1.3), (0.2, 164.6, 2.0)))
ed *= under * (0.85 + 0.15 * np.sin(2 * np.pi * 0.7 * t)) * 0.045
mix_mus += stereo(ed, np.roll(ed, 400))
# descending glassy shimmer following the light sweep down the layers
sw = np.zeros(N)
for k, f0 in enumerate((1046.5, 1568.0, 2093.0)):
    sw += np.sin(2 * np.pi * f0 * (t - 0.06 * np.clip(t - CUT, 0, 2) ** 2) + 2 * k)
sw *= env(CUT + 0.2, 12.4, 0.5, 0.1) * 0.006
mix_mus += stereo(sw, np.roll(sw, 900))

# --- narration
voice = os.path.join(os.path.dirname(OUT), "nar_sc01_bm_lewis.wav")
if not os.path.exists(voice):
    from kokoro_onnx import Kokoro
    K = Kokoro(f"{KDIR}/kokoro-v1.0.onnx", f"{KDIR}/voices-v1.0.bin")
    a_, sr_ = K.create(LINE, voice="bm_lewis", speed=0.9, lang="en-gb")
    sf.write(voice, a_, sr_)
v, vsr = sf.read(voice)
v = resample_poly(v, SR, vsr)
v = filt(v, "high", 80, 2)
# presence lift (+2.5 dB around 3 kHz) via parallel band
v = v + 0.33 * filt(v, "band", (2200, 4500), 2)
# gentle RMS compressor (3:1 above threshold)
e = np.sqrt(np.convolve(v ** 2, np.ones(480) / 480, "same") + 1e-12)
thr = np.percentile(e[e > 1e-3], 70)
g = np.where(e > thr, (thr / e) ** (1 - 1 / 3), 1.0)
g = np.convolve(g, np.ones(240) / 240, "same")
v = v * g
# short exterior reverb (sparse early reflections + quick tail)
ir_n = int(0.35 * SR)
ir = rng.normal(0, 1, ir_n) * np.exp(-np.arange(ir_n) / SR * 18) * 0.25
ir[0] = 1.0
v = fftconvolve(v, ir)[: len(v) + ir_n // 3] * 0.9
meter = pyln.Meter(SR)
v = pyln.normalize.loudness(v, meter.integrated_loudness(v), -19.0)
vs = np.zeros(N)
i = int(NAR_AT * SR); j = min(N, i + len(v)); vs[i:j] = v[: j - i]
# ducking envelope from narration activity
act = np.convolve(np.abs(vs), np.ones(SR // 10) / (SR // 10), "same")
act = np.clip(act / (act.max() + 1e-9) * 6, 0, 1)
act = np.convolve(act, np.ones(SR // 4) / (SR // 4), "same")
duck = 1 - 0.6 * np.clip(act, 0, 1)  # ~ -8 dB
lp = np.stack([filt(mix_amb[:, c], "low", 260, 2) for c in range(2)], 1)
mix_amb = mix_amb * (1 - under[:, None]) + lp * 0.8 * under[:, None]
music_amb = (mix_mus + mix_amb * 0.9) * duck[:, None]
master = music_amb + mix_fx + stereo(vs)
master = pyln.normalize.loudness(master, meter.integrated_loudness(master), -16.0)
pk = np.abs(master).max()
lim = 10 ** (-1 / 20)
if pk > lim:  # soft-knee peak limiting
    master = np.tanh(master / lim * 0.98) * lim
fade = np.clip(np.arange(N) / (0.02 * SR), 0, 1)
master *= fade[:, None]
sf.write(OUT, master.astype(np.float32), SR, subtype="PCM_24")
print("AUDIO", OUT, "LUFS %.1f" % meter.integrated_loudness(master), "peak dBFS %.2f" % (20 * np.log10(np.abs(master).max())),
      "narration %.2f-%.2f s" % (NAR_AT, NAR_AT + len(v) / SR))
