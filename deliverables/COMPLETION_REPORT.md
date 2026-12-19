# Completion Report — v5 "The Engineering Behind the Energy"

**Files**
- `Smart_Solar_EV_Final_Review_Premium.pptx`: editable 16:9 deck, 31 slides in the original order, 7.6 MB.
- `Smart_Solar_EV_Final_Review_Premium_preview.pdf`: LibreOffice render.
- `v5_key_slides_preview.jpg`: the prototype slides 01, 07, 12, 18, 19, 30, 31 (plus 03).
- `DESIGN_BLUEPRINT.md`: the v5 creative blueprint.

## What changed from v4
| v4 problem | v5 response |
|---|---|
| One template on every slide (overline, heading, cards, thin footer rail) | No shared header or rail. Each slide has its own composition. The only repeated element is a 9 pt page number. |
| Repeated white isometric platform | Removed. The 3D work is now cinematic: an opaque, lit tabletop demonstrator (cover, abstract, applications, closing) plus dark and ice product close-ups (slides 12, 14, 16, 17). |
| No visual climax | Five moments: the cover (full-bleed scene), slide 07 (full-slide architecture on graphite), the hardware run 12–17 (alternating full-bleed close-ups and a diptych), slide 18 (three lit branch scenes with 60 pt values and proportional bars), and slide 31 (the same demonstrator at dusk). |
| Text arranged, not art-directed | Large editorial type where it carries the message: 300 pt "5", 150 pt "12V", 130 pt "12.488 V", 110 pt "P = V × I", and the stacked "Designed. / Integrated. / Preliminarily demonstrated." |
| Timid beige and gold | Midnight graphite #151D26, deep blue #243B63 and ice #F4F6F8 alternate light, dark and image slides. Cobalt #4169E1 marks DC power and structure. Orange #F07838 is kept for the solar source and the focal values. |

Diagram colour code: cobalt solid = DC power; white = grid AC; grey solid = measurement / I2C; grey dashed = control signals.

## What was actually tested
- The deck was built with pptxgenjs, and `validate.py` (OOXML schema) **passed**.
- LibreOffice converted it to a 31-page PDF. **All 31 slides were inspected visually**, and every overlap found was fixed.
- An automated text check found every required fact:
  - the five names/IDs and the supervisor;
  - FALL 2026–2027;
  - 12.488 V, 0.4000 mV, 3.800 mA, ≈ 0.047 W, "12.488 × 0.0038";
  - SDA 20 / SCL 21, 0x40 / 0x41 / 0x44, pins 7·9·11, 8·10·12, 2·3·4 and 6, LCD 16 × 4;
  - references [9]–[18];
  - the required scope and safety phrases.
- The 3 / 13 / 30 mA values appear only as reported, separate, preliminary readings (slides 18, 20, 23).
- Other file checks:
  - 0 external links.
  - Text fonts are only Aptos Display / Aptos.
  - All 31 speaker notes are present and mapped to the correct slides.
  - All images are embedded.

## Not tested / limitations
- **Not opened in Microsoft PowerPoint.** Aptos is not installed here, so the renders use Liberation Sans as a substitute. Line breaks may differ slightly in PowerPoint.
- **Animations not previewed.** The Morph transitions and entrance animations are written into the file but have not been played.
- **No authentic prototype photographs exist in the source deck.** Every 3D scene is a labelled concept visualisation, not a photo. Slide 30 uses the team's circuit layout and the two component illustrations from the original deck. To make it a true photographic evidence slide, please supply real photographs of the build.
- **The pin-to-parking-position pairing is not stated in the source,** so none is shown.
- The logo is the supplied PNG at its original resolution.
- The results describe one INA219 test plus separately reported currents. No full validation, simultaneous three-channel accuracy or complete charging cycle is claimed.
