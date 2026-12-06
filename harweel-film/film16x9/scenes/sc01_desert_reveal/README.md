# Scene 01: The Desert Reveal (0:00–0:12): revision 3, stills for approval

**Status: Art Director's approval gate.** Only the five stills below exist for revision 3. The full 288-frame render
has **not** been started. It waits for explicit approval. Scene 02 has not been started.

**Stills:** `../../previews/sc01_rev3_stills/`
- `HARWEEL_Sc01_rev3_FrameA … FrameE.png`: the plain Cycles renders.
- `…_captioned.png`: the same image with the on-screen caption the film shows at that moment.
- `SHA256SUMS.txt`: checksums for every file.
- `HARWEEL_Sc01_rev3_stills.zip`: everything above in one uncompressed (stored) ZIP.

Every still is rendered by `render_sc01.py` from `sc01.blend`, built by `sc01_build.py` from the rebuilt environment
asset, at the production settings:
- 1920 × 1080 (100 %), Cycles;
- 16 samples, adaptive, plus OpenImageDenoise;
- motion blur with a 0.5 shutter;
- AgX Punchy view transform and the `SC01_Post` compositor.

The full render would use the same settings. Frame E uses the same camera and settings too, with the Scene 02 proposal collection switched on (see below).

The revision 2 master stays available: `../../previews/HARWEEL_Sc01_DesertReveal_rev2_1080p24.mp4`.

## The five frames

| Frame | Scene frame | Time | Camera | What it shows |
|---|---|---|---|---|
| A: facility wide | f156 | 6.46 s | `CAM_1B_TrackIn` (end of the descending track), 35 mm | South row of process modules: caged ladders, stairs, toe-boarded handrails, grating decks, cable trays, junction boxes, small-bore instrument lines, vessels, a column with platforms. Weathered paint, dust, tyre tracks. Caption: *Illustrative visualisation · not the actual Rabab Harweel facility layout*. |
| B: mechanical close-up | f172 | 7.13 s | `CAM_1C_ValveCloseUp`, 40 mm, f/4 | Hero gate valve on the export manifold: dished five-spoke handwheel with grip knuckles, threaded rising stem, cast yoke legs, packing gland with eyebolts, bonnet flange with studs and nuts both sides, flanged ends with studs and nuts, supports with shoes and U-bolt clamps. Painted steel with edge wear, dust and crevice grime. |
| C: geological cross-section | f266 | 11.04 s | `CAM_1D_SectionDive`, 35 mm | The opened earth as the light band crosses the mudstone and nodular limestone. Caption: *Illustrative cross-section · not to scale*. |
| D: transition ending | f288 | 11.96 s | `CAM_1D_SectionDive`, 35 mm, f/11 | The final composed frame: the plant on the surface, the glowing lip line, the layered earth below sinking into deep navy. Same caption. |
| E: Scene 01 → Scene 02 | f288 (proposal) | — | The same camera as Frame D | **Proposal only:** Scene 02 opens on the identical frame. The glowing lip line becomes the timeline rail; markers for 1997, 2004, 2014, 2019 and 2024 have risen along it, and 1997 ignites first. |

## What changed from revision 2

### 1. Facility richness (`assets/env_harweel/detail.py`, `build_env.py`)
- **Access and safety:** caged ladders with hoops and straps, and handrails with toe-boards on every deck. Stairs and platforms on vessels and columns.
- **Decks:** open grating on the process modules.
- **Electrical and instruments:**
  - cable trays carrying cables;
  - junction boxes with conduit;
  - small-bore instrument piping with needle valves.
- **Piping:** vessel nozzles with bolted flanges; pipe shoes and clamps on the racks; fireproofed steel at grade.
- **Weathering** on every painted surface:
  - sand-coloured dust settles on upward faces;
  - a dust band rises from the ground;
  - faint wind streaks run down the sides;
  - paint is chipped on sharp edges (bare steel shows);
  - grime collects in the crevices.
- **Ground:**
  - tyre tracks of service vehicles along the manifold corridor, onto it from the inner road, along the road shoulder and to the module access;
  - pebbles and shrubs.
- **Pipeline markers:** yellow posts where the export lines run underground. Their plates are blank: no text or logo.
- **Fence fix:** the perimeter chain-link fence used to render as a solid sheet (its mask was inverted). It is now open mesh.
- **Labelling:** the layout is still illustrative and still captioned on screen.

