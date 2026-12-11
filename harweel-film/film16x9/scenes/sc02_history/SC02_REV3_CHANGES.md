# Scene 02 — Revision 3: focused cinematic refinement (technical report)

**Status: REVISED ANIMATIC FOR APPROVAL.** This answers the "Final Director's Order — Scene 02 Revision 3". The
existing structure was kept (one continuous camera, f289–768, the same four beats) and the weak parts were rebuilt.
**The 13–15 hour full-resolution render has NOT been started. Scene 03 production has NOT been started. Scene 01 and
the approved character designs were not touched.** The Scene 01 master file (`sc01.blend`) was checked unchanged
(MD5 `6d938edccfd72ff9194e359154ace5eb`) after every rebuild.

Everything in the package was rendered from the production file `sc02.blend`, which `sc02_build.py` rebuilds from the
approved Scene 01 file. Review package: `previews/sc02_motion_rev3/` (file list at the end).

---

## Beat 2 — First oil, 2004 (priority 1)

The 2004 moment is now one continuous move with a clear order of events. It replaces Revision 2's dark dome and the
rivulet across the sand, which were hard to read.

| Frames | What happens | Camera |
|---|---|---|
| f538–562 | A clear glass **2004** forms out of the sand, from the bottom up, with a soft light line at the forming edge. The figures stand on a long glass base with an inlet at its left end. | A deliberate approach along the seam, from about 25 m. |
| f540–592 | The Harweel cluster outlines draw themselves on the sand (illustrative); labels fade in. | |
| f552–578 | A **clear glass pipe** draws itself from a well point inside the Zalzala outline. It comes up out of the sand and curves to the vessel's inlet. (A small sand collar where it leaves the sand was removed: in the 8° sun its long shadow read as a hole.) | |
| f584–616 | **First oil**: amber oil comes up out of the ground into the pipe. Its front travels along the pipe to the inlet at an even speed. | The camera comes down with it, low over the sand. |
| f614–630 | The oil **enters the base** through the inlet and runs along the base's floor as a thin layer, its front leading at the bottom like a real liquid. | A controlled low close-up on the inlet and the floor of the base. |
| f630–662 | The base fills, then the oil **rises into the figures** to about two-thirds of their height. | Drawing back to square-on. |
| f644–660 | **2004 in amber**, backlit by the low sun against the sky (the hold). | Square-on hold. |

**Materials (no emission anywhere on the oil):**
- **Glass.** One fused body (figures, base and inlet), remeshed so the figures meet the base with small fillets, like
  cast glass. Clear, IOR 1.47, with a faint cool tint at grazing angles. Its polish was softened slightly, so the
  low sun's glint stays a highlight and does not flare.
- **Oil.** A homogeneous absorbing volume behind a faint liquid surface. Its colour comes from thickness alone: pale
  gold where it is thin and honey amber through a figure. The base was made shallower (0.56 m deep instead of
  0.80 m), so it reads amber rather than red-orange. Shadow rays are absorbed by the volume, so the oil casts warm
  amber light onto the sand, which is natural and not a glow.
- **Pipe.** A thin-walled glass tube. Revision 3's first pass was a solid glass rod, which acted as a lens and read as
  polished metal. The oil fills the tube; its absorption is scaled so the pipe and the base show the same amber.
- **Avoided:** fire-like or emissive oil, orange-plastic saturation, decorative glow. The Zalzala outline now warms to
  a gentle amber wash; Revision 3's first test showed a grey, blotchy stain.

**Deliverables:** `…_2004firstoil_preview.mp4` (f530–676 at real speed with the temp sound, then the core
f584–662 at half speed), and 1920×1080 stills of the close-up (f620), the filling (f644) and the hero (f660).

## Beat 1 — The world returns to 1997 (priority 2)

The successful reveal was kept: same timing, same rise out of the sand, same camera. Refinements:

- **No particle remnants or ghosts in the transformation.** In Revision 2 the far plant broke up into stippled,
  pixel-sized fragments (f334–356), and a distant flare stack stood alone in the 1997 sky until f356. Now:
  - The band in which a surface changes widens as the time ring travels out: 1.2 m at the camera, about 13 m on the
    far plant.
  - Far out, a structure about to go no longer turns pale sand-coloured, which kept its outline like a ghost. It
    melts into the dust haze instead: the 1997 view behind it, heavily blurred. The crossfade that follows is from
    haze to the same view, so it is not seen.
  - The masks are softened where the structures are only a few pixels across.
  - Whatever still stands far beyond the ring fades as the ring races out (R 250 → 700 m, f347–356).
  - The crumbling grains glow less, so there is no glitter.
