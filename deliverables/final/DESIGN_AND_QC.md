# Smart Solar EV — Final Review Deck: Design Concept and Quality Control

Revision 6 (current): the published-studies comparison expanded from one slide to four (35 slides). Revisions 5 and 4 below still apply, except that slide numbers from slide 8 onward move up by 3 (for example, the block diagram is now slide 11).

## R6. Comparison of Published Studies and the Proposed 12 V Prototype — slides 7–10

**Concept: "From research to real prototype".**
- A four-station research route runs under each title of the section: PV Systems, Storage & EMS → Control & Optimization → Charging & Scheduling → Our 12 V Prototype. The stations already covered are drawn solid and the current one is filled, so the audience always knows where they are.
- Slides 7–9 show each study as a research exhibit card. Every card keeps the four dimensions of Table 2.2: study / type, scope / method, main contribution, and gap or relevance. Each card also has a short Focus line that states its distinction, taken from your brief.
- Slide 10 is where the route arrives. The three research areas converge on the proposed project, and the 3D demonstrator visual shows where it ends.

| Slide | Title | Studies |
|---|---|---|
| 7 | PV Systems, Storage and Energy Management | [9] Atawi et al. (2021) Experimental · [10] Dan et al. (2022) Simulation · [11] Yap et al. (2022) Review |
| 8 | Advanced Control and Optimization Approaches | [12] Cabrera-Tobar et al. (2022) Control · [13] Vermeer et al. (2022) Optimization · [14] Bartolucci et al. (2023) Optimization |
| 9 | Charging Strategies, Scheduling and Practical Validation | [15] Jaman et al. (2023) Scheduling · [16] Ahmed et al. (2023) Simulation · [17] Dukpa et al. (2023) Optimization · [18] Oruganti et al. (2025) Review |
| 10 | Our Proposed Project: Positioning the 12 V Prototype | The proposed-project row of Table 2.2, plus relevance and limits and a takeaway |

**Accuracy.**
- A script compared every reference, author, year, study type, scope, contribution and gap statement on slides 7–10 with Table 2.2. All match word for word, including the proposed-project row (scope, contribution, and "Performance remains to be measured; not a real EV charger").
- One wording follows the table image rather than the retyped brief: [16] reads "Isolated PV/BESS charging; five flow modes", with a semicolon as in the report, where the brief has a comma.
- Each slide repeats the report's note that the gap statements compare research scope and evidence and are not claims that the authors failed their objectives. The speaker notes repeat it as a point to say aloud.
- Slide 10 presents V/I verification, local displays and demand control as **planned**, never as proven.

**Presenting.**
- Slides 7–9 open with the route and empty card outlines. **Each click reveals one study**, in order: reference, author, type, focus, scope, contribution, then gap.
- On slide 10, the research areas, the project panel and the 3D visual build automatically. Click 1 shows "Relevance and limits", and click 2 shows the takeaway.
- Speaker notes for slides 7–10 give a short spoken explanation of every study, click by click.
- Motion is fades and wipes only, consistent with the rest of the deck, with no zoom or scaling.

**Navigation.**
- The Contents slide reads "03 · Comparison of Published Studies and the Proposed 12 V Prototype — Slides 7–10", directly after Goals, Objectives & Scope.
- All later ranges were updated (11–14, 15–21, 22–27, 28–29, 30–31, 32–34), along with the speaker-note headers ("Slide N of 35") and the in-slide references "(slide 16)" and "(slide 23)".

**Validation (revision 6).**
- Open XML SDK 3.2 (Office 2016 and Microsoft 365): 0 errors.
- pptx skill validator: passed.
- All 35 slides were rendered and reviewed.
- The click sequence was checked in the file structure (3 / 3 / 4 / 2 click steps on slides 7–10). It has not been played in PowerPoint.

Revision 5: final finishing pass — Contents, motion and transitions, complete review. Revision 4 below is still accurate for the diagrams and the comparison slide.

## R5. What changed in revision 5

