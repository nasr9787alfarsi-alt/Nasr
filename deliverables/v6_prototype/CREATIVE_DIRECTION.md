# Energy in Motion — From Sunlight to Smarter Mobility
### Creative direction · Phase 1 (discovery) and Phase 2 (design system) · prototype round

Status: this is a **prototype for approval**. It contains 7 of the 31 slides (1, 2, 7, 12, 18, 19, 30), designed exactly as they would appear in the full deck. The full deck will not be built until you approve this direction.

---

## 1. The concept

The project is about energy moving through a system: sunlight becomes DC power, it is stored, converted, measured and divided into three branches. The deck tells that same story visually. One idea runs through every slide: **energy enters at the source and travels, visibly, toward the vehicles**.

- **Story spine:** Sunlight → Generation → Storage → Conversion → Monitoring → Three branches → Results → Future.
- This spine sits *on top of* the original 31-slide order. It does not reorder it. The original sequence already follows this path (diagrams → components → modes → results → conclusion), so the visual story reinforces the academic one.

## 2. What I took from the reference video, and what I didn't

What the video actually does (studied frame by frame):
- **A persistent emblem.** It starts as a small mark, expands into rings, becomes the title badge, then becomes the hub of an 8-part agenda wheel.
- **Section wheel.** The wheel rotates so the active segment "pops out" toward its section.
- **Restraint.** One strong colour plus white, soft depth, and reveals in sequence.
- Its "3D" is soft embossed geometry, not modelled objects.

**Adopted as principles:**
- One emblem that keeps transforming.
- A rotating section dial (our original roadmap also has exactly 8 sections).
- Disciplined colour.
- Sequenced reveals.
- Morph continuity between slides.

**Not copied:**
- Its red-and-white frames, icons, layout grid and badge styling.
- Our emblem is the project's own **Energy Core**: an amber disc, a lightning bolt and two rings.

## 3. Colour, with a job for each

| Role | Name | HEX | Used for |
|---|---|---|---|
| Stage (dark) | Graphite | `#121820` | Cover, data and results slides, documentation |
| Stage (light) | Paper | `#F6F7F9` | Reading slides; `#FFFFFF` for diagrams |
| Text | Ink / Slate | `#18202A` / `#5D6976` | Headings and body / subtitles and captions |
| **Generation** | Solar amber | `#F29A16` | Solar paths, the PV source, the active section, the emblem |
| **Power** | Electric blue | `#2563EB` (on dark `#6B95FF`) | DC bus, conversion paths, architecture |
| **Measurement** | Signal teal | `#14B8A6` (text `#0E8F82`) | INA219, readings, I2C |
| **Limits / future** | Boundary grey | `#8A96A3` | Dashed boxes for limitations, planned functions, grid AC |

Tints for fills: amber `#FDF0DC`, blue `#E4ECFD`, teal `#DDF5F2`.
No neon, no decorative gradients, and no glow except the energy itself in the 3D scenes.

## 4. Typography (two families)

- **Bahnschrift** (Light / Regular / SemiBold / Bold): headings, numerals, labels. It is an engineered DIN-style face that suits instrument readouts.
- **Aptos**: body text and captions.
- **Headings keep their exact original wording.** They are set in title case (e.g. "CHARGING MODES & PRIORITY" → "Charging Modes & Priority") to avoid long runs of capitals. This is a reversible styling choice, not a rename. If you prefer all-caps, it is a one-line change.

## 5. The motif and how it evolves

| Stage | Slide | What the Energy Core does |
|---|---|---|
| Source | 1 Cover | The emblem alone, as the origin of the energy |
| Map | 2 Contents | The emblem becomes the hub of an 8-segment dial. Segment 01 is amber and pushed outward. |
| Navigator | Section openers (3, 5, 7, 11, 18, 24, 26, 28) | A small dial top-left. It rotates so the active section's segment points at the heading. Morph turns it between sections. |
| Node | 7 Block Diagram | The PV node carries the amber source mark |
| Gauges | 18 Charging Modes | The rings become three proportional gauges (3 / 13 / 30 mA on one 0–30 mA scale) |
| Instrument | 19 INA219 test | One ring becomes the teal bezel around 12.488 V |
| Resolution | 31 Thank you | All eight segments lit around the core (full deck) |

It is never a logo stamped in a corner. It appears only where it carries information: where we are, what is flowing, how much.

## 6. How the 8 roadmap sections connect

