"""Scene 02 TEMP soundtrack for the motion animatic: synthesised sound design + temp score + TEMP narration.
Everything is generated here (no third-party audio). Not final: it exists to judge timing in the animatic.

Scene 02 runs f289-f768 (20.0 s); t = 0 is f289. Events follow section F of SC02_PREPRODUCTION.md:
  2A  the Scene 01 pulse tone runs on and brakes; a soft sub settle as it sinks in at 1997 (f312); the time ring
      (reversed swell, a sand-wash pass panned across the camera as the front passes it, about f332); the plant's
      hum and flare roar end exactly there; open desert wind after.
  2B  sand heave (low creak, granular crackle), sand pouring off the year, a light tone as the cracks glow; the 1997
      motif D-F-A, unresolved; a sub swell under the tilt down ('hidden').
  2C  one travelling shimmer along the seam.
  2D  four soft plucks as the field outlines close (Zalzala's the highest); a glass-forming tone; an oil swell under
      the first-oil stream; the motif resolves D minor -> F major; a warm drone as the seam turns amber.
  2E  wind; three low muted notes for the dormant years (2014, 2019, 2024).
  2F  the sand-drain hiss, pitched down into the shaft; the music thins to a low D pedal (handed to Scene 03).
TEMP narration: Kokoro bm_lewis (the same synthetic placeholder voice as Scene 01), speed 1.0, with the comma pauses
tightened to ~0.2 s. Wording follows the source (see SC02_PREPRODUCTION.md / SC02_MOTION.md). The timing must be
re-checked against the final human voice-over; the Arabic source voice-over has not been transcribed.
Mix: narration -19 LUFS, everything else ducked ~8 dB under it; master about -16 LUFS, peaks <= -1 dBFS.
Usage: python3 sc02_audio.py OUT.wav [CUES.json]
"""
import sys, os, json
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
import pyloudnorm as pyln

OUT = sys.argv[1]
SR = 48000
F0, FPS = 289, 24.0
DUR = 20.0
N = int(DUR * SR)
t = np.arange(N) / SR
rng = np.random.default_rng(2004)
KDIR = os.environ.get("KOKORO_DIR", "/tmp/claude-0/s/573770385256/scratchpad/v2/tools")


def T(frame):
    return (frame - F0) / FPS


# narration: (id, text, start frame, intended length s). Phoneme fixes for the names (the default English phonemiser
# says 'zalts-AH-la'). The start frames and the dormant-year notes are set from the INTENDED length of a human
# documentary read, not from the temp voice: at a measured pace (about 4.5 syllables a second, about 0.25 s at each
# comma) L1 (32 syllables, 3 commas) runs about 7.9 s, f361-550, and L2 (22 syllables, 2 commas) about 5.4 s,
# f557-687. The three dormant-year notes start at f704, so L2 can run to 6.1 s before it meets the first note. These
# are estimates: re-set the start frames once the human voice-over exists.
LINES = [
    ("L1", "In nineteen ninety-seven, under these sands, Petroleum Development Oman found oil, hidden in an unusual way.", 361, 7.9),
    ("L2", "In two thousand and four, first oil came from the Zalzala field, part of the Harweel cluster.", 557, 5.4),
]
NOTES = ((704, 50), (711, 52), (718, 53))   # the dormant years 2014, 2019, 2024, over the held wide view (f698-718)
PHON_FIX = {"zaltsˈɑːlə": "zˈalzələ", "hˈɑːwiːl": "hɑːwˈiːl"}
GAP = 0.2        # comma pauses tightened to this (s)


def filt(x, kind, f, o=2):
    f = np.atleast_1d(f) / (SR / 2)
    return sosfilt(butter(o, f if len(f) > 1 else f[0], kind, output="sos"), x)


def smooth_rand(n, rate, seed):
    r = np.random.default_rng(seed)
    k = int(DUR * rate) + 3
    return np.interp(np.linspace(0, k - 3, n), np.arange(k), r.random(k))


def env(a, b, fi, fo):
    e = np.clip((t - a) / max(fi, 1e-3), 0, 1) * np.clip((b - t) / max(fo, 1e-3), 0, 1)
    return e * e * (3 - 2 * e)


def st(l, r=None):
    return np.stack([l, l if r is None else r], 1)


def pan(x, p):                 # p 0 = left, 1 = right (equal power)
    return np.stack([x * np.cos(p * np.pi / 2), x * np.sin(p * np.pi / 2)], 1) * 1.414


