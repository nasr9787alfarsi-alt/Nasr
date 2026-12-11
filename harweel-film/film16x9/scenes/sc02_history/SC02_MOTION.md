# Scene 02 — Motion development stage

> **Superseded in part by revision 2.** The director reviewed this animatic and asked for revisions. They are listed in
> **[SC02_REV2_CORRECTIONS.md](SC02_REV2_CORRECTIONS.md)**, which is current where the two differ. In particular, the
> final descent, the wide view (now f698–718), the 2004 first-oil event, the dormant years and the narration timing
> changed. This document is kept as the record of the first motion pass.

**Status: MOTION ANIMATIC FOR REVIEW.** This stage follows the director's conditional approval to proceed to motion
development. The **full-resolution render (now estimated at 13–15 hours) has NOT been started**, and **Scene 03 has
NOT been started**. Both wait for the director's review and explicit approval.

The pre-production plan stays in [SC02_PREPRODUCTION.md](SC02_PREPRODUCTION.md). This document records the decisions,
what changed in this stage, and what the animatic does and does not prove.

---

## 1. The director's decisions, as applied

| Item | Decision | Applied in this stage |
|---|---|---|
| Story structure | Approved. 1997 in full, 2004 (first oil from Zalzala) in full, 2014/2019/2024 visible but dormant. | Unchanged. The dormant years carry no captions, no labels and no narration: nothing explains their meaning before their own scenes. |
| Runtime | 20 s approved in principle (2:20 → 2:26), to be judged in an animatic. | The animatic runs the full 20 s (f289–768). No important moment was shortened to save time. Timing table: section 5. |
| Time ring | Approved in principle: physically convincing, no digital wipe, the plant disappears naturally, original camera direction kept. | Rebuilt: section 3.1. |
| Time-proportional spacing | Clarification required. | Calculated and drawn: section 2. |
| Harweel cluster | Approved with conditions: illustrative and not to scale, no invented boundaries or positions, Zalzala distinct, clean. | Inner contour rings removed (one outline per field); Zalzala has a heavier outline and is the only field that fills. The caption now runs for every frame where an outline is on screen: from the moment they start to draw (f553) until the last one leaves the frame (about f740), fading out by f748. |
| Hourglass | Approved in principle: smooth descent, connects with Scene 03, not an artificial hole, lava pool or fantasy effect. | Rebuilt: section 3.5. Camera approach re-planned: section 4. |
| Narration | Saib correction approved. Keep the wording faithful and natural; check timing against voice; do not compete with reveals; do not claim the spoken Arabic was verified; keep 2014 relative. | Section 6. |
| Visual style | Match the stylised 3D film, not photoreal. | All changes stay in the rev3b look and the Scene 01 grade (unchanged). |
| Approval gate | Authorised: spacing, asset refinement, camera pass, low-res animatic, temp sound and narration. Not authorised: the full-resolution render and Scene 03. | Only the authorised work was done. |

---

## 2. Time-proportional spacing: the calculation

Diagram: `previews/sc02_motion/HARWEEL_Sc02_MOTION_timeline_spacing.png` (drawn by `sc02_spacing_diagram.py` from the
same constants the scene uses).

**The three numbers and how they relate**

