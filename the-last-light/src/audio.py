"""Score + sound design + final mix for THE LAST LIGHT (50 s, 48 kHz stereo).

Everything is synthesised here: rain, wind, wing buzz, feather rustles, hops,
magic sparkles, light flicker, and an original score (piano, strings, celesta,
cello) in D major that follows the five story beats. Dialogue (voices.py) is
mixed on top; music and rain duck under it.
usage: python audio.py <dialogue_dir> <out.wav>
"""
import json, os, sys, wave
import numpy as np
from scipy import signal

SR = 48000
DUR = 50.0
N = int(SR * DUR)
T = np.arange(N) / SR
rng = np.random.default_rng(2026)
DLG_DIR, OUT = sys.argv[1], sys.argv[2]


def trk(keys, t):
    """Piecewise smooth interpolation (matches the film's keyframe tracks)."""
    keys = np.array(keys, float)
    out = np.interp(t, keys[:, 0], keys[:, 1])
    return out


def db(x):
    return 10 ** (x / 20)


def lp(x, fc, order=2):
    sos = signal.butter(order, fc, 'low', fs=SR, output='sos'); return signal.sosfilt(sos, x, axis=0)


def hp(x, fc, order=2):
    sos = signal.butter(order, fc, 'high', fs=SR, output='sos'); return signal.sosfilt(sos, x, axis=0)


def bp(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, hi], 'band', fs=SR, output='sos'); return signal.sosfilt(sos, x, axis=0)


def stereo(x, pan=0.0):
    l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
    return np.stack([x * l, x * r], 1)


def place(buf, x, t0):
    i = int(t0 * SR)
    if i >= len(buf): return
    j = min(len(buf), i + len(x))
    if i < 0: x = x[-i:]; i = 0; j = min(len(buf), len(x))
    buf[i:j] += x[: j - i]


def midi(m):
    return 440 * 2 ** ((m - 69) / 12)


def reverb_ir(sec=3.2, damp=6000, seed=1):
    n = int(sec * SR); r = np.random.default_rng(seed)
    env = np.exp(-np.arange(n) / SR * (6.9 / sec))
    ir = np.stack([r.standard_normal(n), r.standard_normal(n)], 1) * env[:, None]
    ir = lp(ir, damp)
    ir[: int(.02 * SR)] = 0
    return ir / np.sqrt((ir ** 2).sum(0))


def reverb(x, ir, wet):
    y = np.stack([signal.fftconvolve(x[:, 0], ir[:, 0])[: len(x)], signal.fftconvolve(x[:, 1], ir[:, 1])[: len(x)]], 1)
    return x * (1 - wet) + y * wet


# ------------------------------------------------------------------ AMBIENCE
rain_amt = trk([[0, 1], [8, .85], [14, .65], [22, .5], [32, .42], [37, .25], [41.5, 0], [50, 0]], T)
rain = np.stack([rng.standard_normal(N), rng.standard_normal(N)], 1)
rain = bp(rain, 600, 9000) * .5 + bp(rain, 2500, 12000) * .25
# patter: random drop ticks
drops = np.zeros((N, 2))
nd = int(DUR * 140)
for k in range(nd):
    t0 = rng.uniform(0, DUR)
    if rng.uniform() > np.interp(t0, T[::480], rain_amt[::480]): continue
    L = int(SR * rng.uniform(.004, .02)); f = rng.uniform(1800, 6500)
    d = np.sin(2 * np.pi * f * np.arange(L) / SR * (1 - np.arange(L) / L * .4)) * np.exp(-np.arange(L) / L * 6) * rng.uniform(.1, .5)
    place(drops, stereo(d, rng.uniform(-.9, .9)), t0)
rain = (rain * .5 + drops) * rain_amt[:, None]

wind_mod = .55 + .45 * np.interp(T, np.arange(0, 51, 2.5), rng.uniform(-1, 1, 21))
wind = lp(np.stack([rng.standard_normal(N), rng.standard_normal(N)], 1), 380, 2) * 2.2
whistle = bp(rng.standard_normal(N), 620, 760, 2) * 1.2
wind = (wind + stereo(whistle) * .5) * wind_mod[:, None] * trk([[0, 1], [42, .8], [46, .55], [50, .4]], T)[:, None]

amb = rain * db(-14) + wind * db(-20)

