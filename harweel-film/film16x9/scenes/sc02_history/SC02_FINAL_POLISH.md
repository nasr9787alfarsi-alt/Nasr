# Scene 02 — Final polish before the master render (technical report)

**Status: FINAL POLISH DONE. MASTER RENDER SPECIFICATION BELOW, AWAITING YOUR CONFIRMATION.** This answers the
"Director's Decision — Scene 02 Revision 3B / Conditional Final Approval". Only the three refinements asked for were
made. The scene was not redesigned or rebuilt, and the creative direction and animation structure of Revision 3B are
unchanged.

- **Preserved:**
  - the 1997 reveal (f289–559, not touched);
  - the geological descent (same camera path, speed, lens and light);
  - the 22 s structure (Scene 01's last 2 s, then Scene 02 = f289–768);
  - the stylised 3D look;
  - every historical claim. No year, event or label was added or changed.
- **Not touched:** Scene 01. `sc01.blend` was checked unchanged (MD5 `6d938edccfd72ff9194e359154ace5eb`) after every
  rebuild.
- **Not started:** the master render (it waits for your confirmation of the specification in section 5). Scene 03
  production has not been started either: only its opening-frame continuity proposal was prepared.

Everything in the package was rendered from the production file `sc02.blend`, rebuilt by `sc02_build.py`. Review
package: `previews/sc02_final_polish/` (file list at the end).

---

## 1. 2004 first oil — more visible flow and accumulation

The glass typography, the base, the inlet, the pipe, the camera and the composition are unchanged. Only the oil was
touched.

| Change | Before (3B) | Final | What it does on screen |
|---|---|---|---|
| Running layer while the front runs along the base (f609–633) | 19–21 cm | 23–25 cm | A fuller stream of amber inside the clear base. The base is full at the same frame (f642). |
| A soft golden light on the running front | none | the first ~1.1 m behind the front, following its lean | The leading edge of the oil catches the light, so the eye follows it from the inlet along the base (f610–633). |
| A thin bright line under the oil surface, in the figures only | none | about 9 cm deep, at the level | Once the base is full, the level reads as a line of light climbing the figures (from about f642). It fades out as the figures fill (over about f659–662, between 2.15 m and 2.40 m of oil), so the full 2004 rests as plain amber oil in glass. A first version also lit the level inside the base, but that turned the whole base into a pale band, so the base keeps its plain amber. |
| Oil colour and surface | absorption ×1.0, surface IOR 1.08 | ×1.25, IOR 1.15 | A deeper amber against the sand, and a clearer sheen on the surface. The pipe's oil is lighter and keeps its own setting. |

**Honest note.** Revision 3B used no emission on the oil. The two light accents above are the first stylised light on
the 2004 oil. They are small, warm and tied to the oil's own motion: they are computed from the same values that drive
the flow, so they cannot drift from it. No particles or new objects were added.

## 2. The wide timeline — clearer milestone years

The camera, the lens (35 mm), the perspective and the timing of the wide view are unchanged.

- **1997 now faces the camera.** In Revision 3B the wide camera saw 1997 about 50° off its face, so its figures
  overlapped. While 1997 is out of shot (f600–660), it turns 28° about its own centre, together with its sand mound,
  its sand slide and its key light. The camera is then on 2004, looking away from it. A frustum check on every frame
  confirms that 1997 is out of frame from f590 to f682. It first appears at f686, already turned. The reveal is not
  affected.
- **No fill light on 1997 in the wide view.** A soft front key was tried at 700 W and 900 W, but it filled the turned
  faces to the tone of the sand and flattened them. Without it, the low sun models the figures and they read clearly.
  The warm pool under 1997 also dims while it is out of shot (from 0.30 to 0.12), so the figures stand out from the
  sand.
- **The future years** (2014, 2019, 2024) are 12 % larger (×2.46, ×2.70, ×2.91) and their sand-cast material is a
  little darker and browner. They read with more contrast against the sand, and still look dormant, without light or
  events.

Measured at f710 in the 1920×1080 frame (bounding boxes):

| Year | 3B height × width | Final height × width | Final position (x) |
|---|---|---|---|
| 1997 | 70 × 70 px (figures overlapping) | 58 × 93 px (figures side by side, legible) | 284–377 |
| 2004 | 51 × 152 px | 51 × 152 px | 813–965 |
| 2014 | 52 × 130 px | 58 × 146 px | 1295–1441 |
| 2019 | 52 × 130 px | 58 × 145 px | 1458–1603 |
| 2024 | 53 × 142 px | 59 × 158 px | 1581–1739 |

The margins are kept: 2024 ends 181 px from the right edge and 137 px from the top.

**Keeping the descent as approved.** Turned in place, two things changed the dive frames:

- *The uplight.* 1997's uplight is a broad, low light in front of the figures. Turned with the year, it lit the
  funnel's far wall as a pale band (f735–745). The uplight and the base glow therefore stay exactly where they were
  in 3B.
- *The sand mound.* The turn brings the side of 1997's mound that faces the funnel over the funnel's rim. A shape
  key, applied while 1997 is out of shot, lets that side settle flat into the sand before the rim, so the funnel edge
  is clean. Measured at f740: the raised mound now ends at least 0.6 m outside the funnel's edge.

With these two fixes, the descent frames match 3B, except that 1997, seen at the top of the frame as the camera
dives, now faces the camera.

## 3. The Scene 03 hand-off — opening-frame continuity proposal (proposal only)

**The proposal.** Scene 03 opens on the next frame of Scene 02's last move:

- the camera keeps sinking along the cliff at the speed of the cut;
- it keeps the same heading, pitch, 28 mm lens and focus;
- the light, dust and colour are the same chamber's;
- it then eases to rest over the first 2 s.

There is no change of angle, lens, light or colour at the cut, so the cut is invisible: the descent simply continues
into Scene 03 and settles on the layers.

| | Value at the cut (end of Scene 02 f768) |
|---|---|
| Camera position | (−76.50, −126.20, −15.50) m in world space (8.0 m north of the timeline axis, 15.5 m below the sand) |
| View | heading 44.0° from +x, 18.0° below the horizon |
| Motion | 0.250 m per frame along (0.289, 0.571, −0.768) (down and along the cliff) |
| Lens, focus | 28 mm, focus 10.0 m at f/11, 36 mm sensor |
| Picture | 1920×1080, 24 fps, AgX (Punchy), motion-blur shutter 0.15 |
| Proposed Scene 03 move | from 0.250 m/frame, quadratic ease-out to rest over 48 frames (4.13 m in all); heading, pitch, lens and focus held |

- **Scene 03 frame 1** (`…_PROPOSED_sc03_opening_f001.png`) is that next frame, rendered at 1920×1080 from the same
  world.
- **Scene 03 frame 48** (`…_PROPOSED_sc03_opening_f048.png`) is where the move comes to rest: the beds fill the
  frame for Scene 03's first idea ("oil trapped between layers").
- **The hand-off sheet** shows the last Scene 02 frame next to both, the numbers above, and a strip of frames across
  the cut.
- **The numbers** are also in `…_sc03_handoff_spec.json`, for whoever builds Scene 03.
- **The tool** that made them, `sc03_opening_proposal.py`, renders any proposed Scene 03 frame from the Scene 02 world.

This is a continuity proposal, not Scene 03 production. Nothing of Scene 03 was built: these frames are the Scene 02
chamber seen by a continued camera.

## 4. Checks

- **sc01.blend:** MD5 unchanged after every rebuild (`6d938edccfd72ff9194e359154ace5eb`).
- **The 1997 reveal:** no setting that affects f289–579 changed. The animatic frames f289–579 are carried over from
  3B, and f580–768 were re-rendered from the rebuilt `sc02.blend`.
- **The camera path:** unchanged (the build reports the same speeds: max 5.20 m/frame at f734, 0.250 at f767).
- **The audio:** unchanged from 3B. The oil bells still fall at f609, f626 and f640.
- **The facts:** nothing that carries a claim was edited. The years, the events and the captions are as in 3B.

## 5. Master render — specification for confirmation

| Item | Proposed |
|---|---|
| Resolution | 1920×1080, square pixels, 16:9 (100 %, no scaling) |
| Frame rate | 24 fps, constant, progressive |
| Frames | Scene 02 = frames 289–768 = **480 frames = 20.000 s** (film time 0:12.000–0:32.000). The 22 s animatic also shows Scene 01's last 48 frames as a lead-in, which are part of the Scene 01 master and are not re-rendered. |
| Renderer | Cycles, 16 samples adaptive (threshold 0.05) + OpenImageDenoise, motion blur on (the animated shutter of the close-up and the dive), AgX Punchy, sRGB: the same settings as every approved still |
| Frame files | PNG 8-bit RGB, `f_0289.png`–`f_0768.png` (as Scene 01) |
| Master video | H.264 High, CRF 16, yuv420p, BT.709, 24 fps, with the on-screen accuracy captions, encoded as Scene 01's master |
| Audio | 48 kHz / 24-bit PCM stereo WAV (20.000 s) for the mix, and AAC-LC 320 kb/s 48 kHz stereo in the MP4. Content: the current Scene 02 mix (synthesised sound design, temp score and the **TEMP** synthetic English narration). **The Arabic voice-over has not been independently transcribed, so the narration has not been verified against it.** |
| Estimated render time | **About 19 hours** of rendering on this machine (4 CPU cores, 16 GB), estimated to ±20 % (15–23 h), plus about 15 minutes to encode and verify. Measured 1920×1080 frames: f300 259 s, f330 991 s (a time-ring frame, both worlds), f420 130 s, f618 384 s, f710 237 s, f768 557 s (each with 2 threads). Peak memory is 7.1 GB per render process (f300, f330), so the 69 time-ring frames (f289–357) render one at a time on all 4 cores (about 5.7 h). The other 411 frames run as two processes in parallel (about 13.3 h). Scaled frame by frame from the animatic's own render times. |

**How the render would run.**

- The frames render in resumable chunks (about 2 h each). Each chunk skips frames already finished.
- After each chunk, the frames so far are encoded and pushed as a progress preview, so finished work is never lost
  with the machine.
- The 480 PNG frames (about 1 GB) stay on the render machine. The repository receives the master MP4, the WAV, the
  SHA-256 list and contact sheets.
- If the cloud machine were recycled mid-render, only its unfinished chunk would need rendering again.

## Honest limits

- **The animatic is low resolution:** 640×360 at 8 samples, scaled 2× for review. The 1920×1080 stills show the
  intended detail.
- **1997 in the wide view** faces the camera now, but at 58 px tall it is still a small, warm, sand-coloured year on
  sand. It is legible, not bold.
- **The 2004 light accents** are stylised, as noted in section 1.
- **The 1.5× enlargement of 2004 in the wide view** (Revision 3B) is still an illustrative cheat.
- **The Scene 03 frames are a proposal.** Their beds and light are the Scene 02 chamber's.
- **The narration is a temp synthetic voice.** The Arabic voice-over has not been transcribed.

## Files changed

- `sc02_build.py`:
  - the running-layer depth of the 2004 oil;
  - the 1997 wide-view turn (pivot, mound shape key, lights kept in place);
  - the 1997 pool dimming.
- `sc02_timeline.py`:
  - the 2004 oil's absorption, sheen and light accents (`oil_glow`);
  - the dormant-year scales and material.
- `sc03_opening_proposal.py` (new): the Scene 03 continuity proposal renderer and the hand-off numbers.
- `package_sc02_final.sh` (new): this package.
- `render_sc02.py`: `SKIP_EXISTING=1` lets a render resume without re-rendering finished frames (for the master).
- `make_animatic_sc02.py`: the animatic's on-screen label.
- `sc02.blend`: rebuilt.

## Package

All files are in `previews/sc02_final_polish/` (prefix `HARWEEL_Sc02_FINAL_`). Every MP4 has an ffprobe report.
`SHA256SUMS.txt` lists every file, and `HARWEEL_Sc02_FINAL_review.zip` holds them all (stored, uncompressed).

| File | What it is |
|---|---|
| `…_animatic_lowres.mp4` | The updated 22 s animatic (f241–768), 1280×720 24 fps, temp sound and TEMP voice, burn-ins |
| `…_2004firstoil_A_lit_front_runs_f0618.png` | 1. The lit oil front running along the base (1920×1080) |
| `…_2004firstoil_B_oil_runs_along_base_f0625.png` | 1. The front further along the base |
| `…_2004firstoil_C_base_full_f0640.png` | 1. The base full under a readable 2004 |
| `…_2004firstoil_D_level_rises_in_figures_f0648.png` | 1. The level climbing the figures behind its bright line |
| `…_2004firstoil_hero_f0660.png` | 1. The hero: 2004 in amber against the sky (framing unchanged) |
| `…_2004firstoil_strip.png`, `…_2004firstoil_preview.mp4` | 1. The event frame by frame; real speed then half speed |
| `…_wide_allyears_f0710.png` | 2. The wide view with all five years (1920×1080) |
| `…_wide_timeline_preview.mp4` | 2. The crane up and the hold, real speed then half speed |
| `…_compare_rev3b_vs_final.png` | 1–2. Revision 3B and final side by side (1920×1080 crops) |
| `…_final_sc02_frame_f0768.png` | 3. The last frame of Scene 02 |
| `…_PROPOSED_sc03_opening_f001.png`, `…_f048.png` | 3. **Proposal only**: Scene 03 frames 1 and 48 (`_labelled` copies say so on the image) |
| `…_handoff_sc02_to_sc03.png` | 3. The hand-off sheet: last Scene 02 frame, the proposal, the numbers, a strip across the cut |
| `…_sc03_handoff_spec.json` | 3. The hand-off numbers |
| `…_descent_preview.mp4`, `…_descent_strip.png` | The descent, f718–768 |
| `…_animatic_contact_sheet.png` | Every 20th animatic frame |
| `SC02_FINAL_POLISH.md` | This report |

Each still also has a `_captioned` copy carrying the on-screen accuracy caption ("Illustrative · …").