def note(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def add_at(buf, at, sig):
    i = int(at * SR)
    if i >= N:
        return
    j = min(N, i + len(sig))
    buf[i:j] += sig[: j - i]


amb = np.zeros((N, 2)); mus = np.zeros((N, 2)); fx = np.zeros((N, 2))
t_ring = T(332)          # the ring front passes the camera
t_settle = T(312)

# ---------------------------------------------------------------- ambience
# Scene 01's last state continues for a moment (the earth drone under the section), then the surface returns
ed = sum(a * np.sin(2 * np.pi * f * t + p) for a, f, p in ((1.0, 55.0, 0), (0.6, 82.4, 0.7), (0.35, 110.3, 1.3)))
amb += st(ed * env(-1, 1.6, 0.01, 1.2) * 0.045)
# the present-day plant (hum, rumble, flare roar) until the ring passes the camera
hum = sum(a * np.sin(2 * np.pi * f * t) for a, f in ((1, 100), (0.5, 150), (0.35, 200)))
rum = filt(rng.normal(0, 1, N), "low", 160, 2)
roar = filt(rng.normal(0, 1, N), "band", (60, 420), 2) * (0.8 + 0.2 * smooth_rand(N, 4, 7))
plant = (hum * 0.02 + rum * 0.22 + roar * 0.16) * env(0.0, t_ring + 0.05, 0.8, 0.12)
amb += st(plant * 0.45, np.roll(plant, 600) * 0.45)
# desert wind: thin under the plant, open after the ring, gusting in the wide view, receding into the shaft
for ch, seed in ((0, 11), (1, 12)):
    n = np.random.default_rng(seed).normal(0, 1, N)
    body = filt(n, "band", (180, 1100)) * (0.55 + 0.45 * smooth_rand(N, 0.35, seed + 10))
    whistle = filt(n, "band", (1800, 4200), 4) * 0.25 * smooth_rand(N, 0.6, seed + 20) ** 2
    lvl = 0.035 + 0.075 * env(t_ring - 0.3, 30, 0.8, 1) + 0.04 * env(T(661), T(724), 1.0, 1.0)
    lvl *= 1 - 0.85 * env(T(752), 30, 0.7, 1)
    amb[:, ch] += (body + whistle) * lvl

# ---------------------------------------------------------------- 2A: pulse, settle, ring
tp = np.clip(t / t_settle, 0, 1)
glide = 1318.5 * (1 - 0.45 * tp ** 1.6)                      # E6 gliding down as the pulse brakes
ph = 2 * np.pi * np.cumsum(glide) / SR
pulse = (np.sin(ph) + 0.35 * np.sin(2.003 * ph)) * env(-1, t_settle + 0.1, 0.01, 0.35) * 0.018
fx += st(pulse, np.roll(pulse, 200))
i0 = int(t_settle * SR); L = N - i0; tt = np.arange(L) / SR
settle = np.sin(2 * np.pi * (46 - 8 * tt) * tt) * np.exp(-tt * 2.6) * (1 - np.exp(-tt * 60)) * 0.30
add_at(fx[:, 0], t_settle, settle); add_at(fx[:, 1], t_settle, settle)
# the ring: a reversed swell (noise opening upward) into the moment it passes, then a sand-wash pass left -> right
nz = rng.normal(0, 1, N)
sw = np.zeros(N); blk = 1024
a_, b_ = T(316), t_ring + 0.35
for k in range(int(a_ * SR), int(b_ * SR), blk):
    c = (k / SR - a_) / (b_ - a_)
    fc = 300 + 5200 * c ** 2.2
    e0 = min(N, k + blk)
    sw[k:e0] = filt(nz[max(0, k - 4096):e0], "band", (fc * 0.45, fc), 2)[-(e0 - k):]
sw *= env(a_, b_, (b_ - a_) * 0.9, 0.12) * 0.22
fx += st(sw, np.roll(sw, 150))
wash = filt(rng.normal(0, 1, N), "band", (900, 7000), 2) * env(t_ring - 0.45, t_ring + 0.9, 0.35, 0.6) * 0.16
pp = np.clip((t - (t_ring - 0.45)) / 1.35, 0, 1)
fx += np.stack([wash * np.cos(pp * np.pi / 2), wash * np.sin(pp * np.pi / 2)], 1) * 1.414
# the plant crumbling into sand: a soft granular shower under the swell
gr = (rng.random(N) < 0.004 * env(T(318), T(352), 0.6, 0.8)).astype(float) * rng.normal(0, 1, N)
gr = filt(fftconvolve(gr, np.exp(-np.arange(int(0.004 * SR)) / SR * 900))[:N], "band", (1500, 9000), 2) * 0.5
fx += st(gr, np.roll(gr, 300))

# ---------------------------------------------------------------- 2B: 1997 rises out of the sand
# heave: a stick-slip creak (resonant band on irregular impulses), rising then letting go
rate = 18 + 60 * env(T(372), T(450), 1.2, 0.8)
imp = (rng.random(N) < rate / SR).astype(float)
creak = filt(imp, "band", (110, 240), 2) * 5 + filt(imp, "band", (380, 700), 2) * 2
creak *= env(T(368), T(456), 0.8, 0.5) * 0.25
fx += st(creak, np.roll(creak, 120))
# granular crackle + sand pouring off the figures (density follows the release)
g = (rng.random(N) < 0.006 * env(T(390), T(470), 0.8, 1.0)).astype(float) * rng.normal(0, 1, N)
pour = filt(fftconvolve(g, np.exp(-np.arange(int(0.006 * SR)) / SR * 700))[:N], "band", (1200, 8000), 2) * 0.55
pour += filt(rng.normal(0, 1, N), "band", (2500, 7000), 2) * env(T(400), T(480), 0.8, 1.2) * 0.03
fx += pan(pour, 0.45)
# light tone as the cracks glow (warm, detuned partials swelling)
lt = sum(np.sin(2 * np.pi * f * t * (1 + d)) for f in (587.3, 880.0) for d in (-0.003, 0.003))
fx += st(lt * env(T(396), T(470), 1.4, 1.2) * 0.010)
# sub swell under the tilt down ('hidden')
sub = np.sin(2 * np.pi * 41.2 * t) * env(T(468), T(512), 1.0, 0.6) * 0.16
fx += st(sub)


def pad(chord, a, b, gain, bright=900, fi=1.2, fo=1.0):
    out = np.zeros(N)
    for m in chord:
        for d in (-0.004, 0.0, 0.0045):
            ph_ = (t * note(m) * (1 + d) + rng.random()) % 1
            out += 2 * ph_ - 1
    return filt(out, "low", bright, 2) * env(a, b, fi, fo) * gain


def bell(at, m, g, p=0.5, dec=1.4, length=3.2):
    L_ = int(length * SR); tt_ = np.arange(L_) / SR
    s = (np.sin(2 * np.pi * note(m) * tt_) + 0.3 * np.sin(2 * np.pi * note(m) * 2.76 * tt_) * np.exp(-tt_ * 3)) \
        * np.exp(-tt_ * dec) * (1 - np.exp(-tt_ * 200)) * g
    add_at(mus[:, 0], at, s * np.cos(p * np.pi / 2) * 1.414); add_at(mus[:, 1], at, s * np.sin(p * np.pi / 2) * 1.414)


# ---------------------------------------------------------------- score
# 2A: Scene 01's unresolved chord (Gm add9) holds, thinning to a high D as the ring passes
mus += st(pad([43, 50, 55, 57, 62, 70], -1, t_ring + 0.4, 0.024, 1300, 0.01, 1.2))
mus += st(pad([74, 86], t_ring - 0.4, T(392), 0.010, 2400, 0.8, 1.0))
# 2B: the 1997 motif D-F-A on a soft D minor pad, unresolved
mus += st(pad([50, 57, 62, 65], T(372), T(560), 0.020, 900, 1.6, 1.2))
for f_, m in ((404, 62), (420, 65), (436, 69)):
    bell(T(f_), m, 0.045, 0.4 + 0.1 * (m - 62) / 7)
# 2C: a one-bar transition (Bb add9) and the shimmer travelling along the seam
mus += st(pad([46, 53, 58, 60, 62], T(500), T(566), 0.018, 1100, 0.8, 0.8))
shim = sum(np.sin(2 * np.pi * f * t + k) * (0.5 + 0.5 * np.sin(2 * np.pi * (4 + k) * t)) for k, f in enumerate((1760.0, 2349.3)))
shim *= env(T(505), T(552), 0.6, 0.6) * 0.007
pp = np.clip((t - T(505)) / (T(552) - T(505)), 0, 1)
fx += np.stack([shim * np.cos((0.2 + 0.6 * pp) * np.pi / 2), shim * np.sin((0.2 + 0.6 * pp) * np.pi / 2)], 1) * 1.414
# 2D: four soft plucks as the outlines close (Harweel, Zalzala highest, Sakhiya, Dafiq)
for f_, m, p in ((585, 69, 0.3), (591, 76, 0.5), (597, 72, 0.4), (603, 67, 0.65)):
    L_ = int(1.6 * SR); tt_ = np.arange(L_) / SR
    s = sum(np.sin(2 * np.pi * note(m) * h * tt_) / h ** 1.6 for h in (1, 2, 3)) * np.exp(-tt_ * 3.2) * (1 - np.exp(-tt_ * 400)) * 0.03
    add_at(mus[:, 0], T(f_), s * np.cos(p * np.pi / 2) * 1.414); add_at(mus[:, 1], T(f_), s * np.sin(p * np.pi / 2) * 1.414)
# the glass forming: detuned sine partials rising with the shell (f538-562, revision 3)
gp = np.clip((t - T(538)) / (T(562) - T(538)), 0, 1)
glass = sum(np.sin(2 * np.pi * np.cumsum(f * (0.94 + 0.06 * gp) * (1 + d)) / SR) for f in (1567.98, 2349.3, 3135.96) for d in (-0.002, 0.002))
fx += st(glass * env(T(536), T(572), 0.5, 0.5) * 0.004)
# the oil swell: a slow low-passed liquid texture under the first-oil stream and the filling vessel
liq = filt(rng.normal(0, 1, N), "low", 220, 2) * (0.6 + 0.4 * smooth_rand(N, 3, 31))
bub = (rng.random(N) < 6 / SR).astype(float)
bub = filt(fftconvolve(bub, np.sin(2 * np.pi * 380 * np.arange(int(0.05 * SR)) / SR) * np.exp(-np.arange(int(0.05 * SR)) / SR * 60))[:N], "low", 900, 2)
oil = (liq * 0.55 + bub * 0.25) * env(T(588), T(672), 1.0, 0.8)
fx += pan(oil, 0.55)
# the motif resolves: D minor -> F major (first warmth in the score); a warm low drone as the seam turns amber
mus += st(pad([53, 60, 65, 69, 72], T(600), T(726), 0.024, 1200, 1.2, 1.4))
for f_, m in ((616, 65), (632, 69), (646, 72)):    # inlet, the front at the far end, rise (final corrections: the oil
    # runs the pipe more slowly, so the three bells moved with it, from f609, f626, f640)
    bell(T(f_), m, 0.04, 0.55)
dr = sum(a * np.sin(2 * np.pi * f * t + p) for a, f, p in ((1.0, 87.31, 0), (0.5, 130.81, 1.1), (0.25, 174.61, 2.0)))
mus += st(filt(dr, "low", 400) * env(T(650), T(730), 1.2, 1.0) * 0.045)
# 2E: the fullest chord of the scene (F add9 over D), three low muted notes for the dormant years
mus += st(pad([38, 53, 57, 60, 64, 67, 69], T(664), T(746), 0.020, 1300, 1.0, 1.2))
for f_, m in NOTES:
    L_ = int(1.2 * SR); tt_ = np.arange(L_) / SR
    s = filt(np.sin(2 * np.pi * note(m) * tt_) * np.exp(-tt_ * 4.5) * (1 - np.exp(-tt_ * 120)), "low", 500, 2) * 0.06
    add_at(mus[:, 0], T(f_), s); add_at(mus[:, 1], T(f_), s)
# 2F: the sand drains: a continuous hiss with a slow flutter, pitched down as the camera enters the shaft
dp = np.clip((t - T(730)) / (T(768) - T(730)), 0, 1)
hs = np.zeros(N); nz2 = rng.normal(0, 1, N)
a_, b_ = T(700), DUR
for k in range(int(a_ * SR), N, blk):
    c = np.clip((k / SR - T(730)) / (T(768) - T(730)), 0, 1)
    fc = 5200 - 3800 * c
    e0 = min(N, k + blk)
    hs[k:e0] = filt(nz2[max(0, k - 4096):e0], "band", (fc * 0.35, fc), 2)[-(e0 - k):]
hs *= env(a_, b_ + 1, 1.2, 0.1) * (0.8 + 0.2 * np.sin(2 * np.pi * 7.3 * t)) * 0.13
fx += st(hs, np.roll(hs, 240))
# music thins to a low D pedal, handed to Scene 03
mus += st(filt(sum(a * np.sin(2 * np.pi * f * t) for a, f in ((1, 36.71), (0.5, 73.42), (0.2, 110.0))), "low", 300) *
          env(T(728), DUR + 1, 1.4, 0.1) * 0.10)

# ---------------------------------------------------------------- narration (TEMP)
vo_dir = os.path.join(os.path.dirname(os.path.abspath(OUT)), "vo_temp")
os.makedirs(vo_dir, exist_ok=True)
meter = pyln.Meter(SR)
vs = np.zeros(N)
cues = []


def tighten(a, sr):
    """Shorten the synthetic voice's comma pauses to GAP seconds (cut inside the silence only)."""
    w = int(sr * 0.02)
    e = np.sqrt(np.convolve(a ** 2, np.ones(w) / w, "same"))
    quiet = e < 0.02 * e.max()
    out, i, n = [], 0, len(a)
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            if j - i > (GAP + 0.06) * sr and i > 0 and j < n:
                keep = int(GAP * sr / 2)
                out.append(a[i:i + keep]); out.append(a[j - keep:j])
            else:
                out.append(a[i:j])
            i = j
        else:
            j = i
            while j < n and not quiet[j]:
                j += 1
            out.append(a[i:j]); i = j
    return np.concatenate(out)


for lid, text, f_, budget in LINES:
    path = os.path.join(vo_dir, f"sc02_{lid}_bm_lewis_TEMP.wav")
    if not os.path.exists(path):
        from kokoro_onnx import Kokoro
        K = Kokoro(f"{KDIR}/kokoro-v1.0.onnx", f"{KDIR}/voices-v1.0.bin")
        phs = K.tokenizer.phonemize(text, "en-gb")
        for a0, b0 in PHON_FIX.items():
            phs = phs.replace(a0, b0)
        a, sr = K.create(phs, voice="bm_lewis", speed=1.0, lang="en-gb", is_phonemes=True)
        sf.write(path, tighten(a, sr), sr)
    v, vsr = sf.read(path)
    v = resample_poly(v, SR, vsr)
    v = filt(v, "high", 80, 2)
    v = v + 0.33 * filt(v, "band", (2200, 4500), 2)
    e = np.sqrt(np.convolve(v ** 2, np.ones(480) / 480, "same") + 1e-12)
    thr = np.percentile(e[e > 1e-3], 70)
    gg = np.convolve(np.where(e > thr, (thr / e) ** (1 - 1 / 3), 1.0), np.ones(240) / 240, "same")
    v = v * gg
    ir_n = int(0.35 * SR)
    ir = np.random.default_rng(5).normal(0, 1, ir_n) * np.exp(-np.arange(ir_n) / SR * 18) * 0.25; ir[0] = 1.0
    v = fftconvolve(v, ir)[: len(v) + ir_n // 3] * 0.9
    v = pyln.normalize.loudness(v, meter.integrated_loudness(v), -19.0)
    add_at(vs, T(f_), v)
    dur = len(v) / SR
    cues.append({"id": lid, "text": text, "start_frame": f_, "start_s": round(T(f_), 3), "dur_s": round(dur, 3),
                 "end_frame": round(f_ + dur * FPS, 1), "human_budget_s": budget,
                 "human_budget_end_frame": round(f_ + budget * FPS)})

act = np.convolve(np.abs(vs), np.ones(SR // 10) / (SR // 10), "same")
act = np.clip(act / (act.max() + 1e-9) * 6, 0, 1)
act = np.convolve(act, np.ones(SR // 4) / (SR // 4), "same")
duck = 1 - 0.6 * np.clip(act, 0, 1)
bed = (mus + amb * 0.9 + fx * 0.85) * duck[:, None]
master = bed + st(vs)
master = pyln.normalize.loudness(master, meter.integrated_loudness(master), -16.0)
lim = 10 ** (-1 / 20)
if np.abs(master).max() > lim:
    master = np.tanh(master / lim * 0.98) * lim
sf.write(OUT, master.astype(np.float32), SR, subtype="PCM_24")
if len(sys.argv) > 2:
    json.dump(cues, open(sys.argv[2], "w"), indent=1)
print("AUDIO", OUT, "LUFS %.1f" % meter.integrated_loudness(master), "peak dBFS %.2f" % (20 * np.log10(np.abs(master).max())))
for c in cues:
    print("  %s f%d-f%.0f (%.2f s temp; human budget to f%d): %s" % (c["id"], c["start_frame"], c["end_frame"], c["dur_s"],
                                                                     c["human_budget_end_frame"], c["text"]))
print("  dormant-year notes at", ", ".join("f%d" % f_ for f_, _ in NOTES))
