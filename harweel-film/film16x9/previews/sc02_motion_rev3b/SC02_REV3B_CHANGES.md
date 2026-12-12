# Scene 02 — Revision 3b: near-final refinement (technical report)

**Status: UPDATED ANIMATIC FOR FINAL APPROVAL.** This answers the "Director's Review — Scene 02 Revision 3 /
Near-Final Refinement — Limited Changes Only". Only the four points raised were changed. The duration (22 s animatic,
Scene 02 = f289–768) and everything already approved were kept.

**The full-resolution render has NOT been started. Full Scene 03 production has NOT been started. Scene 01 and the
approved character designs were not touched.** The Scene 01 master file (`sc01.blend`) was checked unchanged
(MD5 `6d938edccfd72ff9194e359154ace5eb`) after the rebuild.

Everything in the package was rendered from the production file `sc02.blend`, rebuilt by `sc02_build.py` from the
approved Scene 01 file. Review package: `previews/sc02_motion_rev3b/` (file list at the end).

---

## 1. The 1997 reveal — preserved

Not changed. The concept, the typography, the sand interaction, the camera and the timing are exactly as in
Revision 3. No setting that affects f289–559 was edited, so the animatic frames f289–559 are carried over unchanged
from the Revision 3 animatic. As a check, f450 and f545 were re-rendered from the rebuilt `sc02.blend`: they match the
carried-over frames (largest difference 3/255, render noise). No polish was needed.

## 2. The 2004 first-oil event — clearer oil movement, same glass design

The glass typography, the base, the inlet, the pipe and the materials are the same design as Revision 3. What changed
is how the oil moves and how the camera shows it. Revision 3's close-up looked down on the base from about 2.7 m up
and 7–8 m away, so the 0.36 m glass base read as a thin bar and the oil inside it was hard to see.

| Frames | What the audience sees | Camera |
|---|---|---|
| f584–610 | **The first oil enters.** Golden amber oil comes up out of the ground inside the Zalzala outline and travels down the clear glass pipe to the vessel's inlet. | Follows the oil down the pipe, low over the sand. |
| f606–616 | The oil **pours through the inlet** into the left end of the base. | Low (about 1 m) and close (about 3.5 m) to the inlet. |
| f609–633 | **The oil flows**: its front runs along the floor of the base from left to right, leading at the bottom like a real liquid. The running layer is now 19–21 cm deep (Revision 3: 10 cm), so it reads as an amber slab inside the clear glass. | Draws back slowly beside the front, about 8–13° down. |
| f628–642 | **The oil accumulates**: the level rises until the base is full. | Still drawing back; the whole of 2004 is in frame from about f634. |
| f641–664 | The oil rises into the figures (to about four-fifths of their height at the hero frame, f660). | Square-on hold against the sky (unchanged). |

- **The glass stays transparent.** The oil only fills the inside; the glass walls, the figures above the oil and the
  empty base ahead of the front stay clear throughout.
- **2004 stays readable.** In the low close-up (f612–631) the frame crops the tops of the figures or the last
  numeral, but the numerals that are in frame read clearly; from about f634 the whole of 2004 is in frame above the
  filling base.
- **Pipe oil** is lighter, a golden honey amber (its absorption was reduced), so the travelling front reads against
  the sand.
- **Sharpness.** At 3–4 m the camera's own movement smeared the inlet and the oil front. The shutter is shortened
  from 0.5 to 0.18 for the close-up only (f606–640, eased in and out over f598–606 and f640–652).
- **Nothing was added.** No new effects, glows or particles. No emission anywhere on the oil (unchanged).

## 3. The wide timeline — all five years visible and readable

The camera was recomposed: higher and further back (about 71 m up, still 35 mm, the same diagonal direction down the
road of time). 1997 is now fully inside the frame on the left, and the five years run as one clear diagonal:
1997 — 2004 — 2014 — 2019 — 2024.

Measured at f710 in the 1920×1080 frame (bounding boxes of the figures; 2004 includes its glass base):

| Year | Revision 3 height | Revision 3b height | Revision 3b position (x) |
|---|---|---|---|
| 1997 | 101 px (cut at the left edge in the animatic) | 70 px (93 px with its sand mound) | 296–366 (the mound from 252) |
| 2004 | 46 px | 51 px | 813–965 |
| 2014 | 44 px | 52 px | 1303–1433 |
| 2019 | 45 px | 52 px | 1465–1595 |
| 2024 | 45 px | 53 px | 1589–1731 |

- **Margins.** About 13 % from the left edge, 10 % from the right edge and 13 % from the top. The lowest point (the
  1997 mound) is about 23 % above the bottom edge, which leaves room for subtitles.
- **The typography is not made small.** 2004 and the future years are larger than in Revision 3. 1997 is smaller,
  because the shot now has to hold all five years with margins. It is still the largest and nearest year in the frame.
- **2004 is enlarged 1.5× during the crane-up (f666–696)**, together with its oil and pipe, about the ground under
  it. This is a deliberate illustrative scale change. It happens while the camera pulls away, so it reads as holding
  its size rather than growing. Without it, 2004 would be about 34 px tall in the wide view.
- **The dormant years** (2014, 2019, 2024) were rescaled to 2.20×, 2.41× and 2.60×, so each reads at the same
  on-screen height as 2004. They still face the camera, cast no shadows and carry no events or claims.
- **The hold.** The camera arrives at f704 and drifts gently (about 3 m at roughly 130–270 m from the years) until
  the dive begins at f718, so the frame is never frozen.

## 4. The final geological hand-off and the proposed Scene 03 opening

The angled descent is unchanged: the same path, the same speed, the same lens (28 mm), ending at the same position,
heading (44°) and pitch (18° below the horizon). The final frame was refined so it hands off cleanly:

