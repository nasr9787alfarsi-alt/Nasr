# Smart Solar-Powered EV Charging Station — Final Review deck (31 slides)

**Files**
- `Smart_Solar_EV_Final_Review_31_slides.pptx`: editable deck. All media is embedded and there are no external links.
- `Smart_Solar_EV_Final_Review_31_slides.pdf`: matching PDF, exported through LibreOffice. It shows each video's final frame and each final number.
- `All_31_slides_preview.jpg`: contact sheet of all 31 slides.

## Visual system
- **Palette:**
  - Navy #142B45
  - Off-white #F6F5F0 (the one background for slides 2–30)
  - Electric Blue #2389C9
  - Solar Amber #F2B84B
  - Slate #718096
  - White
  - The cover (1) and Thank You (31) are the only navy slides.
- **Colour meaning:**
  - amber = solar energy
  - blue = DC power
  - slate = grid / limitations
  - navy = measurement and control
  - dashed outline = future or not yet verified
- **Fonts:** Bahnschrift for headings and figures, Aptos for body text. Both ship with Office 365.
- **Recurring elements:**
  - The energy-core emblem and an 8-segment section dial appear on every slide from 3 to 30. The active section is amber, and the dial turns with Morph when the section changes.
  - A six-stage energy "journey" strip runs along the bottom of slides 12–17.

## What each slide shows
| # | Visual explanation |
|---|---|
| 1 | Animated 3D station (canopy, PV, three bays, cars), title, team, supervisor, logo |
| 2 | Section dial with the 8-part roadmap |
| 3 | Energy-chain pictogram (PV → controller → battery → conversion → 3 positions → monitoring, plus grid AC/DC), full abstract in 3 columns, scope box |
| 4 | Three 3D tiles (solar / storage / monitoring) |
| 5 | Rising staircase of the 5 objectives |
| 6 | Core emblem with 4 scope quadrants; Limitation & Safety is dashed |
| 7 | Block diagram with three rows (solar, grid, monitoring) drawn progressively |
| 8 | The same diagram morphs into a small map with 3 numbered zones |
| 9 | Original wiring image (unchanged) with 11 numbered callouts and a legend |
| 10 | Mega pin map built from the documented pins (buttons 2/3/4, servo 6, IR 7/9/11, LED 8/10/12, SDA 20/SCL 21 → INA219 0x40/0x41/0x44 plus LCD) |
| 11 | Table rows appear in sync with a 3D line-up of the 10 component groups |
| 12 | 3D PV → controller → battery animation with leader lines |
| 13–17 | Component photos, original texts, role chips, journey stage; layouts alternate |
| 18 | 3D three-branch animation: each branch lights in turn, synced with count-ups to 3 / 13 / 30 mA |
| 19 | Gauge with count-up to 12.488 V; 0.4000 mV, 3.800 mA and ≈ 0.047 W count up; serial-monitor record |
| 20 | V × I = P equation tiles (12.488 V carries over from 19 by Morph); the 3 / 13 / 30 mA bars are labelled as separate readings |
| 21 | Before/after 3D stills of one parking position (HIGH/FREE/OFF → LOW/OCCUPIED/ON) |
| 22 | 3D barrier sequence (request → IR check → FREE opens; FULL means no movement) synced with the step strip |
| 23 | Editable table; the 3 / 13 / 30 mA row is highlighted |
| 24 | Radial diagram of the 6 applications |
| 25 | 3D station still with 6 numbered markers linked to the 6 advantages |
| 26 | Paragraphs, the recorded results, three dashed "not yet verified" chips, limitation band |
| 27 | Dashed future path with 5 recommendations |
| 28 | References [9]–[18] plus a year strip counted from the list (2021: 1, 2022: 4, 2023: 4, 2025: 1) |
| 29 | Six-stage timeline |
| 30 | Original project images |
| 31 | Station, completed dial (all sections), Thank You / Questions & Discussion |

## Count-ups
- **Where:** slide 18 (3, 13, 30 mA) and slide 19 (12.488 V, 0.4000 mV, 3.800 mA, ≈ 0.047 W).
- **How:**
  - Each count-up is a short embedded video that counts from 0 and stops exactly on the documented value.
  - When it finishes, an editable PowerPoint text box with the same value fades in on top of it.
  - So the numbers stay editable, and the editing view and the PDF always show the correct value.
  - "≈" and the units are static text.
