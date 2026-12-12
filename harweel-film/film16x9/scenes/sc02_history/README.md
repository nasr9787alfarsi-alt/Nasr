# Scene 02 — The History of Harweel (motion development)

**Status: FINAL CORRECTIONS — CORRECTED ANIMATIC FOR FINAL REVIEW.** The director's "Director's Review — Scene 02
Final Animatic / Final Focused Corrections Required" asked for focused corrections without rebuilding the scene: 1997
framing, subtitles and motion blur; an explicit 2004 first-oil flow; readable future years; a continuous descent. They
are listed in **[SC02_FINAL_CORRECTIONS.md](SC02_FINAL_CORRECTIONS.md)** (review package:
`../../previews/sc02_final_corrections/`). **The master render has not been started and Scene 03 production has not
been started**; both wait for the director.

- **[SC02_FINAL_CORRECTIONS.md](SC02_FINAL_CORRECTIONS.md)**: the final corrections. Where it differs from the
  documents below, it is current.
- **[SC02_FINAL_POLISH.md](SC02_FINAL_POLISH.md)**: the final polish (2004 oil accents, wide-view 1997 turn, the
  Scene 03 hand-off proposal, the master render specification).
- **[SC02_REV3B_CHANGES.md](SC02_REV3B_CHANGES.md)**: revision 3B.
- **[SC02_REV3_CHANGES.md](SC02_REV3_CHANGES.md)**: revision 3: the 2004 first-oil sequence (glass vessel and glass
  pipe), the 1997 transformation without remnants, the recomposed wide timeline, the angled descent into a receding
  geological cliff. Where it differs from the documents below, it is current.
- **[SC02_REV2_CORRECTIONS.md](SC02_REV2_CORRECTIONS.md)**: revision 2: the final descent (angled, into a layered
  rock chamber), timeline readability, the 2004 first-oil event, the 1997 transformation, narration timing and the
  technical clean-up. Where it differs from SC02_MOTION.md, it is current.
- **[SC02_MOTION.md](SC02_MOTION.md)**: the motion stage: the decisions as applied, the spacing calculation, the visual
  refinements, the camera motion pass, timing, narration and accuracy, temp sound, the animatic and what it shows.
- **[SC02_PREPRODUCTION.md](SC02_PREPRODUCTION.md)**: the pre-production plan (fact sheet, blueprint, storyboard,
  assets, sound plan, feasibility).

## Files

| File | What it is |
|---|---|
| `sc02_build.py` | Builds `sc02.blend` from the approved `../sc01_desert_reveal/sc01.blend`. The Scene 01 file is opened read-only and never saved over. Adds the two time layers, the timeline, the animated scene properties, `CAM_2_Journey` and the `SC02_Post` compositor. |
| `sc02_timeline.py` | The Scene 02 assets: the seam, the 1997 ground, the years (sand-cast 1997, glass and oil 2004, dormant 2014/2019/2024), the Harweel cluster outlines, the first-oil stream, the sand slide, the time-ring front and the hourglass funnel. |
| `render_sc02.py` | Renders frames. Per frame, it enables only the view layers the time ring needs and passes the ring radius to the compositor. |
| `package_sc02.sh` | Packages the development frames: renamed, captioned copies, the storyboard and 1997 sheets, SHA-256 list and a stored ZIP. |
| `sc02_audio.py` | The TEMP soundtrack for the animatic: synthesised sound design, temp score and the TEMP narration (synthetic placeholder voice). Writes the narration cue times as JSON. |
| `make_animatic_sc02.py` | Assembles the animatic: Scene 01 lead-in + Scene 02 frames, burn-ins (shot, frame, film time, temp subtitles, accuracy captions), the approved Scene 01 mix under the lead-in and the Scene 02 temp mix. |
| `sc02_spacing_diagram.py` | Draws the time-spacing plan diagram from the scene's own constants. |
| `package_sc02_motion.sh` | Packages the motion-stage review: animatic, updated frames, spacing diagram, SHA-256 list and a stored ZIP. |
| `package_sc02_rev2.sh` | Packages the revision 2 review: the revised animatic, the final 1.5 s descent preview (real speed, then half speed) and its frame strip, the wide frame and 2004 first-oil frames (plain and captioned), contact sheet, spacing diagram, corrections report, SHA-256 list and a stored ZIP. |
| `package_sc02_rev3.sh` | Packages the revision 3 review: the revised animatic, the 2004 first-oil, wide-timeline and descent previews (real speed, then half speed), 1920×1080 stills (2004, wide, final frame, proposed Scene 03 opening), descent strip, contact sheet, report, SHA-256 list and a stored ZIP. |
| `package_sc02_corrections.sh` | Packages the final-corrections review: the corrected animatic, 1920×1080 key frames (plain and captioned), previews of 1997, the first oil, the wide view and the descent (real speed, then half speed), frame strips, before/after frames from the previous and corrected animatics, contact sheet, report, SHA-256 list and a stored ZIP. |
| `sc02.blend` | The built scene. It links the environment library (`../../assets/env_harweel/`) with relative paths, so keep the repository layout. |