# leaf drips (close-up shots near the big leaf)
drip = np.zeros((N, 2))
for t0 in np.arange(5.2, 22, 1.31):
    L = int(SR * .09); n = np.arange(L) / SR
    d = np.sin(2 * np.pi * (1400 - 5200 * n) * n) * np.exp(-n * 50)
    place(drip, stereo(d * .35, .3), t0 + rng.uniform(-.1, .1))
amb += drip * db(-10)

# ------------------------------------------------------------------ FOLEY
fx = np.zeros((N, 2))


def buzz(t0, t1, f0, gain_keys, rate_keys=None, pan=0.0, pulsed=False):
    L = int((t1 - t0) * SR); n = np.arange(L) / SR
    g = trk(gain_keys, n + t0)
    f = np.full(L, f0) if rate_keys is None else trk(rate_keys, n + t0)
    ph = np.cumsum(f) / SR
    saw = 2 * (ph % 1) - 1
    jitter = 1 + .15 * np.interp(n, np.arange(0, n[-1] + .2, .05), rng.uniform(-1, 1, int((n[-1] + .2) / .05) + 1))
    s = bp(saw, 120, 2400) * jitter
    if pulsed:  # slow, effortful flaps
        s = s * (.35 + .65 * np.clip(np.sin(2 * np.pi * 7.5 * n), 0, 1) ** 2)
    env = np.minimum(1, np.minimum(n / .08, (n[-1] - n) / .15 + 1e-3))
    place(fx, stereo(s * g * env, pan), t0)


# Lumi's wings: per-shot proximity gains
buzz(.9, 4.75, 205, [[.9, 0], [2, .04], [3.3, .09], [3.4, .35], [4.6, .5], [4.75, .45]], [[.9, 210], [4.75, 205]], -.2)
buzz(4.75, 21.6, 150, [[4.75, .45], [5.3, .3], [8, .3], [8.1, .12], [12.6, .12], [12.7, .26], [14.1, .3], [17.2, .34], [21.6, .3]], [[4.75, 205], [5.4, 150], [21.6, 150]], -.1)
buzz(21.6, 32.2, 210, [[21.6, .35], [25.2, .3], [27.9, .3], [28, .22], [32.2, .2]], None, .15)
buzz(32.0, 38.4, 190, [[32, .2], [34.6, .2], [34.7, .08], [38.2, .08], [38.4, .3]], None, .2)
buzz(38.3, 39.8, 120, [[38.3, .32], [39.4, .3], [39.8, 0]], [[38.3, 150], [39.8, 90]], .1, pulsed=True)


def rustle(t0, dur, gain, pan=0., bright=4000):
    L = int(dur * SR); n = np.arange(L) / SR
    s = bp(rng.standard_normal(L), 900, bright) * np.sin(np.pi * n / dur) ** 2 * (1 + .6 * np.sin(2 * np.pi * 23 * n))
    place(fx, stereo(s * gain, pan), t0)


# Noah tries to move his wing, settles, shivers
for t0, d, g in [(8.22, .28, .5), (8.55, .2, .35), (9.02, .32, .5), (9.4, .25, .25), (5.35, .25, .2), (21.7, .3, .3), (27.15, .25, .2)]:
    rustle(t0, d, g, .15)
# hops (soft pats on wet leaves)
for start, end, x in [(22.0, 24.6, .1), (27.94, 33.5, .0)]:
    k = np.ceil(start * 2.7)
    while k / 2.7 < end:
        t0 = k / 2.7; L = int(.06 * SR); n = np.arange(L) / SR
        s = lp(rng.standard_normal(L), 1800) * np.exp(-n * 70) * .8 + np.sin(2 * np.pi * 140 * n) * np.exp(-n * 60) * .4
        place(fx, stereo(s * (.55 if start > 27 else .7), x), t0)
        rustle(t0 + .005, .08, .12, x, 6000)
        k += 1
# flutter up into the nest + settle
for i in range(12):
    rustle(43.0 + i / 9, .1, .45, .05, 3000)
rustle(44.3, .5, .45, .05, 3500)
rustle(44.9, .4, .2, .05, 3000)
# Lumi lands softly
rustle(39.72, .12, .15, .1, 7000)