### 2. Pipes and valves (`assets/env_harweel/manifold.py`)
- **OS&Y gate valves:**
  - cast body with ribs;
  - bonnet flange with 10–12 studs and nuts on both sides;
  - tapered bonnet;
  - packing gland with eyebolts;
  - two flat cast yoke legs;
  - yoke nut;
  - threaded rising stem (a modelled helix);
  - dished five-spoke handwheel with grip knuckles;
  - a blank stainless tag on a wire.
- **Flanges:** every joint is a weld-neck flange pair with gasket, studs and hex nuts.
- **Supports:**
  - concrete plinths with anchor bolts;
  - H-beam cross members with web stiffeners;
  - T-shoes, guide angles, U-bolt clamps and wear pads.
- **Materials:** painted steel with roughness variation, a clear coat (reflections), chipped edges, desert dust on the tops, run-down streaks and crevice grime. Pipe paint is dustier than in revision 2.
- **Camera:** the 1C close-up is raised about 20° above the handwheel, so the wheel reads as a dished, spoked wheel rather than an edge-on line.

### 3. Geology (`assets/env_harweel/geology.py`, new)
**What the cut face is.** A real sculpted 3D surface (about 2.5 M vertices), not a textured plane:
- it is dense where the camera dives (2 cm) and coarser away from it (5 cm, 10 cm, then 25 cm);
- the resolution changes are stitched without cracks.

**Beds.** Eight illustrative layers:
- loose sand;
- a gravel crust with real 3D pebbles half-embedded in the face (instanced clasts);
- cross-bedded sandstone;
- mudstone;
- nodular limestone;
- a second sandstone;
- shale;
- a dark deep fill.

Bed thickness varies along the face and the contacts undulate.

**Relief.** Hard beds stand proud as ledges and soft beds are recessed (differential erosion). On top of that:
- joint-bounded blocks;
- spalls where pieces have broken away;
- long fractures and hairline cracks;
- bedding partings;
- limestone nodules that stand out of the face.

**Surface detail.**
- **Sandstone:** curved tangential cross-bedding (foresets meeting the set base at a low angle), laminae, iron staining and fining upward.
- **Limestone:** nodules, clay seams and faint stylolites.
- **Mudstone and shale:** blocky breakage along thin beds, fissility and ped cracks.
- **Every bed:** sand dust on the ledges.

**Labelling.** Illustrative and not to scale. It is captioned on screen. It is **not** the Harweel reservoir geology, and no depths, formation names or engineering data are given. Oil, wells and the real reservoir are not shown; Scene 03 covers those.

### 4. Transition finish (`sc01_fx.py`, `sc01_build.py`)

| Frame | Event |
|---|---|
| f207 | A spark on the sand where the export lines go underground. |
| f208–223 | The spark draws out into the glowing section line. |
| f224–235 | The camera dives at the line. It is held about 10 cm above the sand through f235's motion-blur interval, so nothing buried ghosts through. |
| f236–245 | The camera settles just below the lip and looks up at it: the glowing line, the pipes going into the ground above, the sky. Sand pours over the edge and a soft dust burst drifts out. |
| f245–266 | One eased pull-back. The layers open out and the camera comes to a full stop. |
| f236 | The cut. The world is sliced open along the line. |
| from f236 | **Sand trickles over the cut edge.** Thin streams pour from the lip, densest at first, then thinning; single grains crumble along the whole edge. |
| from f236 | **Dust.** A soft burst drifts out from the upper face, and motes float in the section light. |
| f240–281 | **The warm glowing line travels down through the layers.** Each bed responds as the line passes: it brightens, its contact flares briefly, and it keeps a faint afterglow. Below the line the earth stays in deep navy shadow. A raking strip light rides just above the line, so every ledge throws a moving shadow. |
| f266 | The camera settles on the layers (Frame C) as the light line crosses the mudstone–limestone contact. |
| f266–281 | The camera pulls back and rises. |
| f281–288 | Hold on the final composed frame (Frame D). There is no fade: Scene 02 continues from this frame. |

**Implementation notes.**
- The sand and dust are analytic Geometry Nodes point clouds. There is no simulation cache, so any frame renders on its own, and Cycles motion-blurs the grains correctly.
- The section lights are light-linked to the opened earth only. The sunrise lighting of the plant is unchanged.

**Timed sound accents.** These are planned for the full render pass. The revision 2 mix is unchanged until then.

