# Scene 01: The Desert Reveal (0:00–0:12): revision 2, for review

**Review file:** `../../previews/HARWEEL_Sc01_DesertReveal_rev2_1080p24.mp4`

**Output spec (checked with ffprobe after every encode):**
- 1920 × 1080, 16:9, square pixels;
- 24 fps constant, 288 frames, 12.0 s;
- H.264 High, yuv420p, BT.709;
- AAC-LC 48 kHz stereo, 320 kb/s.

**How that spec is produced:**
- The frames are rendered by Blender (`sc01.blend`, Cycles) at 1920 × 1080, 100 %. `encode_sc01.sh` never rescales.
- The encode refuses frames that are not 1920 × 1080, or fewer than 288 frames.
- In-app players may show a downscaled proxy (for example 910 × 512, 30 fps). Download the attached file to check the master. Its SHA-256 is printed by the encode script and listed in the delivery notes.

**Delivered master: checked with ffprobe on the encoded file**

| Property | Value |
|---|---|
| Video | H.264 High, level 5.0; yuv420p; BT.709 (TV range); about 6.95 Mb/s |
| Frame size | 1920 × 1080; SAR 1:1; DAR 16:9 |
| Frame rate | 24/1 constant; 288 frames |
| Audio | AAC-LC, 48 kHz, stereo, about 307 kb/s; −16.8 LUFS integrated; −3.3 dBTP true peak |
| Duration and size | 12.000 s; 10,901,084 bytes |
| SHA-256 | `a5683a1aa75a2fbf99575bb1b5bd38e4d60f6b6f290e41823593719713969b45` |

## What changed from revision 1

| Review note | Change |
|---|---|
| Export spec | Verified on the master file; the review copy is now delivered as a download attachment with its checksum. The encode script checks frame size and count. |
| Basic CGI look | New sunrise lighting direction (the sun east-north-east, as at a summer sunrise in southern Oman); rim light and long shadows; a warm sun glow; stylised high clouds; bevelled edges on buildings, tanks, flare and manifold; lit windows, lamp heads and red aviation lights (the plant at dawn); windsocks; compositor bloom, a gentle teal/amber grade and a vignette; motion blur. |
| Facility accuracy | Plant materials and building types follow the source photos (see the table below). On-screen caption 4.3–8.8 s: *"Illustrative visualisation · not the actual Rabab Harweel facility layout"*. |
| Shot 1D | The sand seam is gone. Three changes fix it: new high-resolution ground around the manifold (the old sand mound is removed); the underground layer panels are fully invisible until the cut, so their edge never shows through the sand; and the camera is held above the surface through frame 251's motion-blur interval, so nothing buried ghosts through. The pipe-bend close-up ending is replaced by a designed transition: see below. |
| Flat horizon | The distant ridges are deleted. The sand drifts in the foreground are lowered; the horizon is a flat plain as in the photos. |
| Branding | No PDO logo, symbol or marking anywhere in the scene. |

## Shots

| Shot | Frames | Time | Camera | Content |
|---|---|---|---|---|
| 1A | 1–96 | 0:00–0:04 | 65 mm, low glide ~10 m over the sand drifts | The plant, its columns and the flare silhouetted against the sunrise glow on a flat horizon; high clouds catching the light. |
| 1B | 97–168 | 0:04–0:07 | 35 mm, descending track | Along the access road to the gate: racks, modules, tanks, columns, flare, windsock and light poles; rim-lit by the low sun. |
| 1C | 169–216 | 0:07–0:09 | 50 mm lateral dolly, f/4 | Export-line manifold: flanges, gate valves with red handwheels, a gauge and sleepers. |
| 1D | 217–288 | 0:09–0:12 | 35 mm | **Transition into the underground** (below). |

### 1D transition: "the earth opens"

1. **f220–241:** a spark appears on the sand in front of the manifold (f220) and draws out into a thin line of warm light. It is the cutaway's signature edge, used again in later scenes.
2. **f238–251:** the camera dives towards the line and into the sand.
3. **f252:** the camera passes below the surface. From this frame the world is **sliced open** along the line: everything in front of it is removed (scene property `cut_on`), and the camera is inside the earth facing the section.
4. **f252–288:** the camera pulls back and rises to a three-quarter view.
   - It shows the plant standing on the surface above the opened ground, with layered earth beneath fading into deep navy.
   - A band of light sweeps down the layers (`sweep_z`).
   - Scene 02/03 continue from this frame, so there is no fade-out.

**Sound:**
- a rising shimmer while the line draws;
- a whoosh into the sand;
- a deep soft impact at the cut;
- the surface ambience turns muffled ("heard through the ground");
- a low earth drone, and a descending shimmer that follows the light sweep.

**Narration** (4.2–9.9 s): *"Deep beneath the deserts of southern Oman… lies a remarkable engineering story."* The second half lands as the line draws.

## Accuracy

| Element | Basis |
|---|---|
| Flat gravel plain, flat hazy horizon | Source photos (all four) |
| White steel process modules, silver pipe racks, air-cooler decks with fan grids | Source photos 1, 2 and 4 |
| Pale-blue and light-grey clad houses, a large pitched-roof hall | Source photos 1 and 4 |
| Beige admin building, red-roofed entrance | Source photo 3 |
| White storage tanks, slender guyed flare stack | Source photos 1 and 3 |
| Grey asphalt roads with dashed lines, fences | Source photos 2, 3 and 4 |
| **Layout, sizes, number and position of every unit** | **Illustrative: not the real plant** (on-screen caption) |
| Windsocks, lamp posts, aviation lights, lit windows | Generic oil-and-gas site features; not taken from the photos |
| Valve manifold | Generic exterior pipe equipment; no internals; the dial has no markings |
| Underground layers in 1D | **Generic near-surface layers, illustrative and not to scale** (on-screen caption). The source only gives "oil trapped in rock between salt layers, 3–5 km deep"; that is shown later, in Scene 03 (Asset A). No oil, wells or reservoir are shown in this scene. |
| PDO logo or markings | None in this scene (see `../../brand/BRAND_RULES.md`) |

## Rebuild

```
cd ../../assets/env_harweel && python3 build_env.py Harweel_Environment.blend
cd ../../scenes/sc01_desert_reveal && python3 sc01_build.py ../../assets/env_harweel/Harweel_Environment.blend sc01.blend
python3 render_sc01.py sc01.blend FRAMES 1 288        # Cycles CPU, 1920x1080, 16 spp adaptive + OpenImageDenoise, motion blur, compositor
python3 sc01_audio.py audio/sc01_mix.wav
./encode_sc01.sh FRAMES audio/sc01_mix.wav ../../previews/HARWEEL_Sc01_DesertReveal_rev2_1080p24.mp4
```

- `sc01.blend` **links** the environment asset (relative path), so keep the `film16x9` folder structure intact.
- The transition is driven by three keyframed custom properties on the scene: `cut_on`, `sweep_z` and `sweep_amt`. Every environment material reads them. In any other scene they are absent, so the world is whole.
