# THE LAST LIGHT — 50-second animated short

*Emotional adventure / fantasy · 1920×1080 · 24 fps · 2.39:1 letterbox · stereo · English*

> On a cold, rainy night a tiny firefly with very little light left chooses to spend it
> guiding a lost, injured baby bird home.

**Final film:** [`THE_LAST_LIGHT.mp4`](THE_LAST_LIGHT.mp4)
**Storyboard (frames from the finished film):** [`storyboard.jpg`](storyboard.jpg)

---

## What this is, and what it is not

Every frame and every sound in this film was **produced in code inside this repository**. No
stock footage, no generative video model and no recorded audio were used.

| Element | How it was made | Compared with a studio pipeline |
|---|---|---|
| Picture | Procedural **2.5D** renderer (`src/film.js`, HTML canvas): a perspective camera over a layered 3D world, real parallax, depth-of-field per depth bucket, character lighting, volumetric-style fog and moon rays, rain, film grain, letterbox. Rendered frame by frame in headless Chromium. | Not photoreal 3D. Characters are vector-drawn with gradients and lighting passes, not modelled, rigged and path-traced. The look is "illustrated feature" rather than "Pixar render". |
| Character animation | Keyframe tracks for every pose parameter: flight path, wing beat with motion blur, antennae, eyelids, blinks, pupils and gaze targets, brows, head tilt and raise, breathing, shivering, hops with squash, a flutter into the nest. | Hand-keyed procedurally. No mocap and no animator polish pass. |
| Lip sync | Driven by each spoken line's loudness envelope, measured at 24 fps (Lumi's mouth, Noah's beak). | Amplitude-based, not phoneme-accurate visemes. |
| Voices | **Piper** neural TTS, run locally. Two different voice models, pitch- and formant-shifted, EQ'd, with directed pauses and breaths. | Synthetic voices, not voice actors. Natural-sounding but less nuanced. |
| Score | Original composition in D major, synthesised in numpy: piano, string pads, cello, celesta, convolution reverb. | Synth instruments, not an orchestra or sample library. |
| Sound design | Synthesised rain and drop patter, wind, leaf drips, wing buzz (slows when Lumi stops, struggles when she is exhausted), feather rustles, hops, light-flicker fizz, magic sparkles. | Fully synthetic. No Foley recordings. |
| Mix | Music and ambience are side-chain ducked under dialogue, loudness-normalised to −16 LUFS, −1.5 dBTP. | Automated mix, no mixing engineer. |

---

## Characters

### LUMI — the firefly
- **Look (locked, identical in every shot):** a tiny golden-yellow body (thorax, segmented abdomen, round
  head with an amber cap), very large **emerald-green eyes** with two highlights, two short antennae with
  glowing tips, translucent veined wings with an iridescent edge, tiny arms and legs, and a soft blush.
- **The light:** the lower abdomen is a lantern. Its intensity is one animated value that drives
  the lantern colour (white-gold when strong, ember-orange when weak), the halo, the warm light on Noah
  and the forest, warm-tinted raindrops near her, puddle reflections and a light pool on the path.
- **Acting rules:** antennae rise when surprised and droop when exhausted; eyes widen when startled;
  the head tilts when curious; the light brightens when determined and flickers when afraid or spent;
  wings slow to a visible flutter when struggling, then fold when she lands.
- **Voice:** Piper `en_US-hfc_female-medium`, shifted up 3 semitones with formants shifted.
  Median pitch is about **266 Hz**: young, bright, gentle. The last line is slower and breathier, with a tired inhale.

### NOAH — the baby bluebird
- **Look:** a round sky-blue body, an oversized head with baby crest fluff, a white throat, cheek and belly,
  a white wing-bar detail, scalloped feather texture, **large dark-brown eyes**, a small orange
  beak, orange-pink feet, and a short tail. Rain beads on his head early on. The near wing is injured
  (it droops, with a ruffled feather).
- **Acting rules:** shivers in the rain (it fades as he feels safe); tries to lift the hurt wing and
  winces; lowers his head when sad; slowly raises it when reassured; his eyes catch Lumi's warm
  light and later the glow of the nest; his brows carry worry; he hops after Lumi; at the end he
  flutters up and nestles in.
- **Voice:** Piper `en_GB-alba-medium` (a different speaker and accent), shifted up 1 semitone with formants
  preserved. Median pitch is about **215 Hz**, lower and softer than Lumi. A tremolo on the first line makes it shaky;
  he speaks steadier as the film goes on.

