# Creative Blueprint v5 — *The Engineering Behind the Energy*

The v4 "warm editorial" direction has been rejected and replaced. This document records why it failed and what replaces it.

## 0. Why v4 failed (honest review)

| Problem in v4 | Evidence | Correction in v5 |
|---|---|---|
| **One formula on every slide** | 29 of 31 slides used the same overline, title, content block and amber footer rail, so every slide could be predicted. | There is no shared header or footer. Each slide is composed for its message; the only repeated element is a small page number. |
| **Weak 3D identity** | The same white isometric board appeared on 5 slides, and components were small objects on ivory. | New cinematic renders on seamless studio backdrops: a solar-canopy hero, low-angle close-ups, three individual branch "portraits", and a cutaway exploded view. The old platform is no longer used. |
| **No climax** | Cover, diagram, results and ending all had the same visual weight. | Five planned highlight moments (§7) get full-bleed or full-slide treatment. Supporting slides are deliberately quieter. |
| **Text arranged, not directed** | Every title was the same size and every body was 15–17 pt, so there was no scale contrast. | Scale is used deliberately: a 300 pt numeral, 120 pt measured values, 44–66 pt statements, against 13–15 pt supporting text. |
| **Timid colour** | Beige, grey and thin amber lines. | A confident graphite, deep blue and cobalt identity with a signal-orange focal colour (§2). |

## 1. Visual identity

The real 12V demonstrator is the hero, and the engineering is the story. Three visual worlds alternate:
- **The real project:** the actual circuit figure and the supplied component documentation.
- **The engineering:** large native diagrams and pin maps.
- **The experience:** cinematic renders, editorial statements and data moments.

Every 3D image is explicitly a *visualisation*. None is presented as a photograph.

## 2. Colour palette and rules

| Colour | HEX | Rule |
|---|---|---|
| Midnight graphite | `151D26` | Cinematic and dark slides (8 slides) |
| Deep blue | `243B63` | Technical surfaces (5 slides) |
| Vivid cobalt | `4169E1` | DC power paths in all diagrams, key engineering information, numbering |
| Signal orange | `F07838` | Focal points only: the solar source, the hero reading (power), the "Fast" branch, "potential/proposed" tags |
| Ice white | `F4F6F8` | Editorial and technical light slides (18 slides) |
| Cool grey | `AAB4C0` | Secondary text, measurement lines, control lines |
| Soft charcoal | `303943` | Main text on light slides |
| Support tones | `E6EAEF` mist, `C9D3E0` body text on dark | Surfaces and readable body text |

Rhythm: light 18, graphite 8, deep blue 5, and no more than two dark slides in a row. There are no gradients other than natural render lighting, and no glows.

## 3. Typography

Aptos Display (headlines and numbers) and Aptos (text) only.

| Level | Size |
|---|---|
| Cover title | 50 pt |
| Statements | 36–54 pt |
| Slide headlines | 28–34 pt |
| Measured values | 44–130 pt |
| Body | 14–18 pt |
| Labels | 11–13 pt with letter spacing |

Headlines state the point. Long text lives in the speaker notes.

## 4. 3D language

All 3D uses three.js studio renders: seamless backdrops matched to the slide colour, a spot key light, a cool rim light and soft contact shadows.

| Render | Use |
|---|---|
| Hero | A tabletop demonstrator model with a single-slope PV canopy over three model bays, with the energy section, Arduino/LCD and barrier |
| Close-ups | Solar input, buck converter, Arduino Mega, INA219 + LCD, IR + LED, servo + model batteries |
| Branch portraits | Three, each a bay with its car, post, cable and INA219 |
| Cutaway | Exploded three-tier view |

Renders that do not fill the slide fade into the background, so there are no image boxes.

## 5. Photographic direction

The source deck contains **no photographs of the assembled prototype**. Slide 30 therefore presents the authentic documentation that does exist: the team's wiring layout (Figure 4.1) and the two original slide 30 illustrations. These are shown as numbered "plates" with cinematic cropping and captions. If the team supplies real prototype photos, slide 30 and the cover caption are the places to use them.

## 6. Diagram style