- **The seam is 1,300 m long** (x = −600 m to +700 m, along y = −134.2 m, the line of Scene 01's section). It is that
  long only so that it runs to the horizon in both directions in every shot. Most of it carries no dates.
- **8 m per year** applies only to the **dated stretch, 1997 to 2024: 27 years × 8 m = 216 m** (x = −80 m to +136 m).
- **Milestone position = −80 m + (year − 1997) × 8 m.**

| Milestone | Position x | Distance from the previous milestone | Years |
|---|---|---|---|
| 1997 | −80 m | — | — |
| 2004 | −24 m | 56 m | 7 |
| 2014 | +56 m | 80 m | 10 |
| 2019 | +96 m | 40 m | 5 |
| 2024 | +136 m | 40 m | 5 |
| **1997 → 2024** | | **216 m** | **27** |

West of 1997 (520 m) and east of 2024 (564 m) the seam carries **no dates and no scale**: it is Scene 01's line running
on to the horizon.

**Making time readable, not geography**

- A small light mark crosses the seam **every year** (every 8 m); the five milestone marks are longer. The marks behind
  "now" are lit, the ones ahead are faint, so the even rhythm of the years is visible and the gaps read as time: 7, then
  10, then 5 and 5.
- The years stand 6 m north of the seam (for legibility only). Nothing else in the frame is placed on a map: the
  cluster outlines are illustrative and captioned.
- **Readability check** (frame 724, the held wide view, 35 mm): all five numerals are on screen and separate. The three
  dormant years are foreshortened in the distance, but each reads as its own figure (see the updated frame F4).

---

## 3. Visual refinements

### 3.1 The time ring (f312–358)

The first development pass read as a thin, perfect circle with the plant fading out: a wipe. Now:

- **The front is never a clean circle.** One world-fixed noise (`RING_NOISE`, two octaves: about ±3.5 m and ±0.7 m)
  displaces the dissolve front, and the same noise drives the light on the sand, the dust curtain and the thrown sand,
  so all of them sit on the same ragged edge.
- **A dust curtain rides on the front:** four thin sheets of billowing, sunlit, semi-transparent sand dust, lit from
  below by the ring's light, about 2–3 m high, leaning outward with the front. It is in both time layers and too
  transparent to enter the Position pass, so it never disturbs the mix.
- **The light on the sand** is a broken band about 5 m wide (it was 2.6 m, perfectly even and twice as bright).
- **The plant turns to sand before it goes.** Within the last ~12 m before the front reaches a surface, its colour
  becomes the colour of sand (keeping its own light and shade), so steel and concrete become sand first.
- **Then it crumbles from the top down** (the front leans outward: higher parts are reached first). 500,000 grains are
  sampled on the real plant surfaces at the moment the front reaches them: 60% pour straight down into heaps, 40% are
  caught by the front's gust. Grains are lighter sand with a faint glow (they read against the bright sky as sand, not
  as dark specks), and grains far from the camera are drawn larger so the falling sand keeps a body.
- **The plant is gone within about 1.3 s of the front.** Grains fall at full gravity and thin into the dust between
  0.45 s and 1.3 s after they let go, so by f372, as the narration begins, only a low line of dust remains on the
  horizon. In the first complete animatic pass the sand fell with gravity eased "by the gust". The tall stacks' sand
  then took about 4 s to land and hung behind the rising 1997 as dotted columns until about f410, competing with the
  1997 reveal. This was fixed by regenerating that one object with identical grains (same positions and release times;
  only the fall and thinning changed) and re-rendering f318–465.

Honest note: in a still frame taken during the crumble itself (f330–352), the grains that have just let go still trace
the structure's shape and can look like a ghost of it. In motion this lasts about a second. The animatic is where this
must be judged.

### 3.2 1997 (the sand-cast year)

- Sand texture: packed courses about 21 cm thick (like rammed earth) with a gentle tone change and fine even grain,
  shared by 1997 and the dormant years.
- The sand heap the year breaks out of no longer shows a flat, straight-edged margin: its edge now dips below the
  ground.

### 3.3 2004 (glass and first oil)

- **Glass:** clear, near-colourless glass with true refraction and Fresnel reflections, a faint cool tint only at
  grazing angles (as thick glass has), and almost untinted shadow. It no longer reads as orange resin.
- **Oil:** dark, glossy crude (near-black, with a clear coat) that shows amber-brown only where it is thin and the low
  sun comes through. In the first pass it read crimson; that is fixed.
- **First oil:** a dark glossy dome wells up inside Zalzala, and a thread of crude runs across the sand to the vessel,
  which then fills from the bottom **to about two thirds**. Filled to the brim (as first built) the year read as solid
  dark figures; with clear glass left above the oil surface it reads as a glass vessel holding crude, and the numerals
  stay legible in the wide view (tested at 55%, 65%, 70% and 100%).