The same model, pitch and processing are used for every line of each character, so the voices never
swap or drift. Only one character speaks at a time; the other listens and reacts.

---

## Storyboard and timing (as produced)

| Time | Shot | Action | Dialogue |
|---|---|---|---|
| **SCENE 1 — THE DISCOVERY** |||
| 00:00–03:4 | Wide establishing shot; slow dolly between wet trunks, rain, fog | A tiny golden light appears far off between the trees | — |
| 03:4–05:1 | Medium tracking shot on Lumi | Lumi flies in, stops mid-air, wings slow, antennae shoot up | — |
| 05:1–08:0 | Slow push-in two-shot | Reveals Noah shivering under a big wet leaf; he looks up nervously | **Lumi:** "Hey… are you okay?" |
| **SCENE 2 — THE PROBLEM** |||
| 08:0–12:6 | Close-up on Noah (Lumi soft in the foreground glow) | Noah tries to lift his wing, winces, lowers his head | **Noah:** "I… I can't find my way home." |
| 12:6–14:1 | Medium two-shot | Lumi moves closer; her light warms Noah's face | — |
| 14:1–17:2 | Close-up on Lumi | Reaches out gently, smiles; Noah slowly raises his head | **Lumi:** "Don't worry. I'll help you." |
| **SCENE 3 — THE SACRIFICE** |||
| 17:2–21:4 | Extreme close-up push-in on Lumi | She looks down at her lantern; it flickers; fear, then a smile | — |
| 21:4–25:2 | Medium side shot | Lumi flies ahead; Noah steps out and follows | **Noah:** "But… your light is fading!" |
| 25:2–27:9 | Close-up on Lumi, turned back to Noah | Determination; the light flares | **Lumi:** "Then let's make it count." |
| 27:9–32:0 | Tracking shot along the path | Lumi lights the path, Noah hops behind, ferns pass in the foreground | — |
| **SCENE 4 — THE LAST LIGHT** |||
| 32:0–34:6 | Crane-up reveal | The nest tree; Lumi rises to it and a warm light blooms in the nest | — |
| 34:6–38:2 | Close-up on Noah | He recognises home, his eyes brighten, then he turns to Lumi | **Noah:** "You brought me home…" |
| 38:2–43:0 | Close-up on Lumi at the nest | Struggling flaps, a gentle descent onto the rim, a weak smile, one final flicker; the rain stops | **Lumi:** "That's what light is for." |
| **SCENE 5 — FINAL MOMENT** |||
| 43:0–50:0 | Hold, then a slow pull-back to a wide shot | Noah flutters into the nest beside Lumi; a tiny new warm light appears beside her and her glow returns; clouds clear, moonlight and glints fill the forest | Title card: *"Even the smallest light can guide someone home."* Fade to black on a final gentle note |

---

## Rebuilding the film

Requirements: Python 3 (`numpy`, `scipy`, `piper-tts`), Node with `playwright` and Chromium, `ffmpeg`
(with `rubberband`).

```bash
# 1. voices (download the two Piper voices into ./voices first)
python3 src/voices.py voices build/audio/dialogue
# 2. score, sound design, mix
python3 src/audio.py build/audio/dialogue build/audio/mix_raw.wav
# 3. picture (1200 frames; split across workers if you like)
node src/render.js build/frames 0 1200
# 4. master
ffmpeg -framerate 24 -i build/frames/f%05d.jpg -i build/audio/mix_raw.wav \
  -af loudnorm=I=-16:TP=-1.5:LRA=11 -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p \
  -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest THE_LAST_LIGHT.mp4
```

`node src/preview.js outdir 6.5 19.4 46.2` renders individual timestamps for review.

## Credits and licences
- Picture, animation, music and sound design: original, generated by the code in `src/`.
- Voices: [Piper](https://github.com/rhasspy/piper) TTS. Lumi uses `en_US-hfc_female-medium`, trained on
  Hi-Fi-CAPTAIN, which is **CC BY-NC-SA 4.0 (non-commercial)**. Noah uses `en_GB-alba-medium`, trained on
  the Edinburgh "alba" dataset, which is CC BY 4.0. **For any commercial use, replace Lumi's voice with a
  commercially licensed voice or a voice actor.**
- Font: Cormorant Garamond (SIL Open Font License; see `src/fonts/OFL.txt`).