- **Values used:** only these documented values. Nothing was invented.
- **Limitation:** the video digits use a free font that looks like Bahnschrift. At the moment of the swap, PowerPoint may show a very slight change in letter shape.

## Accuracy checks applied
- All headings, the full abstract, all technical text, pins, addresses, references and notes come from the content master.
- The deck states:
  - 12V educational demonstrator; Slow / Medium / Fast are relative labels.
  - The AC/DC supply feeds EV-3 only.
  - Three INA219 modules; one preliminary INA219 test.
  - 3 / 13 / 30 mA were reported separately.
  - Energy-priority control is future work.
  - No claim of complete charging cycles.
- Every 3D image or animation is captioned as a 3D visualisation with generic models. Real photos and the wiring image are unchanged.

## What was tested — and what was not
- **Tested here:**
  - The PPTX passes the Office XML schema validator.
  - All 31 slides were rendered through LibreOffice and inspected one by one: layout, overlaps, text fit, colours, sequence.
  - The final frames of the count-up videos were checked against the values.
  - Mid-animation frames of the 3D videos were checked.
- **Not tested:** the deck has **not** been opened in Microsoft PowerPoint or Office 365. Morph transitions, timed entrance effects and video autoplay are written in standard PowerPoint XML, but LibreOffice does not play them. Please run the slideshow once in PowerPoint before the review.

## Repair-warning fix (revision 2)
PowerPoint's Repair prompt came from defects in the file package written by the slide-building library (pptxgenjs), not from the design. I fixed every defect directly in the XML. The slides, text, images, 3D videos, count-ups, animations and transitions are unchanged: LibreOffice renders of the old and new files are pixel-identical on all 31 slides.

| # | Defect found | Fix |
|---|---|---|
| 1 | **Duplicate shape IDs on every slide.** The slide-number placeholder always had ID 25, and each video took its relationship number as its ID, so it clashed with other shapes (slides 1, 11, 12, 18, 19, 22). On slides 18 and 19 the animations therefore pointed at ambiguous targets. | Every shape on each slide renumbered uniquely; animations re-linked to the correct shapes |
| 2 | **The notes master shared the slide master's theme part** (`theme1.xml`) | The notes master now has its own `theme2.xml`, registered in the content types |
| 3 | `presentation.xml`: `notesMasterIdLst` written after `sldIdLst` (wrong schema order) | Moved to its required position |
| 4 | Repeated paragraph properties inside multi-format text on slides 1, 6 and 30 (schema violation) | Kept the first, removed the stray duplicates (no visual change) |
| 5 | `[Content_Types].xml` declared 30 slide masters that do not exist | Removed the phantom entries |
| 6 | Non-standard `image/jpg` content type | Changed to `image/jpeg` |
| 7 | Animation timing IDs out of document order; no build list | Renumbered in order, and `grpId` plus `bldLst` added, matching files PowerPoint writes itself |

**Validation of the repaired file**
- Microsoft Open XML SDK 3.2 validator (`OpenXmlValidator`): **0 errors** for Office 2016 and Microsoft 365. The delivered file had 6 errors.
- Office XML schema plus package validator from the pptx skill: all checks passed, including the master-theme check that the delivered file would have failed.
- My own package audit:
  - unique shape IDs on every slide
  - every animation target exists
  - every relationship and media reference resolves
  - no unreferenced media, no phantom parts, ZIP CRCs OK
- Opened by three independent readers:
  - Open XML SDK: 31 slides
  - python-pptx: 31 slides, 1,651 shapes, 31 sets of notes
  - LibreOffice: 31 slides rendered; 12 videos and all entrance/transition effects imported
- Videos: all H.264 High profile, yuv420p, MP4 with fast start.

**Not tested:** I have no Microsoft PowerPoint and no iPhone here, so I could not open the file in PowerPoint for Windows, Mac or iOS. Whether the Repair prompt is gone there is therefore not verified. Every defect that the Microsoft validator, the skill validator and my own audit could find has been removed.

## Items for the team to confirm
1. **Logo:** the transparent logo supplied with the brief has not arrived yet, so the logo plate uses the current `logo_user.png`. Swap it if needed.
2. **LCD size:** slides 15 and 23 say 16 × 4, as written in the source deck. The hardware photo shows a 20 × 4 module ("LCD2004"). Please confirm which is correct.
3. **3D models:** they are generic illustrations, not models of the team's actual parts.
4. **Fonts:** Bahnschrift and Aptos must be installed. They come with Windows and Office 365. On a Mac without Office fonts, PowerPoint will substitute them.