**Contents / roadmap (slide 2).**
- The roadmap now has nine chapters.
- The new chapter "03 · Comparison of Published Studies and the Proposed 12 V Prototype" (Slide 7) sits directly after "02 · Goals, Objectives & Scope" (Slides 5–6). It is marked as a filled node on the energy line.
- The chapters after it are renumbered 04–09. Every slide's eyebrow label (for example "04 · BLOCK & CIRCUIT DIAGRAMS") and every speaker-note header ("Section 0X – …, Slide N of 32") update from that list automatically.
- The cross-references "(slide 13)" and "(slide 20)" on slides 15, 16 and 26 were checked against their targets.

**Transitions.**
- The cause of objects "suddenly becoming very large and then small" was the Morph transition on every slide. Morph matches objects across two different slides and resizes and moves them on the way, so a title, panel or 3D image from one slide flew and scaled into an unrelated shape on the next.
- Morph has been removed everywhere. All 32 slides now use one calm 0.7 s fade, so the deck reads as one continuous piece.

**Video starts.**
- In the slideshow file, each 3D video (slides 1, 3, 12, 13, 17, 18, 19 and 23) now shows its own first frame before playback. Previously it showed its last frame, so the image visibly jumped back to the start when playback began. Now the slide opens exactly where the motion starts and settles on its final frame.
- The counters work the same way: an empty field, then a smooth ease-out count to the documented value, after which the editable number appears in the same position.
- The PDF shows the finished state of every slide.

**Motion language (audited on all 32 slides by script, not only the edited ones).**
- Entrances use only fade or a directional wipe. Energy paths and progress lines wipe left to right, following the direction of the energy flow. A single wheel is used for the gauge on slide 20.
- There are no zoom, grow, spin, bounce or motion-path effects.
- No object is animated twice, and every animated target exists on its slide.
- Each slide's entrances finish within about 1–5 s, except slides 19 and 23, whose captions wait for their 3D sequence (about 8–10 s).
- Diagrams reveal in stages: the block diagram in 5 stages that follow the energy path.

**Validation (revision 5).**
- Open XML SDK 3.2 (Office 2016 and Microsoft 365): 0 errors.
- pptx skill validator: passed.
- All 32 slides were rendered and reviewed.

**Could not be tested here.**
- The slideshow was not played in PowerPoint: there is no PowerPoint in this environment, and LibreOffice cannot show the timing faithfully. The checks above are a structural inspection of the timing, not a run of the slideshow, so please run it once in PowerPoint before presenting.
- Video playback was not tested, and iPhone/Keynote was not tested.
- The earlier file you returned had been saved by PowerPoint 16, which shows that version opened there.

Revision 4: technical updates from the revised report and a new comparison slide (32 slides). The visual design of revision 3 is unchanged; sections 1–7 describe that design, and section 0 lists what changed in this revision. Slide numbers in sections 3–7 are revision-3 numbers: from slide 7 onward, add 1.

**Files**
- `Smart_Solar_EV_Final_Review_35_slides.pptx`: the editable deck (16:9, 35 slides). All media is embedded and there are no external links.
- `Smart_Solar_EV_Final_Review_35_slides.pdf`: a matching static export (35 pages).
- `All_35_slides_preview.jpg`: a contact sheet of all slides.

## 0. Revision 4 — what changed

