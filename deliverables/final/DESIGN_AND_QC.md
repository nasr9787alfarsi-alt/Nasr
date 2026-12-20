# Smart Solar EV — Final Review Deck: Design Concept and Quality Control

Revision 3: a full creative rebuild under the theme "Energy in Motion — From Sunlight to Smarter Mobility".

**Files**
- `Smart_Solar_EV_Final_Review_31_slides.pptx`: the editable deck (16:9, 31 slides). All media is embedded and there are no external links.
- `Smart_Solar_EV_Final_Review_31_slides.pdf`: a matching static export (31 pages). It shows each video's poster frame and each final number.
- `All_31_slides_preview.jpg`: a contact sheet of all slides.

## 1. The idea

The whole deck follows one route: **Sunlight → Solar Generation → Energy Storage → DC Power → Conversion → Monitoring → Charging → Vehicle Detection → Testing → Results → Future.**

That route is drawn as an **energy spine** along the foot of slides 2–31:

- On each slide, the part of the route it covers is lit and its stage names are in bold. The audience always knows where they are in the story.
- The spine is gold where the story is about solar energy, teal where it is electrical, and slate on the reference slides (28–30).
- On slide 31 it lights up end to end in gold.

All 3D material comes from **one world**: the same station, board, cars, canopy and lighting. The camera moves around that world from slide to slide; the subject itself never changes.

## 2. Colour system (official palette only)

| Colour | Hex | Used for |
|---|---|---|
| Deep Navy | #102A43 | headings and structure; background of slides 1 and 31 only |
| Soft Mist | #F4F6F5 | background of slides 2–30; every 3D render is colour-matched to it |
| Energy Teal | #168AAD | electrical and technology paths, data |
| Solar Gold | #E9A23B | solar energy only |
| Slate | #64748B | secondary text, the grid-fed path, captions |
| Pure White | #FFFFFF | surfaces |

- No other hues are used, apart from neutral hairline and fog tints.
- Variety comes from composition, not from colour.
- Fonts: **Bahnschrift** for headings and numbers, **Aptos** for body text (two families).

## 3. Slide-by-slide concepts

| # | Concept | Composition |
|---|---|---|
| 1 | A new energy experience begins | Navy cinematic cover with the 3D station. A gold energy line runs from the title into the PV panel. |
| 2 | The journey through the system | The agenda is drawn as the energy line itself, starting at a sun core. Eight chapter stations alternate above and below the line. |
| 3 | The whole project in one explanation | The full abstract sits beside a station that powers up stage by stage. Labels appear as the energy reaches each part; a chain under it runs PV → INA219 + Mega. |
| 4 | Why the project matters | One wide establishing shot. Numbered rings on the PV panel, battery and Mega match the three numbered reasons below. |
| 5 | Engineering missions | The component board dissolves in from the left. Five numbered missions sit on one rising teal line. |
| 6 | What the system achieves, and where it stops | Goals sit inside a dashed "12V educational demonstrator" boundary; limitations and safety sit outside it. |
| 7 | The architecture, built in 5 stages | The block diagram is revealed in order: solar → controller + battery → DC bus → conversion + branches → monitoring. Only documented connections are drawn. |
| 8 | Camera moves closer | Morph from slide 7 into a smaller diagram. Three numbered zones light up in energy order. |
| 9 | The real implementation | The team's wiring image, large and unedited, read through 11 numbered markers. |
| 10 | From wiring to understanding | The Mega header becomes a map of every documented pin: D2–D12, SDA 20 and SCL 21. |
| 11 | The physical building blocks | Bill of materials with colour bars by role. The parts rise onto a 3D board in table order. |
| 12 | Capturing sunlight | Light falls on the panel, and gold energy flows into the controller and battery. |
| 13 | Two sources, two lanes | Two documented paths: stored solar energy → battery → EV-1/EV-2, and grid → isolated AC/DC → EV-3. |
| 14 | Power meets control | A split slide: a thick power arrow (buck converter) on one side, a thin signal fan (Mega) on the other. |
| 15 | The system's eyes | INA219 → V/I/P → I2C → LCD. The LCD mock-up is labelled as illustrative. |
| 16 | Detection becomes visible | Top-down 3D: a car enters a bay and that bay's LED answers. |
| 17 | Physical control | Close-up of the servo barrier moving between 90° and 0°, and the model batteries. |
| 18 | Three branches, one demonstration | Each branch lights up in turn while its reported value counts up: 3 / 13 / 30 mA. |
| 19 | The first instrument reading | A gauge whose counters stop exactly on 12.488 V, 0.4000 mV, 3.800 mA and ≈ 0.047 W, beside the serial record. |
| 20 | From reading to evidence | 12.488 × 0.0038 ≈ 0.047 W is worked out on the slide; the 3/13/30 mA bars use a true 0–30 mA scale. |
| 21 | See the difference | Before/after pair from one camera: HIGH / FREE / LED OFF versus LOW / OCCUPIED / LED ON. |
| 22 | A physical sequence in motion | The 3D barrier sequence runs alongside a 10-second timeline that stays in step with it. |
| 23 | How the system behaves | The reference table is grouped by stage of the journey; the one measured row is highlighted. |
| 24 | Where the concept is useful | Six applications, each pinned to the part that makes it possible. A note says this is not a claim of commercial readiness. |
| 25 | The value of the approach | Two lead advantages backed by project evidence, plus four supporting ones. |
| 26 | The journey resolves | The station from slide 4 returns as a band above one chain from solar to charging. The recorded values sit beside a list of what is not yet verified. |
| 27 | The next stage | A solid "today" line, then five dashed paths to the proposals, marked "proposed — not yet implemented". |
| 28 | Technical credibility | An editorial bibliography with a strip counting sources by year. |
| 29 | How the work was built | Six stages on the energy line, from gold to teal. |
| 30 | Real work, real evidence | The team's own images, hung like an exhibition with museum-style labels. |
| 31 | The destination | Back to navy and the cover station, with the spine fully lit. |

