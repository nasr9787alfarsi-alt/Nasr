# Scene 02 — The History of Harweel (pre-production / visual development)

**Status: PROPOSAL, awaiting the director's approval.** This is not a production build. There is no full render,
no animatic and no sound yet. The full plan is in **[SC02_PREPRODUCTION.md](SC02_PREPRODUCTION.md)**:

- A: historical fact sheet, verified against the source;
- B: blueprint;
- C: shot-by-shot storyboard;
- D: development frames;
- E: asset list;
- F: sound plan;
- G: Blender feasibility;
- H: decisions for the director.

## Files

| File | What it is |
|---|---|
| `sc02_build.py` | Builds `sc02.blend` from the approved `../sc01_desert_reveal/sc01.blend`. The Scene 01 file is opened read-only and never saved over. Adds the two time layers, the timeline, the animated scene properties, `CAM_2_Journey` and the `SC02_Post` compositor. |
| `sc02_timeline.py` | The Scene 02 assets: the seam, the 1997 ground, the years (sand-cast 1997, glass and oil 2004, dormant 2014/2019/2024), the Harweel cluster outlines, the first-oil stream, the sand slide, the time-ring front and the hourglass funnel. |
| `render_sc02.py` | Renders frames. Per frame, it enables only the view layers the time ring needs and passes the ring radius to the compositor. |
| `package_sc02.sh` | Packages the development frames: renamed, captioned copies, the storyboard and 1997 sheets, SHA-256 list and a stored ZIP. |
| `sc02.blend` | The built scene. It links the environment library (`../../assets/env_harweel/`) with relative paths, so keep the repository layout. |

## Rebuild and render

```bash
cd harweel-film/film16x9/scenes/sc02_history
python3 sc02_build.py                                     # -> sc02.blend (about 5 s)
python3 render_sc02.py sc02.blend OUT 322,420,636,712,750 0 1 100   # the five development frames
python3 render_sc02.py sc02.blend LIFT 380,392,404,416,428,440,456,480 0 1 50  # the 1997 lift, 8 positions
NO_MBLUR=1 python3 render_sc02.py sc02.blend BLK 300 760 20 25 8     # camera blocking, 24 positions
./package_sc02.sh OUT BLK LIFT ../../previews/sc02_dev
```

These need Blender 5.3 as the Python `bpy` module, and the fonts Inter Display SemiBold and Inter Medium (they are
packed into the `.blend` at build time).

## Design summary

- The Scene 01 section line becomes a **seam of time**, 8 m per year, running east towards the sunrise.
- The Scene 01 pulse brakes and stops on 1997. A **time ring** returns the world to 1997: two view layers, mixed in the
  compositor by the Position pass.
- **1997** is cast in sand. It lies face-up under the surface, lifts on its baseline, and the sand slides off it.
- **2004** is a glass shell that forms from the sand upwards and fills with oil. The Harweel cluster (illustrative
  outlines) draws itself on the sand, Zalzala fills with amber, and first oil rises from it.
- **2014, 2019 and 2024** stand dormant ahead. They are proposed to awaken in Scenes 06, 07 and 08.
- The sand at 1997 drains like an hourglass, and the camera dives through it into Scene 03.
- No logos appear in this scene.