| Slide | Change | Source |
|---|---|---|
| 1 | Subtitle "Using Dynamic Power Management" (your edit, kept) | Your PPTX; report title page |
| 2 | Roadmap slide ranges updated for 32 slides | — |
| 7 (new) | **Comparison of Published Studies and the Proposed 12 V Prototype.** All ten studies [9]–[18] with study type, scope/method, main contribution, and gap or relevance to this project. The proposed 12 V demonstrator is a separate navy row. Includes the report's note that gap statements are not claims that the authors failed. | Table 2.2 (your image) and Section 2.2.11 |
| 8 | Block diagram redrawn from the revised Figure 3.1, built in 5 stages | Figure 3.1, Section 3.1.1 |
| 9 | Block-diagram explanation rewritten from the ten steps of Section 3.1.1 | Section 3.1.1 |
| 10 | Circuit image replaced with the revised Figure 4.1, with 13 numbered markers (pushbuttons and LEDs added) | Figure 4.1 |
| 11 | Circuit explanation rewritten. Adds: LCD 16 × 4 at 0x27; active-low IR sensors; internal pull-ups on the buttons; SG90 servo through 90° | Section 4.2 |
| 19, 21, 24 | Branch currents 10.3 / 35.6 / 282 mA (your edit), with the counters, bars and 0–300 mA scale redone to match | Your PPTX |
| 31 | Project Images now shows the revised circuit | Figure 4.1 |
| Cross-references | "(slide 12/19)" updated to "(slide 13/20)" | — |

**Block diagram as drawn on slide 8.** It follows Figure 3.1; the report's three columns are laid out as three rows.
- **Solar branch:** Solar Panel → MPPT Controller → Battery → DC–DC → INA219 Sensor → IR Sensor — EV-1 Slow.
- **Battery branch:** Battery → DC–DC → INA219 → IR Sensor — EV-2 Medium.
- **Grid branch:** Grid AC → AC–12 V DC Supply → INA219 → IR Sensor — EV-3 Fast.
- **Signals to the Arduino Mega 2560:** the INA219s over the I2C bus, the IR sensors, and the selection buttons.
- **Arduino outputs:** the I2C LCD and the indicator LEDs.

**Decisions taken where the report disagrees with itself.** The question dialog was declined, so each of these follows the reading the report supports best. Please confirm or correct:
1. **Third outlet:** Figure 3.1 labels it "EV-2 (fast)"; step 5 of the text says EV-3. The slide uses **EV-3 Fast**.
2. **Second battery:** Figure 3.1 draws a second "Battery" box with no input, but step 3 says one storage battery supplies both DC–DC stages, and Figure 4.1 shows two batteries. The slide copies Figure 3.1: two "Battery" boxes, with no connection added. The explanation says "battery-supported DC–DC stages", which is true either way.
3. **LEDs and buttons:** Figure 3.1 has six boxes labelled "LED", all with arrows into the Arduino. Section 4.2 and Figure 4.1 show 3 LEDs as outputs on pins 8/10/12 and 3 pushbuttons as inputs on pins 2/3/4. The slide shows **Indicator LEDs × 3** (output) and **Selection Buttons × 3** (input).
4. **Relays:** step 8 says a relay in each branch is controlled by the Arduino, but no relay appears in Figure 3.1 or Figure 4.1. Relays are **not drawn and not mentioned** on the slides.
5. **INA219 to Arduino:** Figure 3.1 draws no line from the INA219 sensors to the Arduino. The slide adds the I2C bus link, because Section 4.2 describes it (SDA 20, SCL 21, addresses 0x40/0x41/0x44).
6. **Branch currents:** you changed them to 10.3 / 35.6 / 282 mA in the PPTX, but the report (Sections 5.1 and 6.2) still says 3 / 13 / 30 mA. The deck now uses your values consistently on slides 19, 21 and 24. The speaker notes still contain the earlier original text, marked "UPDATED".
7. **LCD size:** the text says 16 × 4 (kept on the slides), but the Figure 3.8 caption says 20 × 4.

**Circuit image quality.** The report embeds Figure 4.1 at only 975 × 428 px. The slide uses it enlarged 2× with light sharpening, without editing its content. A higher-resolution original would print sharper.

**Validation (revision 4).**
- Open XML SDK 3.2 (Office 2016 and Microsoft 365): 0 errors.
- pptx skill validator: passed.
- The same anti-Repair fixes are applied.
- All 32 slides were rendered in LibreOffice and inspected.
- The file you returned had been saved by Microsoft PowerPoint 16, which shows it opened there. This new file itself has not been opened in PowerPoint.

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