## Rebuild and render

```bash
cd harweel-film/film16x9/scenes/sc02_history
python3 sc02_build.py                                     # -> sc02.blend (under a minute)
python3 render_sc02.py sc02.blend OUT 322,420,636,712,750 0 1 100   # the five development frames
python3 render_sc02.py sc02.blend LIFT 380,392,404,416,428,440,456,480 0 1 50  # the 1997 lift, 8 positions
NO_MBLUR=1 python3 render_sc02.py sc02.blend BLK 300 760 20 25 8     # camera blocking, 24 positions
./package_sc02.sh OUT BLK LIFT ../../previews/sc02_dev
```

Motion stage (the animatic: 480 frames at 640×360, 8 samples, motion blur on; plus the Scene 01 lead-in rendered
read-only from `sc01.blend`):

```bash
RES=640x360 python3 render_sc02.py sc02.blend ANIM 289 768 1 100 8
python3 ../sc01_desert_reveal/render_sc01.py ../sc01_desert_reveal/sc01.blend LEAD 241 288 1 50 8   # read-only
python3 sc02_audio.py AUD/sc02_temp.wav AUD/cues.json
python3 make_animatic_sc02.py LEAD ANIM AUD/sc02_temp.wav ../sc01_desert_reveal/audio/sc01_mix.wav AUD/cues.json animatic.mp4
python3 sc02_spacing_diagram.py spacing.png
python3 render_sc02.py sc02.blend FULL 330,420,636,724,750,768 0 1 100 16   # the six updated frames, 1920x1080
./package_sc02_motion.sh FULL animatic.mp4 ANIM spacing.png ../../previews/sc02_motion
```

Revision 2 (the same animatic commands, then the descent at 960×540 and three 1920×1080 frames):

```bash
RES=960x540 python3 render_sc02.py sc02.blend DESC 733 768 1 100 16      # the final 1.5 s
python3 render_sc02.py sc02.blend STILLS 636,664,708 0 1 100 16          # first oil x2, the wide frame
./package_sc02_rev2.sh STILLS animatic.mp4 ANIM DESC AUD/sc02_temp.wav spacing.png SC02_REV2_CORRECTIONS.md ../../previews/sc02_motion_rev2
```

Two renders of Scene 02 at once need about 8 GB of memory; with the Scene 01 lead-in as a third, the machine's 14 GB
limit was exceeded. Set `THREADS=2` on each render when running two side by side.

These need Blender 5.3 as the Python `bpy` module, and the fonts Inter Display SemiBold and Inter Medium (they are
packed into the `.blend` at build time).

## Design summary

- The Scene 01 section line becomes a **seam of time**, 8 m per year, running east towards the sunrise.
- The Scene 01 pulse brakes and stops on 1997. A **time ring** returns the world to 1997: two view layers, mixed in the
  compositor by the Position pass.
- **1997** is cast in sand. It lies face-up under the surface, lifts on its baseline, and the sand slides off it.
- **2004** is a glass shell that forms from the sand upwards and fills about two thirds with oil. The Harweel cluster (illustrative
  outlines) draws itself on the sand, Zalzala fills with amber, and first oil rises from it.
- **2014, 2019 and 2024** stand dormant ahead. They are proposed to awaken in Scenes 06, 07 and 08.
- The sand at 1997 drains like an hourglass, and the camera dives through it into Scene 03.
- No logos appear in this scene.
