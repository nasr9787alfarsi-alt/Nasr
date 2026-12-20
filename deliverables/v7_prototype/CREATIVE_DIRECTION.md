# Energy in Motion — v7 prototype on the supplied palette

Status: a **prototype for approval** — 8 of the 31 slides, designed as final. The original order, headings and text are unchanged. The full deck is not built until you approve.

## What changed from v6, and why

| Your direction | What I did |
|---|---|
| Use the supplied palette as the official identity | Every colour on every slide is one of the six supplied colours. Teal, graphite and the v6 blues are gone. |
| One background for slides 2–30 | All prototype slides from 2 onward sit on Warm Off-White `#F6F5F0`. Deep Midnight Navy is used only for the cover (and will be used for the Thank You slide). |
| Variety through composition, not colour | Each slide uses a different composition (dial, diagram, 3D component scene, data + 3D, instrument, sequence, gallery). The colour rules stay fixed. |
| 3D must explain and move | Four animated 3D scenes (below), each tied to the text of its slide. |
| The 3D must feel part of the page | The 3D scenes are rendered on the same off-white with a navy tabletop. Their backgrounds are colour-matched to `#F6F5F0` and feathered at the edges, so they blend into the page instead of sitting in a box. |

## Colour rules

| Colour | HEX | Role |
|---|---|---|
| Deep Midnight Navy | `#142B45` | Headings, body text, structure, the 3D tabletop, cover stage |
| Warm Off-White | `#F6F5F0` | Background of slides 2–30 |
| Clean White | `#FFFFFF` | Cards, diagram nodes, photo mats |
| Electric Blue | `#2389C9` | Power flow, DC architecture, measured values, gauge |
| Solar Amber | `#F2B84B` | Sunlight, solar generation, the active section, the emblem |
| Soft Slate Grey | `#718096` | Secondary text, captions, grid AC, dashed limitation boxes |

- **Amber on the light background.** Amber is too light to read as text there (about 1.8:1 contrast), so it is used only for marks, bars and lines. Amber text appears only on navy.
- **Measurement (I2C).** Measurement lines are navy dotted lines, so no extra colour was needed.
- **3D colours.** Small tonal shades appear inside the 3D renders (the lighter navy of the tabletop, metal, tyres). These are material shading, not new identity colours.

## The four 3D scenes

All four are captioned as visualisations. None is presented as a photograph or as recorded footage.

1. **Cover, 8 s.**
   - Light reaches the canopy panels.
   - Energy flows PV → controller → battery (amber), then along the 12V bus to the DC–DC converters and EV-1 / EV-2 (blue).
   - The grid-fed AC/DC path runs to EV-3.
   - The INA219s flash, then the posts light.
   - The topology follows the block diagram.
2. **Slide 12, 7 s.** Sunlight sweeps the panel; energy runs panel → controller (its screen wakes) → battery (the level bars fill). This acts out the two original paragraphs.
3. **Slide 18, 8 s.**
   - The canopy lifts away (an exploded view) to reveal the three branches.
   - Each branch is then shown **one at a time**: EV-1, then EV-2, then EV-3 via the isolated AC/DC supply.
   - It is deliberately sequential, because the 3 / 13 / 30 mA readings were reported separately. Each number on the left appears as its branch lights.
4. **Slide 22, 10 s.** This follows the submitted control logic exactly:
   1. A car arrives and stops at the barrier.
   2. A pushbutton requests the Medium position.
   3. The selected IR detector is checked (a pulse); the LCD shows FREE.
   4. The servo barrier lifts and the car drives into the bay.
   5. The barrier lowers.
   6. The bay's IR detects the car and its LED turns on.

   The Fast bay is occupied from the start, with its LED already on. The step strip (REQUEST → CHECK IR → FREE → OPEN / FULL → STOP) appears in step with the animation. The caption repeats the original caveat: integrated hardware trials are still pending.

## Prototype slides

- **1 — Cover:** navy stage, animated station, original title block, names and supervisor line.
- **2 — Contents:**
  - The Energy Core emblem sits at the centre of an eight-segment dial.
  - The segments are white with soft shadows; section 01 is amber and pushed outward.
  - The original eight items are listed on the right.
- **7 — Block Diagram:** an editable vector diagram with white nodes on off-white. All original labels are kept. Paths draw in the order the power flows.
- **12 — Solar-Energy Section:** the full-page solar scene, with both original paragraphs pinned to the parts they describe.
- **18 — Charging Modes & Priority:** values on one 0–30 mA scale, the 3D branch sequence, and both original notes, plus the slide-23 sentence on separate readings.
- **19 — INA219 test:** a blue gauge around 12.488 V, the other three values, the original Serial Monitor image and the original qualification.
- **22 — Parking and Barrier Sequence (new in this round):** the full original text alongside the barrier animation. It is added because your brief asks specifically for the barrier and IR scene.
- **30 — Project Images:** the three original images only, untouched, on white mats.

## Open items and honest limits

- **Logo.** The cover still uses the previous transparent logo. Send your file and I will place it as supplied.
- **Fonts.**
  - Bahnschrift and Aptos ship with current Windows / Microsoft 365, but may be substituted on a Mac or older Office.
  - The previews were rendered in LibreOffice with stand-in fonts, so spacing in PowerPoint will differ slightly.
- **Not verified in PowerPoint.** Video autoplay, Morph and the timed entrances follow the PowerPoint file format and pass the Office XML validator. LibreOffice shows only each video's last frame. Please run the slideshow in PowerPoint.
- **The 3D models are generic.** They are illustrative models of each component type, not reconstructions of your exact hardware.
- **LCD module.** The LCD photo on slide 15 shows a 20×4 module while the text says 16×4. Neither has been changed.
