# Scene 02 — Final corrections (technical report)

**Status: CORRECTED ANIMATIC AND KEY FRAMES FOR FINAL REVIEW.** This answers the "Director's Review — Scene 02 Final
Animatic / Final Focused Corrections Required". The scene was not rebuilt or redesigned. Only the points raised were
corrected, through the camera, timing, light and material settings that the build script already had.

- **Preserved:**
  - the sand reveal of 1997 (f289–465);
  - the design language: sand-cast 1997, the glass 2004 with oil, the dormant years, the hourglass, the layered rock;
  - the 22 s structure (Scene 01's last 2 s, then Scene 02 = f289–768);
  - the milestone order and every historical claim. No year, event or label was added or changed;
  - the last frames of the scene (f761–768), the starting point for Scene 03.
- **Not touched:** the approved Scene 01 master. `sc01.blend` was checked unchanged after every rebuild (MD5
  `6d938edccfd72ff9194e359154ace5eb`).
- **Not started:** the master render, and Scene 03 production.

Everything was rendered from the production file `sc02.blend`, rebuilt by `sc02_build.py`. The review package is
`previews/sc02_final_corrections/` (file list at the end). Times below are animatic times (0 s = the start of the
22 s animatic = f241). Frames are scene frames.

---

## 1. 1997 — framing, subtitles, motion blur

**What was wrong.** At about 10 s (f480–505) the camera pushed in under the rising year. Its figures ran out of the
top and side of the frame (by up to 48 % of the frame), smeared by motion blur as the camera swung east. The
narration subtitle at the bottom crossed the year's base and the timeline line.

**Framing.** The camera move from f466 is new; everything before it is unchanged.

- The camera keeps the tangent it had at f466, so the sand reveal before it is exactly as approved. The camera
  differs from before by less than 0.02 mm over f289–465, and those animatic frames are carried over unchanged.
- From f466 it eases back and up a little (f500: 1.45 m high, 10.6 m south of the seam). The whole year stays in
  frame with its glow at its foot, and the sky above it is clear for the subtitle.
- It then turns east along the seam, low (1.5–1.7 m), and 1997 leaves on the left as a whole, in six frames
  (f506–511).

Measured on Blender's own camera for every frame (the minimum distance from the year to the nearest frame edge, as a
fraction of the frame):

| | Previous | Corrected |
|---|---|---|
| 1997, f466–505 | −0.48 (cut by the frame) | **+0.075** (whole, with margin on every side) |

**Subtitles.** The narration subtitles moved from the bottom of the frame to the top, into the sky (22 px Inter
Medium at 1280×720, top edge 52 px from the top, centred).

- **Why the top:** at the bottom, the timeline line passes through the lower band of the frame whenever the camera is
  low, which is most of the scene. No bottom position stayed clear.
- **The cluster caption** ("Illustrative · field shapes and positions not to scale") now shows f572–660, while the
  outlines are on screen. Before, it ran to f748 and crossed 1997 and the seam in the crane up.
- **Checked on every frame** with the boxes the burn-ins actually occupy (subtitle 1 f359–539, subtitle 2 f555–697,
  both captions): **0 frames** where a subtitle or caption overlaps a year, the timeline line or the year marks.

**Motion blur.** The shutter is now animated:

| Frames | What happens | Shutter (frames) |
|---|---|---|
| f490–546 | 1997 leaves the frame, the camera runs low along the seam | 0.25 (was 0.5): the smear at about 10 s |
| f584–660 | the first oil | 0.3: the oil front stays crisp |
| f660–680 | the start of the crane up, where the aim turns fastest | 0.3 |
| f726–768 | the dive | 0.15 |
| elsewhere | | 0.5, as before |

## 2. 2004 — the first oil as the story

**What was wrong.**

- **The cropped close-up.** The close-up cut the figures (by up to 96 % of the frame at f607).
- **The pipe was seen end-on.** It runs straight back from the inlet, behind the year. From in front of the year it
  was seen end-on: about 0.4 of the frame height long on screen, the oil in it a few pixels. The flow read as a
  glow, not as oil moving.

**The move (f538–660), one continuous camera:**

1. As the vessel forms and the pipe draws itself (f538–584), the camera comes round, low (3–3.4 m), to the inlet end
   of the year.