### 3.4 The seam and the cluster

- Year marks every 8 m (section 2).
- One outline per field (inner contours removed); Zalzala heavier and the only one that fills.

### 3.5 The hourglass (f700–768)

- **The brink is sand, not a cut.** The funnel's upper slope uses the surrounding desert's own sand material in world
  space, so the ripples and the light run continuously over the brink; a skirt rolls down under the terrain, so
  wherever the ground dips the eye sees a rounded sand lip. The brink is scalloped and slumped, with avalanche chutes.
- **Sand runs** down the chutes and drops into the shaft (light sand, not dark specks).
- **The shaft is rock, not a glow.** Its walls are the layers of Scene 01's section (same colours), with ~1.1 m beds
  inside each layer, and the layer contacts seep a soft warm light in patches. That is the intent, not yet fully
  achieved: in the last frames a few contacts still read as thin bright lines (section 8, known issue 1). It fades below
  into Scene 01's deep navy. No lava colours, no pool of light, no rim glow.

---

## 4. Camera motion pass

One continuous camera, `CAM_2_Journey`, 35 mm throughout (every change of framing is a real move), f/11.

- Waypoints are baked per frame from cubic Hermite curves (time-scaled Catmull-Rom tangents): continuous velocity, no
  hidden stops, no snaps.
- The camera starts at rest on Scene 01's final frame (same position and direction) and comes to rest once on
  purpose: the held wide view at f724.
- **From the held view down into the shaft (f724–768) the aim direction is interpolated** instead of the target point.
  The camera tilts through about 80°, and target-point interpolation had put most of that in a few frames (5.6° per
  frame). Now the tilt is even: at most 2.3° per frame.
- The camera comes up and over the hourglass and descends into it with the opening centred from f744. It is still
  descending at the end (0.58 m per frame), so Scene 03 can continue the same move.

Measured motion (from the built scene): speed at most 2.54 m per frame (f341, as the ring passes); turn rate at most
2.9° per frame (f507, the tilt down to the light under the sand); hold at f724: 0.04 m per frame.

| Frame | Camera (x, y − SY, z) m | Looks at | Beat |
|---|---|---|---|
| 288 | (−226, −24, 8) | (−168, 8, −4) | Scene 01's last frame, at rest |
| 312 | (−206, −20.5, 7) | (−108, 8, −0.2) | the pulse stops on 1997; the ring is born |
| 330 | (−176, −17, 5) | (−86, 8, 0.6) | the plant crumbles; the ring passes the camera |
| 356 | (−118, −14, 2.4) | (−80, 3, 1) | 1997 desert, gliding in low |
| 392–466 | low arc round the year | the year | 1997 lifts out of the sand |
| 500 | (−79.6, −4.2, 2.6) | (−80.2, 4, −0.2) | tilt down to the light under the sand ("hidden") |
| 548 | (−50, −9, 2.8) | (−24, 8, 0.9) | along the seam to 2004 |
| 600–660 | rising | the cluster and 2004 | first oil |
| 724 | (−102.5, −20.3, 13.1) | (−40.5, 15.8, 0) | held wide view: the road of time |
| 746 | (−88.5, −6.2, 11.5) | the opening | up and over the hourglass |
| 758 | (−82.2, −1.9, 4.2) | down the slope | over the brink |
| 768 | (−80.3, −0.45, −4.5) | down the shaft | descending into the layers |

---

## 5. Runtime and timing (f289–768, 20.0 s; film 0:12.0–0:32.0)