| Frame | Time | Accent |
|---|---|---|
| f207 | 8.58 s | Bright glassy tick (the spark), then a rising shimmer while the line draws (f208–223) |
| f224–235 | 9.29–9.75 s | Air whoosh into the sand |
| f236 | 9.79 s | Deep soft impact at the cut; the surface ambience turns muffled |
| f236–288 | 9.8–12 s | Fine sand hiss that thins out (the trickle); a soft dust breath |
| f240 | 9.96 s | The light line sets off: a warm swell |
| f245–266 | 10.17–11.04 s | A long, airy pull-back whoosh that settles as the camera stops |
| ≈ f242, 245, 258, 266, 271, 276, 281 | — | One soft tuned chime each time the line crosses a layer contact. The pitch steps down a D-minor scale as it goes deeper. |
| f281–288 | 11.67–12 s | The earth drone settles. The chord is left unresolved into Scene 02. |

### Scene 01 → Scene 02 connection (Frame E, proposal)
- **Scene 01** ends on Frame D without a fade.
- **Scene 02**, as proposed in `PREPRODUCTION.md`:
  - It opens on the identical frame.
  - The glowing lip line becomes the timeline rail.
  - Illuminated markers rise along it for 1997, 2004, 2014 and 2019, with 2024 last. These are the verified years from the production fact list.
  - 1997 ignites first. The camera then rides the rail to it and pushes through the marker into the 1997 desert.
- **Where Frame E is built:** in the same `sc01.blend`, from the same camera and frame. The markers sit in the collection `PROPOSAL_Sc02Bridge`, which is excluded from every Scene 01 render (`hide_render`).
- **What the markers show:** the years only. There is no other text and no logo.

## Shots (revision 3)

| Shot | Frames | Time | Camera | Content |
|---|---|---|---|---|
| 1A | 1–84 | 0:00.0–0:03.5 | 65 mm, low glide | The plant against the sunrise on the flat horizon. |
| 1B | 85–156 | 0:03.5–0:06.5 | 35 mm, descending track | Along the access road, over the fence, settling above the south row of process modules (Frame A). |
| 1C | 157–204 | 0:06.5–0:08.5 | 40 mm, f/4, elevated arc | The hero gate valve (Frame B). |
| 1D | 205–288 | 0:08.5–0:12.0 | 35 mm, f/11 | The transition (Frames C and D). |

## Accuracy

| Element | Basis |
|---|---|
| Flat gravel plain, flat hazy horizon | Source photos (all four) |
| White steel process modules, silver pipe racks, air-cooler decks, clad houses, admin building, tanks, flare | Source photos 1–4 |
| **Layout, sizes, number and position of every unit** | **Illustrative: not the real plant** (on-screen caption) |
| Caged ladders, handrails, grating, cable trays, junction boxes, small-bore lines, valve and flange hardware | Generic oil-and-gas details, not the real equipment arrangement |
| Valve manifold | Generic exterior pipe equipment. No internals. The dial and the valve tag are blank. |
| Underground layers | **Generic near-surface layers, illustrative and not to scale** (on-screen caption). Not the Harweel reservoir geology. |
| Timeline years (Frame E) | Production fact list, `../../PREPRODUCTION.md` (F1, F5, F13, F14, F17) |
| PDO logo or markings | None anywhere in the scene (see `../../brand/BRAND_RULES.md`) |

## Rebuild

```
cd ../../assets/env_harweel && python3 build_env.py Harweel_Environment.blend
cd ../../scenes/sc01_desert_reveal && python3 sc01_build.py ../../assets/env_harweel/Harweel_Environment.blend sc01.blend
python3 render_sc01.py sc01.blend STILLS 156,172,266,288 0 1 100 16       # the stills A-D (production settings)
SHOW_PROPOSAL=1 python3 render_sc01.py sc01.blend STILLS_E 288 288 1 100 16      # Frame E (proposal collection on)
./package_stills.sh STILLS ../../previews/sc01_rev3_stills 156 172 266 288 STILLS_E/f_0288.png   # names, captions, SHA256SUMS, stored ZIP
python3 render_sc01.py sc01.blend FRAMES 1 288                            # the full render: only after approval
python3 sc01_audio.py audio/sc01_mix.wav
./encode_sc01.sh FRAMES audio/sc01_mix.wav ../../previews/HARWEEL_Sc01_DesertReveal_rev3_1080p24.mp4
```

- `sc01.blend` **links** the environment asset by a relative path, so keep the `film16x9` folder structure intact.
- `build_env.py` writes **two** files: `Harweel_Environment.blend` and `Harweel_GeoSection.blend`. The second holds the sculpted section (about 2 M vertices); it is kept separate so that no file is over GitHub's 100 MB limit. The environment links it back, and `sc01.blend` links it directly.
- The transition is driven by three keyframed custom properties on the scene: `cut_on`, `sweep_z` and `sweep_amt`. Every environment material reads them. In any other scene they are absent, so the world is whole.