- **Typography material.** The cast-sand courses read more clearly, as layered compacted sand, which ties 1997 to the
  rock layers the film descends into at the end. Sand settles darker into the joints between the figures and where
  they meet the mound (ambient occlusion). The hairline cracks with warm light behind them are unchanged.
- **Lighting.** The low sun only grazes 1997's face, so the figures read flat. A soft warm key now comes from the
  front-left (f378–540). It is light-linked to the year alone, so the sand and the scene's light are unchanged.
- **Sand interaction.** Unchanged in principle: the year lifts, sand slides off it and settles in the mound. The
  calmer grains above apply to the dissolve, not to the rise.

## Beat 3 — The future milestones (priority 3)

- **The wide view is recomposed** (held f704–718, still at 35 mm). The camera is lower and closer than Revision 2's:
  about 49 m up instead of 66 m, looking about 24° down. Its position came from a search over camera positions:
  the one that shows 2004 largest while all five years stay at least 7 % inside the frame edges (13 % at the foot,
  for the subtitles), with no two overlapping. All five dates are in frame, with no overlaps and no crop.
- **Measured sizes.** Projected height of each year in the 1920×1080 frame at f710 (the bounding box of the figures:
  for 2004 this includes its glass base):

  | Year | Previous wide camera | Recomposed |
  |---|---|---|
  | 1997 | 86 px | 101 px |
  | 2004 | 39 px | 46 px |
  | 2014 | 36 px | 44 px |
  | 2019 | 36 px | 45 px |
  | 2024 | 36 px | 45 px |

  2004 is a fixed glass object 2.7 m tall on a 216 m road of time, so at 35 mm about 46 px is the most this framing
  allows while keeping all five years in frame. Going larger would need a longer lens or would crop the ends.
- **The dormant years are larger and face the camera.** 2014, 2019 and 2024 are scaled 1.63×, 1.86× and 2.07×. Each
  scale is set so the year reads at about 0.95× the height of 2004 on screen. Each year is turned to face the wide
  camera, so it reads as a numeral and is not foreshortened. They are hidden until f664, while still out of frame,
  so they never appear in the 2004 shots.
- **They cast no shadows.** At this sun angle their 25 m shadows read as doubled type.
- **They stay dormant.** The future years are the same sand-cast family as 1997, unlit, a little greyer and set
  slightly into the sand. No events, labels or claims are attached to them. Positions along the seam are unchanged
  (8 m per year: the time scale).

## Beat 4 — The descent into the geological world (priority 4)

The tunnel look is gone. The camera now makes an angled dive into a large chamber with a long natural cliff of rock
layers.

- **The path.** From the held wide view the camera swoops down towards the hourglass. Its path steepens from about
  20° to about 60° through the funnel's neck (about 4.7 m across, with the walls at least 1.5 m from the lens). It
  then slows, lifts its eyes and turns. It ends 18° below the horizon, looking along the cliff, still moving slowly
  (about 0.25 m per frame) for the hand-off.
- **The funnel.** A smooth hourglass of sliding sand. The slump terraces and the colour bands in the throat were
  removed: seen from above they read as concentric rings. The throat wall is a darker, damp sand, streaked downwards.
- **The geological cutaway.** The cliff is Scene 01's own sculpted section face: the same eight beds, fractures,
  nodules and relief, using the linked mesh, not a copy. It is laid along a broad cliff line about 35 m from the end
  camera at the left of frame, receding to the right for hundreds of metres into a warm haze.
  - Hard beds stand out as ledges and soft beds are weathered back.
  - Large bays and buttresses vary the face, and calm with distance so the cliff does not hide itself.
  - The detailed stretch of the section mesh is used where the camera looks.
  - There is no pillar, no visible cylinder and no ring geometry.
- **Light.** Daylight falls through the throat as a warm beam onto the foot of the cliff where the camera first sees
  it. A soft warm rake runs along the face from its west end, and a low light from the east picks out the receding
  beds. A soft light lifts the distant reach, and a faint cool fill adds depth. No lava-like colour, no emission on
  the rock.
- **Air.** Fine dust motes drift in the chamber, with none within 6 m of the lens, because a near mote reads as a
  blob. They have a faint warm glow, so none reads as a dark speck. A warm, dust-lit depth haze makes the far rock
  fade lighter, as it does in air.
- **Motion blur.** The shutter shortens from 0.5 to 0.15 during the dive (f714–726). No falling grain is drawn near
  the lens.

**Deliverables:** `…_descent_preview.mp4` (f718–768 at real speed, then at half speed), the final Scene 02 frame
(f768) at 1920×1080, and a **proposed** Scene 03 opening frame at 1920×1080.