2. **The pipe is seen side-on while the oil runs** (f584–616). The year stands whole on the right, seen at about
   40°. The pipe is now about 0.84 of the frame height long on screen (2.2× before).
3. As the oil pours into the base, the camera swings round square on (f616–639) for the run along the base.
4. The base fills and the oil rises in the figures, ending on the same square-on hero as before (f660).

**The oil:**

- **It comes up out of the ground at the well and runs the whole pipe in 1.5 s** (f580–616; was 1.1 s,
  f584–610). The pipe's first 8.5 m (up the riser, then towards the camera) are foreshortened, and its last 5 m
  along the end of the base are broadside. So the front runs quickly through the first part, then at a steady
  0.25 m per frame. On screen it travels at an even pace the whole way, and eases out at the inlet.
- **The oil in the pipe is a deeper amber,** against the pale sand (absorption ×1.8, was ×1.3). A dark-amber column
  now visibly grows behind the front.
- **The front carries a warm light:** the last 1.6 m of the column, the same light as the front in the base. The
  base's front light was raised to suit the wider view (strength 1.8, was 1.0; 1.6 m long, was 1.1 m).
- **The stages after the run moved 6 frames later:**
  - the run along the base, f615–639;
  - the base full by f645;
  - the rise in the figures, f644–665, compressed by two frames so it still ends before the crane.
- **The three bells of the temp score moved with the oil:** f616, f632, f646 (were f609, f626, f640). Nothing else
  in the temp mix changed.

**Framing, measured on every frame:**

| | Previous | Corrected |
|---|---|---|
| 2004, f540–664: closest distance to a frame edge | −0.96 (cut) | **+0.054** (whole throughout) |
| 2004 height on screen, f540–664 | 0.19–1.58 of the frame | 0.17–0.46 of the frame |
| Oil pipe length on screen while the oil runs | about 0.4 of the frame height | about 0.84 of the frame height |

## 3. Future milestones — readable, with perspective

The order, the facts and the perspective are unchanged: the years still step back along one road. 1997 and 2004 are
also measured below for comparison.

- **The later years are larger,** and step down in size with distance (scales 2.92, 3.04 and 3.07, were 2.46, 2.70
  and 2.91). Before, all three were about the same height.
- **Their sand-cast material is a deeper umber** (45 % towards a dark umber, was 38 % towards a grey-brown), so the
  figures read against the pale sand and the haze of the distance. They still have no light and no event: dormant.
- **The wide camera** moved 2 m and lifts its aim about 2°. The later years come down out of the top-right corner, and
  the frame sits more evenly along the road of time.
- **2004 in the wide view** is enlarged 1.8× (was 1.5×), an illustrative cheat, as before, so it holds its place
  between 1997 and the later years.

Measured at f710 (1920×1080 frame, bounding boxes):

| Year | Previous height × width | Corrected height × width | Corrected position (x, y) |
|---|---|---|---|
| 1997 | 58 × 94 px | 59 × 93 px | 298–391, 768–827 |
| 2004 | 51 × 152 px | 62 × 183 px | 803–986, 503–565 |
| 2014 | 57 × 146 px | **68 × 172 px** | 1278–1450, 287–354 |
| 2019 | 58 × 145 px | **64 × 161 px** | 1440–1601, 218–282 |
| 2024 | 59 × 158 px | **61 × 165 px** | 1563–1728, 163–224 |

Through the hold (f697–718), every year keeps at least 5.6 % of the frame clear on every side. 2024 is the closest to
an edge (the top). It was 4.9 % before.

## 4. The descent — one continuous movement

**What was wrong.**

- **The dive accelerated towards the neck.** Its speed relative to the distance still to go rose from 5 % to 22 % to
  82 % of that distance per frame (f726, f744, f750). The camera then entered the neck at a slant.
- **The neck read as a closed pit.** Through it, the lit floor of the chamber 32 m below read as a pale disc, then
  as a pale blur as the camera went through. Together these read as a jump.

**The camera (f718–760), one move:**

1. **It leaves the wide hold** with the hold's own motion.
2. **It steers into a steady dive on the neck.** The distance to the neck shrinks at a constant rate, 11–12 % per
   frame, from f726 to f745. That is the speed at which an approach feels deliberate, not accelerating.
3. **It comes over the neck** at about 76° and goes down its axis. The clearance to the neck wall is at least 1.3 m.
4. **It lifts its eyes to the cliff** on the same smooth curve and joins the unchanged last segment (f761–768).