| Shot | Frames | Film time | Key events (frames) |
|---|---|---|---|
| 2A The pulse stops on 1997 | 289–360 | 0:12.0–0:15.0 | pulse stops f311 · ring f312–358 · passes the camera ~f332 |
| 2B 1997: found, hidden | 361–504 | 0:15.0–0:21.0 | the year lifts f370–456 · tilt down to the glow f466–505 |
| 2C Seven years along the seam | 505–552 | 0:21.0–0:23.0 | "now" travels 1997 → 2004 f505–552, year marks lighting |
| 2D 2004: first oil, from Zalzala | 553–660 | 0:23.0–0:27.5 | outlines draw f553–603 · glass forms f556–580 · Zalzala soaks f584–624 · first oil wells up f588–610 and runs to the vessel f604–628 · vessel fills to two thirds f622–668 |
| 2E The road ahead | 661–724 | 0:27.5–0:30.1 | seam ahead turns amber f650–684 · held wide view f724 |
| 2F The hourglass | 725–768 | 0:30.1–0:32.0 | funnel opens f700–748 · descent to f768 |

---

## 6. Narration (TEMP) and accuracy

**Wording.** Both lines keep the source's own words, with only what spoken English needs:

| Line | Temp narration | Source (on-screen English subtitle and Arabic text) |
|---|---|---|
| L1 | "In 1997, under these sands, Petroleum Development Oman found oil, hidden in an unusual way." | Subtitle: "In 1997, under the sands of southern Oman, Petroleum Development Oman found oil hidden in an unusual way." ("southern Oman" is already said in Scene 01's line.) |
| L2 | "In 2004, first oil came from the Zalzala field, part of the Harweel cluster." | Subtitle: "In 2004 first oil came from the Zalzala field." Year card: "2004 · first oil from the cluster · Zalzala field"; the source calls Zalzala, Sakhiya and Dafiq "the Harweel cluster". |

L2 is slightly revised from the pre-production draft ("…from Zalzala, one of the fields of the Harweel cluster"). The
new wording keeps the source's "the Zalzala field" and is shorter and more natural to say.

**What has and has not been verified.** The fact sheet relies on the source's on-screen text and burned-in subtitles.
**The Arabic voice-over has not been independently transcribed**, so nothing here claims that the spoken narration has
been verified. 2014 stays relative ("full capacity was reached a year later"); no 2015 milestone, label or caption
exists anywhere in the scene. The Saib correction stands.

**Timing (measured on the temp voice).**

- The temp voice is the same synthetic placeholder narrator as Scene 01 (Kokoro, bm_lewis), with its comma pauses
  tightened to about 0.2 s. "Zalzala" is forced to ZAL-za-la and "Harweel" to har-WEEL through phonemes; **both
  pronunciations must be confirmed** for the final recording.
- L1 starts at f361 as the sand heaves; it speaks the year as the figures break the surface and "hidden in an unusual
  way" over the tilt down to the light under the sand. L2 starts at f557 as the glass begins to form, says "Zalzala" as
  first oil wells up there, and ends over the filling vessel. The measured durations are in section 8.
- **No narration** over the time ring, the held wide view of the road ahead, or the hourglass: those reveals play on
  picture and sound alone.
- **This timing must be re-checked against the final human voice-over.** A human read will differ in length and
  rhythm; the line start frames are the only thing to re-set.

---

## 7. Temp sound pass

`sc02_audio.py`: everything synthesised, no third-party audio. It follows the sound plan (pre-production section F):
the Scene 01 pulse tone braking and a sub settle; the ring's reverse swell and a single sand-wash pass across the
stereo field as the front passes the camera, with the plant's hum ending at that moment; a creak and granular pour as
1997 breaks out; the 1997 motif D–F–A (unresolved); a shimmer travelling along the seam; four plucks as the outlines
close (Zalzala highest); a glass-forming tone; a slow liquid swell under first oil; the motif resolving D minor → F
major; three low muted notes for the dormant years; the sand-drain hiss pitched down into the shaft; a low D pedal
handed to Scene 03. Narration −19 LUFS, everything else ducked about 8 dB under it; master about −16 LUFS, peaks
≤ −1 dBFS. **Temp only**: final sound design and score are separate work.

---

## 8. The animatic

`previews/sc02_motion/HARWEEL_Sc02_MOTION_animatic_lowres.mp4`: 1280×720, 24 fps, 22.0 s (528 frames), H.264 with
AAC stereo at 48 kHz.

**What it is**

- **Every one of Scene 02's 480 frames** (f289–768, 20.0 s) rendered from `sc02.blend`: the real camera, geometry,
  materials and animation, and the real time-ring compositing (both time layers mixed frame by frame). Nothing is
  mocked up, held or skipped.
- **Preceded by the last 2 s of Scene 01** (f241–288) so that the cut can be judged. These frames were rendered
  read-only from the approved `sc01.blend`, with an md5 check before and after (unchanged), and the approved Scene 01
  mix plays under them.
- **Low resolution:** 640×360 at 8 samples (Scene 01 lead-in: 960×540 at 8 samples). The OIDN denoiser and motion
  blur (shutter 0.5) are on, as in the final settings. Frames are scaled ×2 to 1280×720 so the burn-ins are legible.
  Softness, blotchy noise and some flicker in fine detail come from the 8 samples, not from the scene.
- **Burn-ins:**
  - top left: what this is;
  - top right: shot, frame and film time;
  - bottom centre: the TEMP narration as subtitles;
  - bottom left: the on-screen accuracy captions, in the Scene 01 caption style ("Illustrative · not to scale" f300–404;
    "Illustrative · field shapes and positions not to scale" f553–748);
  - bottom right: "TEMP SOUND · TEMP VOICE (synthetic placeholder)".
- **Sound:** the temp mix (section 7) with the temp narration.
  - L1 runs f361–533 (7.16 s); L2 runs f557–692 (5.61 s).
  - Integrated loudness −16.4 LUFS; sample peak −2.6 dBFS.

**What it lets you judge** (the animatic list in the director's decisions)

| Requirement | Where |
|---|---|
| The actual continuous camera | f289–768, one camera, no cuts, from Scene 01's final frame into the shaft |
| The time-ring transformation | f312–358 (the ring passes the camera about f332) |
| The 1997 reveal | f361–504 |
| The 2004 first oil | f553–660 |
| The wide timeline reveal | f661–724 (held at f724) |
| The hourglass transition | f700–768 |
| Temp sound and narration timing | throughout; there is no narration over the ring, the wide view or the hourglass |

**What it does not show**

- Final image quality. The glass's refraction, the falling sand and the shaft's layers need full resolution and full
  samples: see the six updated 1920×1080 frames.
- The final voice. The voice is a synthetic placeholder, and the pronunciations of Zalzala and Harweel must be
  confirmed.
- The final sound design and score.
- Scene 03, which has not been started. At f768 the camera is still descending into the layers, ready to hand over.

**Render**

- 480 frames, two renders side by side (2 of the 4 cores each): 3.4 process-hours, about 2.3 hours on the clock. The
  Scene 01 lead-in took 0.9 hours more (70 s a frame).
- One attempt ran three renders at once (both halves and the lead-in). It exceeded the machine's 14 GB memory limit:
  one half was stopped by the system and restarted from its first frame, and no frame is affected.
- After reviewing the first complete pass, two ranges were re-rendered: f318–465 with the faster crumble
  (section 3.1) and f623–768 with the vessel filled to two thirds (section 3.3).

| Part | Frames | Mean time per frame (2 cores) |
|---|---|---|
| The plant, before the ring (one time layer) | 289–311 | 41 s |
| The time ring (both layers, 500,000 grains) | 312–358 | 70 s (up to 132 s as the front crosses the plant) |
| The 1997 world, the seam, 2004, the wide view | 359–724 | 17–20 s |
| The hourglass | 725–768 | 27 s |

**Fixed after reviewing the first complete pass**

- **The plant lingered.** The stacks hung behind the rising 1997 as dotted columns of sand until about f410. They now
  go within about 1.3 s of the front (section 3.1).
- **2004 read as solid dark figures once full.** The vessel now fills to two thirds, leaving clear glass above the oil
  (section 3.3).
- **The cluster caption.** It ended at f724, while the Harweel outline and label stayed in frame until about f740. It
  now runs from f553 to f748.

**Known issues (seen in this animatic)**

1. **The hourglass descent (f752–768): the weakest part of the scene now.**
   - Motion blur smears the sand running down the chutes into pale streaks. This shows in the animatic and also in
     the full-resolution F5.
   - Looking almost straight down the shaft (about 75° below the horizon), the layer bands read as concentric rings:
     more a ringed tunnel than a rock wall. In the full-resolution F6 a few layer contacts also show as thin bright
     lines.
   - **Proposed fix, for the director's decision.** End on a shallower tilt (about 35–45°), so that the far wall fills
     the frame as layered rock and the opening stays below the frame; draw the contacts as soft patches only, never as
     a line; and turn motion blur off for the chute sand. This changes the camera's last 1.5 s, so it would come back
     as a short revised animatic of 2E–2F before any full render.
2. **2014 at the frame edge.** During the travel along the seam (f532–560), the dormant 2014 numerals sit cropped at
   the top-right edge of the frame. This follows the "visible but dormant" decision, but the crop may distract. A
   small camera nudge would either clear it or bring it fully into frame.
3. **The end of L2.** L2's last words ("part of the Harweel cluster") overlap the first of the three muted notes for
   the dormant years (f688). Re-timing the notes is trivial once the human voice-over sets the line's real length.

### 8.1 The updated frames (1920×1080, 16 samples, from the same `sc02.blend`)

Each frame comes plain and as `_captioned.png`, with the accuracy caption that is on screen at that moment.

| Frame | File (`previews/sc02_motion/`) | What it shows | Render time |
|---|---|---|---|
| F1 · f330 | `HARWEEL_Sc02_MOTION_F1_timering_f0330` | The time ring passing the camera: the plant turning to sand | 14.4 min * |
| F2 · f420 | `HARWEEL_Sc02_MOTION_F2_1997reveal_f0420` | 1997 lifting out of the sand, sand pouring off it | 63 s |
| F3 · f636 | `HARWEEL_Sc02_MOTION_F3_2004firstoil_f0636` | The 2004 glass as first oil reaches it and starts to fill the base; Zalzala soaked amber | 90 s * |
| F4 · f724 | `HARWEEL_Sc02_MOTION_F4_roadoftime_f0724` | The held wide view: all five years on the seam, the cluster, the hourglass opening | 2.4 min * |
| F5 · f750 | `HARWEEL_Sc02_MOTION_F5_hourglass_f0750` | Over the brink of the hourglass | 3.7 min * |
| F6 · f768 | `HARWEEL_Sc02_MOTION_F6_toScene03_f0768` | Descending into the layers: the hand-off to Scene 03 | 7.7 min * |

\* Measured while a 640×360 render was sharing the 4 cores, so these times are longer than they would be alone. F2
ran alone.

Also in the package:

- `HARWEEL_Sc02_MOTION_animatic_contact_sheet.png`: the animatic every 20 frames.
- `HARWEEL_Sc02_MOTION_timeline_spacing.png`: section 2.
- `HARWEEL_Sc02_MOTION_animatic_ffprobe.txt`.
- `SHA256SUMS.txt`.
- `HARWEEL_Sc02_MOTION_review.zip`: everything above, stored without compression.

### 8.2 Full-resolution render: a revised estimate (not started)

The earlier estimate of 10–12 hours looks low. Measured on this machine (4 CPU cores, 16 samples, 1920×1080):

- f420 rendered alone in 63 s at full resolution, against 16 s in the animatic: a factor of about 4.
- Applied to the animatic's 3.4 process-hours, that gives **about 13–15 hours** for the 480 frames.
- More than a third of that time is in the 47 time-ring frames (both time layers and 500,000 grains) and the 44
  hourglass frames.

On a faster machine or a GPU it would be much shorter. **The full render has not been started**, and it waits for the
director's review.
