# Scene 02 — Revision 2: corrections report

**Status: REVISED MOTION ANIMATIC FOR REVIEW.** This revision answers the director's review of the motion
animatic ("Revision Required Before Full Production Approval"). **The 13–15 hour full-resolution render has NOT been
started, and Scene 03 has NOT been started.** Both wait for the director's review and explicit approval.

Review package: `previews/sc02_motion_rev2/` (the files are listed at the end of this report). Everything was rendered
from the same `sc02.blend`, rebuilt by `sc02_build.py` from the approved, unmodified Scene 01 file.

---

## 1. Final descent (priority one)

| Note | What was wrong | What changed |
|---|---|---|
| Angle 35–45° | The camera ended about 70° below the horizon, looking straight down the shaft, so the layers read as concentric rings. | The camera now dives along a straight, angled line: about 37° down, heading north-east, from the high wide view through the throat. It ends 35° below the horizon with the far wall filling the frame. The aim is interpolated as a direction, so the tilt is even. |
| A far geological wall, depth, layered rock | The shaft wall was a ring of beds around the lens. | Below the throat the camera enters a wide chamber. A long natural cliff of the eight Scene 01 beds stands about 23 m away and curves round to the south-east, with a free-standing rock pillar in the middle distance. The beds erode differently by hardness (soft beds recessed, hard beds proud). There is a talus of fallen sand at the foot of the wall and a sand cone under the throat. Warm light falls in through the throat and rakes across the far wall, and a light depth haze separates near, middle and far rock. |
| Natural sand movement | | Sand slides down the nine chutes of the funnel at an avalanche pace (about 0.7 m/s). It then falls from the neck in thin streams that lean inwards, like an hourglass. The falling grains are now darker, warmer and thinner: in the throat's shade they had read as pale grey smoke. |
| No bright circular rings | The bed contacts showed as bright lines around the lens. | No ring geometry is left. The wall is a cliff seen at an angle, not a cylinder around the camera. |
| No pale motion-blur streaks | The fast dive and the sand smeared into pale streaks. | Motion blur is off for the falling grains. The shutter shortens from 0.5 to 0.15 during the dive (f722–734), and no grain is drawn within 4 m of the lens. The 26 mm widening (f724–750) happens while the camera is moving fast, so it does not read as a zoom. |

**Deliverable:** `HARWEEL_Sc02_REV2_descent_f0733-0768.mp4`, the last 1.5 s (f733–768) at 960×540, at real speed
with the temp sound, then again at half speed.

## 2. Timeline readability

- **The crop.** The cropped 2014 was the dormant year sitting at the top-right edge during the travel along the seam
  (f532–560). The three dormant years (2014, 2019, 2024) are now not rendered until f656, when they are still out of
  frame. They enter from the edge only as the camera pulls back, and are never held cropped.
- **The wide frame.** The held wide view (f698–718) moved higher and further back (about 43 m up). It frames all five
  years with room around them, all inside the frame and readable at 1920×1080. 1997 is the nearest marker, in the
  warm light at the bottom of the frame.
- **Typography was not made smaller.** The opposite: the dormant years are drawn 1.6× larger (3.8 m instead of 2.4 m),
  because they are only ever seen from far off. They are also turned to face the wide view, so they read as numerals
  and not as edges.
- **Positions along the seam are unchanged** (8 m per year), because that distance is the time scale. Only size and
  facing changed. The spacing diagram was updated to say so.
- The visual hierarchy is 1997 (warm, lit, nearest) → 2004 (dark, filled) → 2014/2019/2024 (pale, sunk slightly into
  the sand, dormant).
- **Honest limit.** In this wide frame, 1997 is seen at an angle: it faces the low sun, as in its reveal, so here it
  reads as the warm nearest marker rather than as the most legible numeral. Turning it would change the approved
  reveal, so I left it. If the director wants 1997 frontal in the wide view, it can be turned slowly during the
  pull-back (f656–698).

**Deliverable:** `HARWEEL_Sc02_REV2_wide_allyears_f0708.png` (1920×1080), plain and captioned.

## 3. The 2004 first-oil event

The order of events is now readable in motion:

1. **The Zalzala outline darkens** (f584–624): the field soaks dark, like wet sand stained with crude. It is no longer
   lit up.
2. **Oil wells up and runs** (f604–628): a dark rivulet with a rounded head leaves the field, runs across the sand and
   around to the front of the numerals.
3. **The oil gathers at the base** (f626–642): a low, glossy pool spreads along the front of the figures.
4. **The figures fill from the bottom** (f630–668), up to about two-thirds. The fill level is now computed on the
   numerals' real height (before, the fill read almost full and black).

- **Glass looks like glass.** The upper third stays clear glass, with a meniscus at the oil line.
- **Oil looks like oil.** Near-black and glossy, with no emission: it reflects the sky like a liquid. A warm amber
  appears only where thin oil catches the light. Nothing glows like fire, lava or resin.
- **2004 stays legible:** dark oil in clear glass reads more strongly against the sand than the clear glass did alone.

**Deliverable:** `HARWEEL_Sc02_REV2_2004firstoil_f0664.png` (1920×1080, fill near two-thirds, pool at the base),
plain and captioned, and `..._f0636.png` (the rivulet arriving, the same frame number as the previous F3, for
comparison).