# light flicker: soft electric fizz
for a, b, g in [(18.1, 20.6, .10), (38.4, 42.7, .08)]:
    L = int((b - a) * SR); n = np.arange(L) / SR
    gate = (np.interp(n, np.arange(0, b - a + .1, .07), rng.uniform(0, 1, int((b - a + .1) / .07) + 1)) > .55).astype(float)
    gate = lp(gate, 40)
    s = bp(rng.standard_normal(L), 3000, 9000) * gate * np.sin(np.pi * n / (b - a)) * g
    place(fx, stereo(s, -.1), a)
# final flicker 42.05-42.6
L = int(.6 * SR); n = np.arange(L) / SR
s = bp(rng.standard_normal(L), 2000, 8000) * np.abs(np.sin(n * 26)) * np.exp(-n * 3) * .25
place(fx, stereo(s, 0), 42.05)

# ------------------------------------------------------------------ MAGIC SPARKLES
spark = np.zeros((N, 2))
PENTA = [86, 88, 90, 93, 95, 98, 100, 102]  # D6 E6 F#6 A6 B6 D7 E7 F#7


def bell(m, dur=1.6, amp=.2, bright=1.0):
    f = midi(m); L = int(dur * SR); n = np.arange(L) / SR
    s = (np.sin(2 * np.pi * f * n) * np.exp(-n * 2.2) + .35 * bright * np.sin(2 * np.pi * f * 2.76 * n) * np.exp(-n * 6)
         + .18 * bright * np.sin(2 * np.pi * f * 5.4 * n) * np.exp(-n * 11))
    s *= np.minimum(1, n / .003)
    return s * amp


def shimmer(t0, t1, density, amp, up=None, lo=0, hi=8):
    k = 0
    for tt in np.arange(t0, t1, 1 / density):
        if up is None: m = PENTA[rng.integers(lo, hi)]
        else:
            u = (tt - t0) / max(1e-3, t1 - t0); idx = int(np.clip(u * (hi - lo) + lo + (0 if up else 0), lo, hi - 1))
            m = PENTA[idx if up else hi - 1 - (idx - lo)]
        place(spark, stereo(bell(m, 1.4, amp * rng.uniform(.6, 1)), rng.uniform(-.6, .6)), tt + rng.uniform(0, .03))
        k += 1


shimmer(1.0, 2.4, 6, .05, up=True, lo=0, hi=6)       # the tiny light appears
shimmer(4.3, 4.6, 8, .06, lo=3, hi=7)                 # Lumi notices
shimmer(13.5, 14.0, 7, .05, up=True, lo=1, hi=6)      # light brightens on Noah's face
shimmer(18.9, 19.5, 6, .03, up=False, lo=0, hi=5)     # flicker (falling)
shimmer(20.85, 21.3, 9, .06, up=True, lo=2, hi=8)     # smile / decision
shimmer(26.55, 27.2, 12, .07, up=True, lo=0, hi=8)    # "make it count" flare
shimmer(32.7, 33.8, 9, .07, up=True, lo=0, hi=7)      # nest glow appears
shimmer(42.05, 42.6, 8, .03, up=False, lo=0, hi=6)    # final flicker
shimmer(44.5, 45.1, 8, .06, up=True, lo=2, hi=8)      # the new tiny light
shimmer(45.8, 48.2, 3.5, .035, lo=0, hi=8)            # forest glints
# soft "glow" swells (filtered noise breath) under key light moments
for t0, d, g in [(1.0, 1.8, .05), (13.4, 1.2, .04), (26.4, 1.4, .06), (32.6, 1.8, .06), (44.4, 1.8, .05)]:
    L = int(d * SR); n = np.arange(L) / SR
    s = bp(rng.standard_normal(L), 2500, 7000) * np.sin(np.pi * n / d) ** 2 * g
    place(spark, stereo(s, 0), t0)

# ------------------------------------------------------------------ SCORE
music = np.zeros((N, 2))
CH = {
    'Dsus': [38, 45, 57, 64], 'D': [50, 57, 62, 66], 'Bm': [47, 54, 59, 62], 'G': [43, 50, 59, 62], 'A': [45, 52, 61, 64],
    'D/F#': [42, 57, 62, 66], 'Em': [40, 47, 55, 59], 'A/C#': [49, 57, 64, 69], 'Asus': [45, 52, 62, 64],
}
CHORDS = [(1.0, 'Dsus', 7.0), (8.0, 'Bm', 2.5), (10.5, 'G', 2.5), (13.0, 'D', 2.5), (15.5, 'A', 2.5), (18.0, 'G', 2.5), (20.5, 'D/F#', 2.5),
          (23.0, 'Em', 2.5), (25.5, 'A', 2.5), (28.0, 'Bm', 2.0), (30.0, 'G', 1.0), (31.0, 'A', 1.0), (32.0, 'D', 2.5), (34.5, 'A/C#', 2.5),
          (37.0, 'Bm', 2.5), (39.5, 'G', 2.0), (41.5, 'Asus', .75), (42.25, 'A', .75), (43.0, 'G', 2.5), (45.5, 'D', 4.5)]