## 4. Motion

- **Morph:** objects with the same name glide between slides. This covers the spine, the headings, the block diagram (slide 7 → 8) and the power value (slide 19 → 20).
- **Builds:** step-by-step reveals are timed to match the 3D videos on slides 3, 7, 16, 18 and 22.
- **Counters:** short MP4s that stop exactly on the recorded value. An editable text box with the same value then appears on top, so the number is always right and can be changed.
- **3D videos:** set to play automatically. Each has a poster frame, so static views still show the scene.

## 5. Integrity checks against the content master

- **Slides:** all 31, in the original order, with the original headings.
- **Text:** the full abstract and all technical text.
- **Pins:** 2/3/4, 6, 7/9/11, 8/10/12, SDA 20 / SCL 21.
- **INA219 addresses:** 0x40, 0x41, 0x44.
- **References:** [9]–[18].
- **Power path:** shown only as documented. PV → controller → battery → DC paths → EV-1/EV-2; the isolated AC/DC supply → EV-3.
- **Charging names:** Slow / Medium / Fast are described as relative names. The deck is presented throughout as a 12V educational demonstrator, not commercial equipment.
- **Values:** only recorded ones appear:
  - 12.488 V, 0.4000 mV, 3.800 mA and ≈ 0.047 W, from the one preliminary INA219 test;
  - 3 / 13 / 30 mA, which were reported separately.
- **Not yet done:** priority control, complete charging cycles and simultaneous three-channel accuracy are marked as future work or not verified.
- **Images:** every 3D image is captioned as a visualisation. The wiring image is not altered.

## 6. Quality control actually performed

| Check | Result |
|---|---|
| Microsoft Open XML SDK 3.2 validator (Office 2016 and Microsoft 365 rules) | 0 errors |
| pptx skill package validator | Passed |
| Package structure (built-in checks) | Shape IDs unique on every slide; relationships and content types checked; the notes master has its own theme |
| Visual review: all 31 slides rendered in LibreOffice; every slide and every consecutive pair inspected | Defects found and fixed (listed below) |
| PDF | 31 pages, exported from the final PPTX |
| Package contents | 31 slides; 15 videos (8 3D animations, 7 counters); 48 media files; about 20 MB |

**Defects fixed during the visual review:**
- Overflowing labels on slides 2, 3 and 26.
- Overlapping elements on slides 7, 8, 9, 10, 11, 12, 18, 21, 22 and 26.
- On slide 4, crossing leader lines replaced with numbered rings.
- Image edges cleaned up on slides 5 and 25.
- Numbers that ran out of sequence on slide 24 removed.

**Repair warning:** the fixes for the earlier PowerPoint Repair warning are applied automatically on every build and are in place in this file:
- unique shape IDs
- a separate notes-master theme
- correct element order
- no duplicate paragraph properties
- correct content types

## 7. Not tested — stated plainly

- **Office apps:** not opened in Microsoft PowerPoint, Office 365, Keynote, or on an iPhone or iPad. The only checks were the validators and the LibreOffice render above.
- **Motion:** Morph transitions, entrance animations, video autoplay and counter timing have not been played in a slideshow. LibreOffice shows static frames only.
- **3D models:** generic visualisations, not the team's exact parts.
- **Logo:** still the asset already in the project (`logo_user.png`). Please send the official transparent logo if it differs.
- **LCD size:** the text says the LCD is 16 × 4, and that is kept. An earlier LCD photo showed a 20 × 4 module; please confirm the real one.
- **Slide 15 LCD:** an illustrative mock-up that uses the recorded values, and labelled as such.