## 4. The 1997 transformation

- **The disappearance stays at the provisionally approved speed.**
- **Each structure becomes sand first, then crumbles.** The grains release over about a quarter of a second, upper
  parts last, and are blown off with the wind or slump into the sand.
- **Fewer particles.** Grain density is weighted by visible area and distance. The thin pipe racks and stacks shed far
  fewer grains, so no particle columns stand in the air.
- **Ghost outlines much reduced.** Dissolved structures had left faint outlines against the sky (the stacks, the
  tanks). This was a rendering artefact: at a silhouette edge the Position pass is averaged with the sky's, so those
  pixels switched late. It is corrected in the compositor. On silhouettes that have sky behind them in both worlds,
  edge pixels are put back on their surface and the ring mask is used unblurred.
- **New artefact found and fixed.** A first version of that fix also caught the open cut of the section, which has
  ground behind it in 1997. That stippled it into a dotted rectangle at f331. The correction is now limited to
  silhouettes against the sky.
- **Honest limit.** For about half a second (f338–346), very faint traces of the farthest tanks and pipe racks are
  still visible as the ring passes them, lighter than in the previous animatic. By f360 the desert is clean.
- **1997 stays the hero.** The reveal (f361–480) is unchanged: the largest, closest and longest-held moment of the
  scene. The descent opens beside it, and it is the last numeral seen before the camera goes underground.

## 5. Audio and narration timing

- **Timing now follows the intended human read, not the synthetic voice.** At a measured documentary pace (about 4.5
  syllables a second, about 0.25 s at each comma):
  - L1 (32 syllables, 3 commas) runs about 7.9 s, f361–550.
  - L2 (22 syllables, 2 commas) runs about 5.4 s, f557–687.
- **The notes moved.** The three muted dormant-year notes moved from f688/700/712 to f704/711/718, inside the held
  wide view. L2 can run to 6.1 s before it meets the first note. In the animatic, the temp voice ends at f692, half a
  second before the first note.
- **The synthetic voice is still a placeholder.** The start frames must be re-set when the human voice-over exists;
  the budget is written into `sc02_audio.py` and the cue file.
- **Not verified:** the Arabic voice-over has not been independently transcribed, and nothing here claims the spoken
  narration was verified. 2014 stays relative, and there is no 2015 milestone.

## 6. Technical clean-up

| Check | Result |
|---|---|
| Faint vertical line in the sky (after the ring) | Fixed. It came from the plant's crumble grains: a thin column of them still hung in the sky after the plant had gone (confirmed by rendering f372 with and without them). The grains now release low and fast and are gone by f360. Checked at f364/f372 and in the animatic. |
| Unwanted geometry | The chamber is rendered only from f726, when it is first seen. No hidden geometry crosses the frame. |
| Particle remnants | The falling grains are deleted within 4 m of the lens. The crumble grains are gone by f360. |
| Clipping typography | No year is held cropped. 2014 enters from the frame edge during the pull-back (f664–672). |
| Sudden lighting changes | The chamber lights are on only below ground. The throat's daylight carries the sunlight colour down. The cave haze fades in over f752–757 as the camera passes the throat. |
| Camera inconsistencies | One continuous Hermite path. Speed rises smoothly into the dive (about 2.8 m/frame peak at f740) and settles to 0.2 m/frame at f768. |
| Motion-blur smearing | Shorter shutter in the dive; no blur on falling grains (section 1). |

## 7. What this revision does not do

- No full-resolution render; no Scene 03. Waiting for the director's review and explicit approval.
- No PDO logo appears in Scene 02.
- The animatic is low resolution (640×360, 8 samples, scaled for the burn-ins). Fine detail and noise are judged in
  the 1920×1080 stills, not in the animatic.

## 8. Files (previews/sc02_motion_rev2/)

| File | What it is |
|---|---|
| `HARWEEL_Sc02_REV2_animatic_lowres.mp4` | The revised complete animatic: 22 s (2 s Scene 01 lead-in + Scene 02 f289–768), temp sound and temp voice. |
| `HARWEEL_Sc02_REV2_descent_f0733-0768.mp4` | The final 1.5 s descent: real speed, then half speed. |
| `HARWEEL_Sc02_REV2_descent_strip.png` | The descent, every 4 frames. |
| `HARWEEL_Sc02_REV2_wide_allyears_f0708.png` (+ `_captioned`) | The wide frame with all five years, 1920×1080. |
| `HARWEEL_Sc02_REV2_2004firstoil_f0664.png` (+ `_captioned`) | The 2004 first-oil frame, 1920×1080. |
| `HARWEEL_Sc02_REV2_2004firstoil_f0636.png` (+ `_captioned`) | The first-oil rivulet arriving, 1920×1080. |
| `HARWEEL_Sc02_REV2_animatic_contact_sheet.png` | The animatic every 20 frames. |
| `HARWEEL_Sc02_REV2_timeline_spacing.png` | The updated spacing diagram. |
| `SC02_REV2_CORRECTIONS.md` | This report. |
| `SHA256SUMS.txt`, `HARWEEL_Sc02_REV2_review.zip` | Checksums; everything above in one stored ZIP. |