The Scene 03 frame is a **proposal only**: a test render from the same chamber and the same light. The camera has
come down from the f768 position to about 8 m above the chamber's sand floor (24 mm lens). It faces the cliff more
squarely and looks slightly up, so the beds run across the frame above the floor and recede to the right into the
haze. It suggests how Scene 03 ("Oil trapped between layers") could open. It is not Scene 03 production, and nothing
of Scene 03 was built.

## Visual identity (priority 5)

Every material and light here belongs to the film's existing set:
- the 1997 ground, the sand and the section's rock materials are Scene 01's;
- the glass and oil follow the stylised look (clean shapes, no photographic textures);
- the grade is Scene 01's, unchanged.

Nothing was made photoreal, low-poly or toy-like. The teacher and engineer do not appear in Scene 02, and their
designs were not touched.

## Sound (temp)

The temp mix was regenerated. The glass-forming sound moved with the faster vessel (f538–562). The oil swell, the
bells at the inlet, floor and rise (f612, f626, f640), the three dormant-year notes on the wide hold (f704, f711,
f718) and the sand hiss of the dive are unchanged. The narration is the same TEMP English synthetic voice as in
Revision 2. **The Arabic voice-over has not been independently transcribed, so the spoken narration has not been
verified against it.**

## Honest limits

- The animatic is low resolution: 640×360, 8 samples, scaled 2× for review. Noise and soft detail are expected, and
  the motion is what it shows. The 1920×1080 stills show the intended detail.
- Field outlines, the well point, the pipe and the chamber are illustrative, not to scale. They make no engineering
  claim; the on-screen caption says so. The rock beds are Scene 01's illustrative beds.
- In the wide view, 1997 is still seen at an angle, because turning it would change the approved reveal. It is,
  though, the nearest and warmest marker, and it reads.
- The animatic is rendered at 640×360, where the wide-view years are only about 15 px tall: readable, but small. The 1920×1080 still of the
  wide view (f710) shows them at their intended size.

## Files changed

- `sc02_timeline.py`: glass vessel, oil and pipe; Zalzala wash; 1997 material; funnel; chamber (cliff plan, wall
  window, floor, roof, lights, dust).
- `sc02_build.py`: 2004 keys; dormant-year scale, facing and shadows; camera path (2D, the recomposed 2E, 2F); 1997 key light;
  compositor dissolve (widening band, haze melt, far fade, softened masks); warm cave haze.
- `render_sc02.py`: sizes the haze blur to the render resolution.
- `sc02_audio.py`: the glass cue retimed.
- `sc02.blend`: rebuilt.

## Package

All files are in `previews/sc02_motion_rev3/` (prefix `HARWEEL_Sc02_REV3_`). Every MP4 has an ffprobe report;
`SHA256SUMS.txt` lists every file, and `HARWEEL_Sc02_REV3_review.zip` holds them all (stored, uncompressed).

| File | What it is |
|---|---|
| `…_animatic_lowres.mp4` | 1. The revised 22 s animatic (f241–768: Scene 01's last 2 s, then Scene 02), 1280×720 24 fps, temp sound and TEMP voice, burn-ins |
| `…_2004firstoil_preview.mp4` | 2. First oil: f530–676 at real speed with sound, then f584–662 at half speed |
| `…_2004firstoil_closeup_f0620.png` | 2. Close-up: the oil reaches the inlet and runs along the base's floor (1920×1080) |
| `…_2004firstoil_filling_f0644.png` | 2. The base full, the oil rising into the figures (1920×1080) |
| `…_2004firstoil_hero_f0660.png` | 2. The hero: 2004 in amber, square on, against the sky (1920×1080) |
| `…_wide_timeline_preview.mp4` | 3. The crane up to the wide view and its hold: f656–728 at real speed, then f690–720 at half speed |
| `…_wide_allyears_f0710.png` | 3. The wide view with all five years (1920×1080) |
| `…_descent_preview.mp4` | 4. The descent: f718–768 at real speed, then at half speed |
| `…_descent_strip.png` | 4. Ten frames of the descent |
| `…_final_sc02_frame_f0768.png` | 5. The final frame of Scene 02 (1920×1080) |
| `…_PROPOSED_sc03_opening.png` | 5. **Proposal only**: a possible Scene 03 opening frame (1920×1080 test render; the `_labelled` copy says so on the image) |
| `…_animatic_contact_sheet.png` | Every 20th animatic frame, with shot and time |
| `SC02_REV3_CHANGES.md` | 6. This report |

Each still also has a `_captioned` copy carrying the on-screen accuracy caption ("Illustrative · …").