| Line | Meaning |
|---|---|
| Cobalt solid, 2.75 pt, with arrow | DC power |
| White or charcoal solid | Grid AC |
| Cool grey solid | Measurement (I2C) |
| Cool grey dashed | Control and parking signals |

Orange appears only at the solar source and on focal values. Diagram nodes on the architecture slide carry the component renders. Only connections stated in the source are drawn.

## 7. Five highlight moments

1. **Opening (slide 1):** a full-bleed canopy hero with the title on dark negative space and a credits band for the team.
2. **System reveal (slide 7):** a full-slide architecture on graphite with rendered component nodes.
3. **Inside the hardware (slides 12, 14, 16, 17):** a full-bleed solar showcase, a split conversion/control diptych, an IR macro and a servo/load close-up.
4. **Three branches (slide 18):** three branch portraits with 60 pt readings and proportional bars.
5. **Results and final reveal (slides 19, 20, 31):** a 130 pt bus-voltage figure, a 110 pt equation, and a closing render of the same model from the opposite side, at dusk.

## 8. Slide-by-slide composition

| # | Ground | Composition |
|---|---|---|
| 1 | Full-bleed render | Canopy hero. Title on the left; credits band with five names and IDs, supervisor and term; "3D concept visualisation" caption. |
| 2 | Ice | 54 pt statement on the left; 7-chapter vertical journey on the right with a cobalt spine. |
| 3 | Deep blue | Model render bleeding from the right; 32 pt statement plus three facts and the scope line on the left. |
| 4 | Ice | Large PV render on the left with a pull statement; headline and three numbered arguments on the right. |
| 5 | Ice | 300 pt "5" numeral, headline, and five objectives as a connected left-to-right sequence. |
| 6 | Deep blue / ice split | "12V" at 140 pt (within scope) versus "Not a road-vehicle charger" (outside scope). |
| 7 | Graphite | **Highlight:** full-slide architecture with rendered nodes and a legend. |
| 8 | Ice | Large exploded cutaway; five-step walkthrough colour-coded by line meaning. |
| 9 | Ice | Circuit at 9.6 in wide on a white mat; numbered markers and a key. |
| 10 | Deep blue | Arduino render at the centre; I2C group on the left and pin numbers at 26 pt on the right. |
| 11 | Ice | Three subsystem columns with renders. |
| 12 | Full-bleed render | **Highlight:** solar input showcase with callouts. |
| 13 | Ice | Two supply rows, each a render plus a path chain. |
| 14 | Deep blue / ice diptych | Buck close-up versus Mega close-up. |
| 15 | Ice | Measurement chain, INA219 + LCD close-up, two short texts. |
| 16 | Full-bleed render | IR + LED macro with the logic chain and pin numbers. |
| 17 | Full-bleed render (ice) | Servo + model batteries with the safety rule. |
| 18 | Graphite | **Highlight:** three branch portraits, readings and bars. |
| 19 | Ice | **Highlight:** 130 pt bus voltage plus three secondary readings and a caveat. |
| 20 | Deep blue | 110 pt equation; "shows" versus "not yet" columns. |
| 21 | Ice | Before/after bay renders with a state table. |
| 22 | Ice | Barrier render plus a four-stage horizontal sequence with FREE/FULL branches. |
| 23 | Ice | Full-width editorial table. |
| 24 | Graphite | Render on the right; six potential uses tagged in orange. |
| 25 | Ice | 44 pt statement plus a 2×3 numbered grid. |
| 26 | Graphite | "Designed. Integrated. Preliminarily demonstrated." at 44 pt, plus a "not yet verified" block. |
| 27 | Ice | Rising development path with five "Proposed" nodes. |
| 28 | Ice | Two-column references. |
| 29 | Ice | Staggered stage bars, Gantt-style without dates. |
| 30 | Graphite | Documentary plates. |
| 31 | Full-bleed render | **Highlight:** dusk view of the same model; Thank you. |

## 9. Accuracy rules

- The 12V educational demonstrator only.
- Slow, Medium and Fast are relative labels, and the 3/13/30 mA readings are preliminary.
- No claim of full charging cycles, three-channel accuracy or automatic priority control.
- The circuit figure is unaltered.
- Applications are potential uses, and future work is proposed.