- **01 Abstract & Introduction** (3–4): editorial; the light stage introduces the problem.
- **02 Goals, Objectives & Scope** (5–6): editorial and minimal-technical.
- **03 Block & Circuit Diagrams** (7–10): white engineering stage. The diagrams use the same colour roles as the 3D energy paths, so a viewer who saw amber → blue on the cover reads the diagram instantly.
- **04 Components Used** (11–17): component focus. A "journey strip" (Sunlight · Generation · Storage · Conversion · Monitoring · Branches) shows where each part sits in the chain.
- **05 Results & Discussion** (18–23): a deliberately different language — a dark stage with clean data visualisation and no 3D, so results read as evidence, not illustration.
- **06 Applications & Advantages** (24–25): editorial and comparison.
- **07 Conclusion & Future Scope** (26–27): limitations and planned functions use the dashed "boundary" style.
- **08 References & Project Stages** (28–30): minimal-technical, a timeline, and the original documentation images.

## 7. 3D and motion

**Two animated 3D scenes** (real-time renders, embedded as MP4 video that autoplays when the slide opens):
- **Cover (8 s).**
  - The camera eases toward the demonstrator as light reaches the canopy panels.
  - Energy travels PV → controller → battery (amber), then along the 12V bus (blue), through the DC–DC converters to EV-1 and EV-2.
  - In parallel, the grid-fed AC/DC path runs to EV-3.
  - The INA219s flash teal, then the posts and car ports light.
  - The topology follows the block diagram exactly.
- **Slide 12 (7 s).**
  - Sunlight sweeps the panel and the cells warm.
  - Energy runs panel → controller; the controller screen wakes.
  - Energy runs controller → battery; the battery level bars fill.
  - This illustrates exactly what the two original paragraphs say.

**Labelling:** both scenes are labelled "3D visualisation … not a photograph". No 3D image is presented as the team's hardware.

**PowerPoint-native motion:**
- Morph transitions between slides, with named objects so the dial turns and the rings carry over from slide 18 to 19.
- Fade and left-to-right wipe entrances, always following the direction of energy flow. On slide 7, the paths draw in the order the power actually flows.

## 8. How this avoids the problems of the previous round

| Previous problem | Now |
|---|---|
| Generic 3D that explained nothing | 3D only where it shows the energy path, and it moves along the real topology |
| Repetitive layouts | Composition families A–H assigned per slide (see moodboard board 2) |
| No coherent idea | One motif with a defined life-cycle, and colours with fixed meanings |
| Paraphrased headings and content | Text taken verbatim from the locked content master (`CONTENT_MASTER.md`) |
| Order changes | All 31 slides keep the original order; the prototypes are numbered by their original position |

## 9. Accuracy notes on the prototype slides

- **Slide 2:** the eight items are exactly the original eight. I added small "Slides 3–4"-style ranges for navigation. They can be removed if you prefer.
- **Slide 7:** all original labels are kept. "EV-1 Slow / EV-2 Medium" are shown as two outputs of the DC–DC charger (the original shows them in one box).
- **Slide 18:**
  - Values and both original notes are unchanged.
  - The rings share one 0–30 mA scale so the three readings are directly comparable.
  - To make it clear that these were not measured simultaneously, I reused the original line from slide 23: "Preliminary separate readings; simultaneous validation is pending."
- **Slide 19:** all four values, the original Serial Monitor image and the original qualification sentence are kept.
- **Slide 30:** only the three original documentation images, untouched, with their exact captions.

## 10. Open items and honest limits

- **Logo.** The cover uses the transparent logo from the previous round. I will swap in your supplied transparent file as-is (no redrawing, recolouring or effects) when you send it.
- **Fonts.**
  - Bahnschrift and Aptos ship with current Windows / Microsoft 365. On a Mac or older Office they may be substituted. For the final file I can switch to a safer pair if the presenting machine is unknown.
  - The preview images were rendered in LibreOffice with metric-similar stand-ins (Barlow Semi Condensed and Inter), so spacing in PowerPoint will differ slightly.
- **Not yet verified in PowerPoint.** Morph, video autoplay and the entrance animations follow the PowerPoint file format and pass the Office XML validator. LibreOffice (used for the previews) shows only the poster frame of each video and no Morph. Please run the slideshow in PowerPoint to see the motion.
- **LCD module.** The original LCD photo (slide 15) shows a 20×4 module while the text says 16×4. I have not changed either; you may want to check it.
- There are no photographs of the assembled prototype in the source deck, so none are used.