def piano(m, dur, vel):
    f = midi(m); L = int((dur + 2.5) * SR); n = np.arange(L) / SR
    s = np.zeros(L)
    for h in range(1, 9):
        fh = f * h * np.sqrt(1 + .0004 * h * h)
        if fh > 9000: break
        s += np.sin(2 * np.pi * fh * n + h) * (1 / h ** 1.25) * np.exp(-n * (.6 + h * .5 + f / 900))
    s *= np.minimum(1, n / .004)
    rel = np.ones(L); k = int(dur * SR); rel[k:] = np.exp(-(n[k:] - dur) * 3.5)
    ham = lp(rng.standard_normal(int(.02 * SR)), 3000) * np.exp(-np.arange(int(.02 * SR)) / SR * 300) * .15
    s[: len(ham)] += ham
    return s * rel * vel * (1 - (m - 60) * .006)


def strings(notes, t0, dur, amp, bright_keys, att=1.0, rel=1.6, pan=0.0):
    L = int((dur + rel) * SR); n = np.arange(L) / SR
    env = np.minimum(1, n / att) * np.where(n > dur, np.exp(-(n - dur) / rel * 3), 1)
    out = np.zeros(L)
    for m in notes:
        f = midi(m)
        for det in (-.07, 0, .06):
            ff = f * 2 ** (det / 12) * (1 + .0025 * np.sin(2 * np.pi * 5.2 * n + m))
            ph = np.cumsum(ff) / SR
            saw = np.zeros(L)
            for h in range(1, int(5000 / f) + 1):
                saw += np.sin(2 * np.pi * h * ph) / h
            out += saw
    dark, bright = lp(out, 900, 2), lp(out, 3200, 2)
    b = trk(bright_keys, n + t0)
    s = (dark * (1 - b) + bright * b) * env * amp / len(notes)
    place(music, stereo(s, pan), t0)


# pad / strings with a long swell into the peak
for t0, name, d in CHORDS:
    notes = CH[name]
    if t0 < 8:   amp = .05
    elif t0 < 18: amp = .065
    elif t0 < 32: amp = .065 + (t0 - 18) / 14 * .05
    elif t0 < 43: amp = .13
    else:        amp = .10 if t0 < 45 else .085
    bright = [[0, .1], [18, .2], [30, .45], [36, .7], [41, .75], [44, .4], [50, .2]]
    strings(notes, t0, d, amp, bright, att=.9 if t0 > 8 else 2.5, rel=1.8)
    # cello root an octave down from 18 s
    if t0 >= 18:
        strings([notes[0] - 12 if notes[0] > 40 else notes[0]], t0, d, .07 if t0 < 43 else .05, [[0, .15], [50, .25]], att=.4, rel=1.2, pan=-.2)

# piano: arpeggios (8 - 43 s), sparse at the end
for t0, name, d in CHORDS:
    if t0 < 8 or t0 >= 43: continue
    notes = CH[name]
    pat = [notes[0] + 12, notes[1] + 12, notes[2] + 12, notes[3] + 12, notes[2] + 12, notes[1] + 12]
    step = .42 if t0 < 32 else .36
    vel = .05 if t0 < 18 else .06 if t0 < 32 else .07
    k = 0; tt = t0
    while tt < t0 + d - .05:
        place(music, stereo(piano(pat[k % len(pat)], step * 1.6, vel), .15 * (1 if k % 2 else -1)), tt)
        tt += step; k += 1
    place(music, stereo(piano(notes[0], d, vel * 1.3), -.1), t0)