- **Dust motes.** At full resolution the nearer motes caught the light as single bright pixels, like hot pixels on
  a sensor. The motes are now darker, glow less (0.35 → 0.15) and none comes within 10 m of the lens (was 6 m). The
  pixel-sized sparkles are gone; the dust still reads as fine motes drifting in the air. (Measured on the 1920×1080
  final frame: high-contrast speck pixels down from 157 to 83.)
- **The chamber roof** (the soft band along the top of the frame) has its own darker, warmer copy of the deep-rock
  material, without the glancing sheen it picked up from the lit sand floor. The visible change is small: the band is
  lit mainly by the chamber's cool fill light, which was left as approved.
- **The camera is still moving** at the cut (0.25 m per frame, sinking along the cliff in the direction
  0.29, 0.57, −0.77). This is intentional: Scene 03 can pick up the same move, so the cut is a continuation, not a
  stop.

**Proposed Scene 03 opening frame (proposal only).** A 1920×1080 test render from the same chamber and the same light.
The camera has continued the same move about 7 m further, with the same heading, pitch and lens. The beds rise
through the frame and fill it, the roof leaves the top of the frame, and the sand floor stays at the foot. It suggests
how Scene 03 ("Oil trapped between layers") could open on the layers. A side-by-side hand-off sheet shows it next to
the last Scene 02 frame. **It is not Scene 03 production, and nothing of Scene 03 was built.**

## Sound (temp)

The temp mix was regenerated. The first oil-bell moved from f612 to f609 to match the oil reaching the inlet. The
other two bells (f626, f640), the dormant-year notes (f704, f711, f718), the sand hiss and the narration windows are
unchanged. The narration is the same TEMP English synthetic voice as before. **The Arabic voice-over has not been
independently transcribed, so the spoken narration has not been verified against it.**

## Honest limits

- The animatic is low resolution: 640×360, 8 samples, scaled 2× for review. Noise and soft detail are expected. The
  1920×1080 stills show the intended detail.
- The 1.5× enlargement of 2004 in the wide view is an illustrative cheat (see section 3).
- In the close-up, the oil seen end-on inside the inlet reads as a dark ring for a few frames (about f613–616).
- In the wide view, 1997 is seen at an angle (as in Revision 3), because turning it would change the approved reveal.
  It is the nearest and warmest year and it reads, but less squarely than the four years to its right.
- Field outlines, the well point, the pipe, the vessel and the chamber are illustrative, not to scale, and make no
  engineering claim. The rock beds are Scene 01's illustrative beds.
- In the animatic (640×360) the wide-view years are only about 17–23 px tall. The 1920×1080 still (f710) shows them
  at their intended size.

## Files changed

- `sc02_build.py`: 2004 oil timing (front, running layer, filling); camera keys f604–640 (the close-up) and the
  recomposed wide view (via `sc02_timeline.py`); the 2004 wide-scale rig; close-up shutter keys.
- `sc02_timeline.py`: wide camera and target, the 2004 wide scale, dormant-year scales; pipe oil absorption; chamber
  roof material; dust colour, glow and near limit.
- `sc02_audio.py`: the first oil-bell retimed.
- `make_animatic_sc02.py`: the burn-in label reads "REVISION 3B".
- `package_sc02_rev3b.sh`: this package.
- `sc02.blend`: rebuilt.

## Package

All files are in `previews/sc02_motion_rev3b/` (prefix `HARWEEL_Sc02_REV3B_`). Every MP4 has an ffprobe report;
`SHA256SUMS.txt` lists every file, and `HARWEEL_Sc02_REV3B_review.zip` holds them all (stored, uncompressed).

| File | What it is |
|---|---|
| `…_animatic_lowres.mp4` | 1. The updated 22 s animatic (f241–768: Scene 01's last 2 s, then Scene 02), 1280×720 24 fps, temp sound and TEMP voice, burn-ins |
| `…_2004closeup_A_oil_enters_f0616.png` | 2. Close-up: the oil pours through the inlet into the base (1920×1080) |
| `…_2004closeup_B_oil_runs_along_base_f0625.png` | 2. Close-up: the oil front runs along the floor of the base (1920×1080) |
| `…_2004closeup_C_base_full_f0640.png` | 2. The base full under a readable 2004 (1920×1080) |
| `…_2004firstoil_hero_f0660.png` | 2. The hero: 2004 in amber against the sky (1920×1080, unchanged framing) |
| `…_2004firstoil_strip.png` | 2. Twelve frames of the first-oil event, f598–660 |
| `…_2004firstoil_preview.mp4` | 2. First oil: f530–676 at real speed with sound, then f590–664 at half speed |
| `…_wide_allyears_f0710.png` | 3. The corrected wide view with all five years (1920×1080) |
| `…_wide_timeline_preview.mp4` | 3. The crane up and the hold: f656–728 at real speed, then f686–720 at half speed |
| `…_final_sc02_frame_f0768.png` | 4. The final frame of Scene 02 (1920×1080) |
| `…_PROPOSED_sc03_opening.png` | 4. **Proposal only**: the proposed Scene 03 opening frame (1920×1080 test render; the `_labelled` copy says so on the image) |
| `…_handoff_sc02_to_sc03.png` | 4. The last Scene 02 frame and the proposed Scene 03 opening frame side by side |
| `…_descent_preview.mp4`, `…_descent_strip.png` | The descent, f718–768 (path unchanged; new roof and dust) |
| `…_animatic_contact_sheet.png` | Every 20th animatic frame, with shot and time |
| `SC02_REV3B_CHANGES.md` | This report |

Each still also has a `_captioned` copy carrying the on-screen accuracy caption ("Illustrative · …").