The fastest turn is the lift of the eyes after the neck: 4.7° per frame at f753 (it was 3.2° per frame at f742).

**The light in the neck:**

- While the camera looks down through the neck, the chamber stays dim (15 %, its spot lamp off). The neck reads as a
  dark way down, not a floor.
- As the camera passes through and lifts its eyes, the chamber's light and its haze come up (f750–758), revealing the
  cliff.
- The spot lamp is hidden from the camera and stays off until f750. From straight above, a few falling sand grains
  passing right by it showed as a glowing dot in the dark neck.

**The ending is exactly as approved.**

- The camera over f761–768 is identical to before (difference 0.0).
- From f758 every light and the haze are at their previous values.
- The Scene 03 hand-off proposal of the final polish (camera, lens, light at the cut) is therefore unchanged and still
  valid.

## 5. Final check

The checks the director asked for, and what was done for each.

**Watching the whole animatic.**

- It was reviewed from beginning to end in contact sheets of its own frames: every frame for the passages corrected
  here (1997 at 8–12 s, the first oil, the crane and the descent), and every 12th frame elsewhere.
- *Honest note:* the checks are by frame sheets and the measurements below. Nobody watched the animatic play on a
  monitor here. The previews (real speed, then half speed) are included so that motion can be judged in playback.

**Every year for clipping.** This was measured on Blender's own camera for all 480 frames, with each year counted
only while it is visible. A year that is the subject of its shot is never cut. A year is within 5 % of an edge or
cut only while the camera moves past it:

- 1997 leaves on the left as the camera turns east (f506–511).
- The later years come into frame from the top right as the camera cranes up (2014 f671–682, 2019 f677–688,
  2024 f681–696). They are whole from f697 throughout the hold.
- 1997 comes into frame during the crane (f688–692).
- In the dive, the years leave the frame as the camera swoops over them (f720–739).

**Subtitles against the important elements.** 0 frames overlap (section 1).

**The oil flow at normal speed.** Checked on every frame at the animatic's 24 fps (f580–665). The front appears at
the well at f591 and moves along the pipe at an even pace on screen, frame by frame, to the inlet at f616. There are no
jumps, holds or doubled frames. Then the run along the base, the filling and the rise follow without a pause. The 2004
preview shows the same passage in playback.

**Camera continuity at the ending.**

- f761–768 is identical to before (section 4).
- The build reports the same exit speed (0.250 m per frame at f767).
- The descent preview and strip show the move from the wide hold to the last frame.

**Unwanted rendering artefacts.** The animatic frames were inspected for fireflies, flicker and stray light.