MELODY = [(8.1, 78, .5), (8.6, 76, .4), (9.0, 74, .8), (12.6, 69, .4), (13.0, 71, .4), (13.4, 74, 1.0), (16.4, 76, .4), (16.8, 78, .4), (17.2, 81, .9),
          (18.3, 79, 1.2), (19.6, 78, .6), (20.2, 76, .6), (20.9, 74, 1.1), (21.8, 76, .7), (27.0, 78, .5), (27.5, 81, 1.0), (28.6, 83, .8),
          (29.4, 81, .6), (30.0, 78, .9), (31.0, 76, 1.0), (32.0, 81, 1.6), (33.6, 78, .9), (34.5, 83, 1.1), (35.6, 81, .4), (37.2, 83, .5),
          (37.7, 86, 1.3), (39.0, 85, .8), (43.0, 81, 1.2), (44.3, 78, .7), (45.0, 76, .6), (45.6, 74, 2.6)]
for t0, m, d in MELODY:
    v = .085 if t0 < 32 else .1
    place(music, stereo(piano(m, d, v), .05), t0)
    if t0 >= 27 and t0 < 43:  # strings double the melody at the climax
        strings([m - 12], t0, d, .05, [[0, .5], [50, .6]], att=.15, rel=.8, pan=.1)

# celesta motif in the opening and the ending
for t0, m in [(1.6, 81), (2.3, 78), (3.0, 86), (3.9, 85), (6.4, 81), (7.4, 78), (46.2, 86), (46.9, 90), (47.6, 93)]:
    place(music, stereo(bell(m, 2.2, .06, .6), .3), t0)
# final gentle note
for m, v in [(62, .07), (69, .07), (74, .09), (86, .03)]:
    place(music, stereo(piano(m, 1.0, v), 0), 48.9)
place(music, stereo(bell(98, 3.0, .05, .4), .2), 49.0)
# low, warm "home" swell under the ending
strings([38, 45, 54], 45.5, 3.4, .06, [[0, .2], [50, .3]], att=1.5, rel=1.8)

# ------------------------------------------------------------------ DIALOGUE
meta = json.load(open(os.path.join(DLG_DIR, 'dialogue.json')))
dlg = np.zeros((N, 2))
for d in meta:
    w = wave.open(os.path.join(DLG_DIR, d['id'] + '.wav'))
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    pan = -.06 if d['speaker'] == 'lumi' else .06
    place(dlg, stereo(x, pan), d['start'])

# ------------------------------------------------------------------ MIX
ir_big = reverb_ir(3.4, 5500, 1)
ir_small = reverb_ir(.9, 7000, 2)
music = reverb(music, ir_big, .38)
spark = reverb(spark, ir_big, .5)
fx = reverb(fx, ir_small, .18)
dlg = reverb(dlg, ir_small, .09)
amb = reverb(amb, ir_small, .12)

# sidechain: duck music and rain under dialogue
env = lp(np.abs(dlg).sum(1), 6, 1)
env = np.clip(env / (np.percentile(env[env > 1e-4], 70) + 1e-9), 0, 1)
duck = 1 - .6 * env                      # about -8 dB
music_bus = music * db(-3) * duck[:, None]
amb_bus = amb * (1 - .5 * env)[:, None]
mix = dlg * db(1.5) + music_bus + amb_bus + fx * db(-6) * (1 - .45 * env)[:, None] + spark * db(-3)
speaking = env > .3
bed = music_bus + amb_bus + fx * db(-6) + spark * db(-3)
rms = lambda x, m: 20 * np.log10(np.sqrt((x[m] ** 2).mean()) + 1e-12)
print('during speech: dialogue %.1f dB, music %.1f dB, ambience+fx %.1f dB, whole bed %.1f dB' % (rms(dlg, speaking), rms(music_bus, speaking), rms(amb_bus + fx * db(-6) + spark * db(-3), speaking), rms(bed, speaking)))
print('music outside speech %.1f dB' % rms(music_bus, ~speaking))
# fade in / out
fade = np.clip(T / 1.0, 0, 1) * np.clip((DUR - T) / .9, 0, 1) ** .7
mix *= fade[:, None]
mix = mix / (np.abs(mix).max() + 1e-9) * .9
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
# stems for inspection
for name, x in [('music', music_bus), ('dialogue', dlg), ('ambience', amb_bus + fx * db(-6) + spark * db(-3))]:
    y = x / (np.abs(mix).max() + 1e-9) * .9 if False else x
    with wave.open(OUT.replace('.wav', f'_{name}.wav'), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(y / (np.abs(y).max() + 1e-9) * .9, -1, 1) * 32767).astype(np.int16).tobytes())
print('wrote', OUT)
