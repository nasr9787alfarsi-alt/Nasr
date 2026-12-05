"""V2 voices: Kokoro TTS (two distinct male English voices) + phoneme-timed visemes for lip-sync.

Usage: python3 voices_v2.py KOKORO_DIR WORK_DIR
Writes WORK_DIR/vo/*.wav (48 kHz mono) and WORK_DIR/timeline.json with per-frame
viseme tracks ("vis") and loudness envelopes ("env") for every line.
"""
import json, os, re, subprocess, sys
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
from script_v2 import SHOTS, VOICES, GAP, GAP_SAME

FPS, SR = 30, 48000
kdir, work = sys.argv[1], sys.argv[2]
os.makedirs(f"{work}/vo", exist_ok=True)
K = Kokoro(f"{kdir}/kokoro-v1.0.onnx", f"{kdir}/voices-v1.0.bin")

# pronunciation fixes for Omani place names (closer to the Arabic) and acronyms
FIX = {"en-us": {"Zalzala": "zælzˈælə", "Sakhiya": "sˈɑːkiːjə", "Raysut": "ɹeɪsˈuːt", "Marmul": "mɑːɹmˈuːl",
                 "Salalah": "səlˈɑːlə", "Oman": "oʊmˈɑːn", "psi": "pˌiːˌɛsˈaɪ", "Rabab": "ɹæbˈæb"},
       "en-gb": {"Zalzala": "zalzˈalə", "Sakhiya": "sˈɑːkiːjə", "Raysut": "ɹeɪsˈuːt", "Marmul": "mɑːmˈuːl",
                 "Salalah": "səlˈɑːlə", "Oman": "əʊmˈɑːn", "psi": "pˌiːˌɛsˈaɪ", "Rabab": "ɹabˈab"}}


def phonemes(text, lang):
    ph = K.tokenizer.phonemize(text, lang)
    for w, rep in FIX[lang].items():
        if re.search(rf"\b{w}\b", text):
            ph = ph.replace(K.tokenizer.phonemize(w, lang).strip(), rep)
    return ph


VIS_OF = [("BMP", "pbm"), ("TH", "θðfv"), ("CH", "ʃʒʧʤ"), ("L", "l"), ("R", "ɹr"), ("U", "uʊw"),
          ("O", "oɔɒ"), ("AEI", "aæɑɛeɪiʌəɜɐ"), ("CDG", "kgŋdtnszjhxɾʔ")]
WEIGHT = {"AEI": 1.4, "O": 1.5, "U": 1.2, "BMP": 0.8, "TH": 0.9, "CH": 1.0, "L": 0.8, "R": 0.9, "CDG": 0.7}


def viseme_seq(ph):
    seq = []
    for c in ph:
        if c in " .,;:!?—…":
            seq.append(("REST", 0.0))
            continue
        for v, chars in VIS_OF:
            if c in chars:
                if seq and seq[-1][0] == v:
                    seq[-1] = (v, seq[-1][1] + WEIGHT[v] * 0.6)
                else:
                    seq.append((v, WEIGHT[v]))
                break
    return [s for s in seq if s[0] != "REST" or s[1] == 0.0]


def synth(spk, text, out):
    voice, lang, speed = VOICES[spk]
    ph = phonemes(text, lang)
    a, sr = K.create(ph, voice=voice, speed=speed, lang=lang, is_phonemes=True)
    raw = out + ".raw.wav"
    sf.write(raw, a, sr)
    eq = ("highpass=f=80,equalizer=f=160:t=q:w=1:g=2,equalizer=f=4000:t=q:w=1.2:g=2,"
          "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,"
          "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
          "silenceremove=start_periods=1:start_threshold=-45dB,areverse")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", eq, "-ar", str(SR), "-ac", "1", out], check=True)
    os.remove(raw)
    a, _ = sf.read(out)
    hop = SR // FPS
    n = len(a) // hop + 1
    env = np.array([np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2) + 1e-9) if i * hop < len(a) else 1e-5 for i in range(n)])
    env = np.clip((20 * np.log10(env) + 42) / 26, 0, 1)
    voiced = env > 0.12
    # distribute the viseme sequence over voiced frames; REST markers snap to silent gaps
    seq = viseme_seq(ph)
    words = [[]]
    for v, w in seq:
        if v == "REST":
            if words[-1]:
                words.append([])
        else:
            words[-1].append((v, w))
    words = [w for w in words if w]
    # voiced runs
    runs, i = [], 0
    while i < n:
        if voiced[i]:
            j = i
            while j < n and voiced[j]:
                j += 1
            runs.append((i, j)); i = j
        else:
            i += 1
    vis = ["REST"] * n
    flat = [x for w in words for x in w]
    tot_w = sum(w for _, w in flat) or 1
    tot_f = sum(b - a_ for a_, b in runs) or 1
    # map cumulative phoneme weight -> cumulative voiced frame index
    frames = [f for a_, b in runs for f in range(a_, b)]
    cw = 0.0
    for v, w in flat:
        f0 = int(cw / tot_w * tot_f); cw += w
        f1 = max(f0 + 1, int(cw / tot_w * tot_f))
        for k in range(f0, min(f1, len(frames))):
            vis[frames[k]] = v
    return len(a) / SR, env.round(3).tolist(), vis, ph


t, prev = 0.0, None
timeline = []
for sid, vis_name, lines, hold in SHOTS:
    shot = {"id": sid, "vis": vis_name, "start": round(t, 3), "lines": []}
    t += 0.3
    for k, (spk, text, mood) in enumerate(lines):
        f = f"{work}/vo/{sid}_{k}.wav"
        dur, env, vis, ph = synth(spk, text, f)
        if prev is not None and k > 0:
            t += GAP_SAME if prev == spk else GAP
        shot["lines"].append({"spk": spk, "text": text, "mood": mood, "wav": f, "start": round(t, 3),
                              "dur": round(dur, 3), "env": env, "vis": vis, "ph": ph})
        t += dur
        prev = spk
    t += hold
    shot["end"] = round(t, 3)
    timeline.append(shot)
    print(f"{sid:4s} {vis_name:15s} {shot['start']:7.2f} -> {shot['end']:7.2f}")

json.dump({"fps": FPS, "duration": round(t, 3), "shots": timeline}, open(f"{work}/timeline.json", "w"))
print("TOTAL", round(t, 2), "s")
