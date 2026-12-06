# Scene 01: The Desert Reveal (0:00–0:12): preview for approval

**Preview:** `../../previews/HARWEEL_Sc01_DesertReveal_preview_1080p24.mp4`
**Format:** 1920×1080, 24 fps, H.264 High, yuv420p BT.709; AAC 48 kHz stereo 320 kb/s · 288 frames / 12.0 s

## Shots

| Shot | Frames | Camera | Content |
|---|---|---|---|
| 1A | 1–108 | 35 mm aerial, ~65 m altitude, slow push | Side-lit dune field (low morning sun from the south-east). The access road leads to the plant and its flare on the horizon, with faint far ridges in the haze. |
| 1B | 109–192 | 35 mm, descending track | Plant grows in frame: gate, fence, roads, process modules, pipe racks with air-cooler decks, tanks, columns, flare. |
| 1C | 193–252 | 50 mm lateral dolly, f/4, focus on the valves | Export-line manifold: flanged lines, gate valves with red handwheels, a pressure gauge, sleepers, long shadows. |
| 1D | 253–288 | 35 mm, eased tilt down | Along the pipe elbows to where the lines bend down into the sand. The camera ends close on the last elbow entering the ground and the scene fades out: the hand-off to the underground world. |

## Sound

- **Layers:** wind (from silence), low D drone, original D-minor score with a soft discovery motif, distant plant hum and flare roar (1B), and close pipe resonance with two metal ticks (1C).
- **Transition (1D):** a descending whoosh and a soft sub-impact.
- **Narration:**
  - "Deep beneath the deserts of southern Oman… lies a remarkable engineering story."
  - Narrator voice is Kokoro `bm_lewis` (synthetic), at 3.3–9.0 s.
  - The music and ambience duck about 8 dB under the narration.
- **Mix:** -16 LUFS integrated, peak -1 dBFS.
- **Source:** all synthesised by `sc01_audio.py`. No third-party audio.

## Accuracy notes

- The plant is an **illustrative** reconstruction. Its look (white steel modules, air-cooler decks over racks, silver pipe racks, grey and pale-blue clad houses, beige admin buildings, slender flare, grey roads, fences) follows the 4 aerial photos in the source. **The layout is not the actual Rabab Harweel layout.**
- The dune field in the opening and the faint ridges on the horizon are cinematic mood, as the blueprint asks. The ground around the plant is kept flat, as in the photos.
- The valve manifold is generic **exterior** pipe equipment (flanges, gate valves, a gauge). No internals are shown, and the dial has no markings or numbers.
- **No PDO logo or marking appears in this scene.** See `../../brand/BRAND_RULES.md`.

## Rebuild

```
cd ../../assets/env_harweel && python3 build_env.py Harweel_Environment.blend
cd ../../scenes/sc01_desert_reveal && python3 sc01_build.py ../../assets/env_harweel/Harweel_Environment.blend sc01.blend
python3 render_sc01.py sc01.blend FRAMES 1 288          # Cycles CPU, 14 spp adaptive + OpenImageDenoise (~45 s/frame wide, ~95 s/frame close-ups, 4 CPU cores)
python3 sc01_audio.py audio/sc01_mix.wav
./encode_sc01.sh FRAMES audio/sc01_mix.wav ../../previews/HARWEEL_Sc01_DesertReveal_preview_1080p24.mp4
```

- `sc01.blend` **links** the environment asset (relative path), so keep the `film16x9` folder structure intact.
- Haze, sky and sun can be tuned per render with environment variables. See `render_sc01.py`.

## Known preview issues (to fix before final)

- **Shot 1D:** a thin dark seam shows in the sand where the high-resolution dune patch meets the base terrain, next to the elbows. It also shows faintly at the top right of the last frames.
- **Shot 1D ending:** the shot ends on the pipe elbow rather than a frame full of sand. A slightly longer tilt would give a cleaner hand-off into Scene 02.