- The glowing dot in the neck was removed (section 4).
- **A flickering sun hot spot on the glass base was removed.** For seven frames (f623–629, about 15.9 s) the low sun
  caught the faceted top edge of the base. It showed as a white hot spot that went on and off from one frame to the
  next, and read as a rendering artefact. A shorter one sat on the same edge at f566–570.
  - **Fix:** the sun no longer lights the glass 2004 directly. The timeline's view layer now uses its own copy of the
    Scene 01 sun (the same light, position and angle), and 2004 is left out of its light by light linking. The
    library sun used by Scene 01 is untouched.
  - **What is unchanged:** the glass still reflects and refracts the sky, the sand and the oil, and still casts its
    shadow. The sand, the oil, the pipe and every other object keep the sun as before.
  - **Measured:** in the area of the base's top edge, the pixels brighter than 200/255 over f623–629 were 125, 240, 1373, 40, 1272,
    326 and 93: a hot spot switching on and off. They are now 14, 19, 22, 29, 84, 90 and 88, a steady rise as the oil
    reaches the base. The brightest pixel there was pure white (255) in four of those frames; it is now 209–220.
  - **Re-rendered:** the 190 animatic frames in which 2004 is on screen (f540–729), all from the final `sc02.blend`.
    Test frames without 2004 (f494, f760) came out unchanged (mean difference 0.00/255). In the re-rendered frames
    every pixel that changed by more than 30/255 lies on 2004 (inside its outline's box), and the mean change over a
    frame is at most 3/255.
- The animatic's noise is that of 8 samples at 640×360. The master render settings (16 samples, denoised) are as
  specified in the final polish.

## Honest limits

- **The animatic is low resolution:** 640×360 at 8 samples, scaled 2× for review. The 1920×1080 key frames show the
  intended detail.
- **2004 is seen at about 40° while the oil runs the pipe.** This was chosen so that the pipe is side-on; 2004 stays
  whole and legible. It is square on again for the base filling and the hero.
- **The later years enter the frame during the crane up,** as the camera rises. They are whole and readable for the
  whole hold.
- **The scales are illustrative cheats, as before:** the later years (×2.9–3.1) and 2004 in the wide view (×1.8).
  They are covered by the on-screen accuracy captions.
- **The chamber's light coming up after the neck** is a lighting choice, like an exposure change on entering a cave.
- **Subtitles at the top of the frame** are an animatic choice that keeps them off the timeline line. The final
  subtitle placement belongs to the edit.
- **The narration is a temp synthetic voice.** The Arabic voice-over has not been independently transcribed, so the
  narration has not been verified against it.

## Files changed

- `sc02_build.py`:
  - the camera keys of 2B–2D (f466–660) and the tangent pinned at f466;
  - the timeline layer's own copy of the sun, which leaves the glass 2004 out of its light (the hot spot on the base);
  - the continuous dive (`DIVE`, f718–760);
  - the animated shutter;
  - the oil timing (the pipe run, the stages after it);
  - the chamber's light and haze in the neck.
- `sc02_timeline.py`:
  - the wide camera and 2004's wide-view scale;
  - the later years' scales and material;
  - the oil's front light, the pipe's oil colour and its lit front (`pipe_glow`).
- `make_animatic_sc02.py`:
  - subtitles at the top;
  - the cluster caption's timing;
  - the animatic label.
- `sc02_audio.py`: the three oil bells moved with the oil.
- `package_sc02_corrections.sh` (new): this package.
- `README.md`: status.
- `sc02.blend`: rebuilt.

## Package

All files are in `previews/sc02_final_corrections/` (prefix `HARWEEL_Sc02_CORRECTED_`). Every MP4 has an ffprobe
report. `SHA256SUMS.txt` lists every file, and `HARWEEL_Sc02_CORRECTED_review.zip` holds them all (stored,
uncompressed). Each still also has a `_captioned` copy carrying the on-screen accuracy caption.

| File | What it is |
|---|---|
| `…_animatic_lowres.mp4` | **The corrected 22 s animatic** (f241–768), 1280×720 24 fps, temp sound and TEMP voice, burn-ins |
| `…_1_1997_whole_in_frame_f0494.png` | 1. 1997 whole in frame at about 10.5 s (1920×1080) |
| `…_1_1997_strip.png`, `…_1_1997_preview.mp4` | 1. 1997 frame by frame (f466–528); real speed then half speed |
| `…_2_2004_A_oil_comes_up_and_runs_the_pipe_f0600.png` | 2. The oil running the pipe, side-on |
| `…_2_2004_B_oil_front_reaches_the_inlet_f0610.png` | 2. The lit front at the inlet |
| `…_2_2004_C_oil_runs_along_the_base_f0628.png` | 2. The oil running along the base |
| `…_2_2004_D_base_full_f0640.png` | 2. The base full |
| `…_2_2004_E_level_rises_in_figures_f0652.png` | 2. The level rising in the figures |
| `…_2_2004_hero_f0660.png` | 2. The hero: 2004 in oil |
| `…_2_2004firstoil_strip.png`, `…_2_2004firstoil_preview.mp4` | 2. The first oil frame by frame (f584–660); real speed then half speed |
| `…_3_wide_allyears_f0710.png` | 3. The wide view with all five years |
| `…_3_wide_timeline_preview.mp4` | 3. The crane up and the hold |
| `…_4_descent_A_dive_f0734.png`, `…_B_dark_neck_f0746.png`, `…_C_chamber_lights_up_f0754.png` | 4. The descent |
| `…_4_final_sc02_frame_f0768.png` | 4. The last frame of Scene 02 (the starting point for Scene 03) |
| `…_4_descent_strip.png`, `…_4_descent_preview.mp4` | 4. The descent frame by frame (f712–768); real speed then half speed |
| `…_compare_previous_vs_corrected.png` | The same frames from the previous and the corrected animatic MP4s (1997, 2004, wide, neck) |
| `…_animatic_contact_sheet.png` | Every 20th animatic frame |
| `SC02_FINAL_CORRECTIONS.md` | This report |
