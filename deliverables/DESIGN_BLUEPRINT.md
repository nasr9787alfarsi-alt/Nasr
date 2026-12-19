# Design Blueprint — Smart Solar-Powered EV Charging Station (Final Review)

**Concept:** *From Sunlight to Smarter Mobility.* Follow the Energy. Discover the Engineering.
**Source:** the team's 31-slide final-review deck. It is the technical source only; every visual is rebuilt.

---

## 1. Audit of the original deck

| Area | Finding | Response in the redesign |
|---|---|---|
| Layout | Nearly every slide is a heading plus a grid of rounded cards (2, 3, 4 or 6). There is no change of pace. | Nine layout families. No two neighbouring slides share a composition. |
| Hierarchy | The heading is a category in capitals (e.g. "COMPONENTS SURVEY") with a small subtitle. Nothing tells the audience the point. | A small overline carries the category. The large title states the point in sentence case. |
| Text | Long paragraphs on 14 of 31 slides, often at 11–12 pt. | Text is cut to statements and short lines with a minimum of 18 pt for body text. The full original wording moves to the speaker notes. |
| Colour | Orange, teal, blue, green and pink compete. Colour has no meaning. | Warm editorial palette with fixed meanings (§2). |
| Diagrams | The block diagram has uneven boxes and one line style for power and signals. | Rebuilt with native shapes on a strict grid. Power, measurement and control each get their own line style. |
| Images | Small vendor photos inside cards, plus one small circuit image. | 3D components on ivory with soft shadows. The circuit is shown large in a dark lightbox. Original photos are kept on slide 30. |
| Evidence | Results sit in the same cards as everything else. | Results get their own data layouts, with large numbers labelled "preliminary". |
| Honesty | Good caveats are already present, but hidden in footnotes. | Caveats are kept and given a consistent visual form: a sage "scope" note and a hairline box. |

## 2. Colour system

| Role | Hex | Rule |
|---|---|---|
| Warm ivory | `F4F1E9` | Background of the light slides (25 of 31, about 81%). |
| Soft white | `FFFFFF` | Content surfaces: diagram panel, table, cards. |
| Charcoal | `252C2F` | All headings and body text on light slides. |
| Solar amber | `D49A38` | **Energy only:** PV, power paths, key numbers, and the energy-pathway signature. Never decorative. |
| Muted sage | `7D8D7B` | Sustainability, scope notes and "proposed / future" tags. |
| Steel blue | `668394` | Electrical measurement, monitoring, control and technical labels. |
| Warm grey | `DCD9D0` | Hairlines and dividers. |
| Deep graphite | `263238` | Background of the six cinematic dark slides (1, 9, 12, 18, 26, 31; about 19%). |

Secondary text is warm grey-brown `6B6A63`. On dark slides, text is ivory and labels are `A9B4B8`.

The deck uses one colour identity throughout. Chapters do not change hue.

## 3. Typography

- **Titles:** Aptos Display, 28–32 pt (cover 40 pt), charcoal, sentence case, left-aligned.
- **Body:** Aptos, 18–20 pt; diagram labels 14–16 pt; notes 12–13 pt; references 12 pt.
- **Overline:** Aptos 12 pt with letter spacing, in the form `03 · Architecture`. The chapter number is amber and the label is steel blue.
- **Numbers:** Aptos Display at 44–80 pt for measured values.
- Bold is used for the lead words of a row only. Capitals are used for overlines and for the students' names, which are kept exactly as written.

## 4. Grid and spacing

- 16:9 canvas, 13.333 × 7.5 in. Outer margin 0.75 in. Twelve columns with 0.25 in gutters.
- The header band sits from y 0.55 to 1.75: overline, then title.
- Content area: y 2.05 to 6.55.
- The footer sits at y 6.95: a hairline energy rail, the chapter name and the page number.

## 5. Signature: the energy pathway

- A warm-grey hairline runs along the footer. An amber segment grows along it chapter by chapter, with a node at the current chapter.
- Its objects carry the same names on every slide, so PowerPoint Morph moves the amber energy forward as the story advances.
- On diagrams, amber always means the power path. Information never travels on an amber line.

## 6. Line language for every diagram

| Meaning | Style |
|---|---|
| Power flow | Amber, solid, 2.25 pt, arrow head |
| Measurement (INA219 → Arduino over I2C) | Steel blue, solid, 1.5 pt |
| Control / signal (Arduino ↔ LCD, IR, LEDs, buttons, servo) | Steel blue, dashed, 1.5 pt |
| Grid / alternative source | Charcoal, solid, 2 pt |

Only connections shown in the original block diagram or stated in the original text are drawn.

## 7. Image and 3D direction

- **3D models:** soft-studio components (rendered with three.js) on ivory. They have a contact shadow only: no pedestals, glows or neon.
- **Demonstrator model:** a light-aluminium tabletop board. Its trace lines follow the line language in §6.
- **The circuit figure** (Figure 4.1) is never redrawn. It is shown on a white mat inside a graphite lightbox, with numbered markers outside the image.
- **Original photographs** (component illustrations supplied with the deck) appear on slide 30 only, with honest captions.
- The source contains no photographs of the assembled prototype, so none are shown or invented.

## 8. Chapters and pace

| Chapter | Slides | Light / dark |
|---|---|---|
| 01 Vision | 1–2 | dark cover → light |
| 02 Idea | 3–6 | light |
| 03 Architecture | 7–10 | light, light, **dark lightbox**, light |
| 04 Hardware | 11–17 | light, **dark solar showcase**, light ×5 |
| 05 Evidence | 18–23 | **dark modes**, light ×5 |
| 06 Outlook | 24–27 | light, light, **dark conclusion**, light |
| 07 Record | 28–31 | light ×3, **dark close** |

**Transitions:** Morph is used throughout, so the footer energy moves and shared 3D objects glide. Inside a slide, entrances are limited to short fades and wipes.

## 9. Slide-by-slide composition (original order)

| # | Family | Statement title | Composition |
|---|---|---|---|
| 01 | A · Editorial opening (dark) | Smart Solar-Powered EV Charging Station | The 3D demonstrator bleeds in from the right. The logo, a title block and an amber hairline sit on the left. A compact five-row team register (names and IDs exactly as in the original), then the supervisor and the term. |
| 02 | A · Journey | Follow the energy from sunlight to the charging bay | A horizontal pathway of seven chapter stations along an amber line. Each station has a number, a name and its original roadmap topics. |
| 03 | C · Full-width visualisation | A 12V tabletop station that turns sunlight into monitored model charging | The large demonstrator model with leader-line labels, and a right-hand column: what it is · what it demonstrates · technologies · scope. |
| 04 | B · Split editorial | Renewable supply, storage and monitoring — at laboratory scale | A large PV render on the left. Three numbered arguments (solar, storage, monitoring) and a pull statement. |
| 05 | D · Typographic list | Five objectives carry the project from parts to proof | Five large-numbered rows, each with an objective, a one-line action and a steel "builds on" tag. There are no icon cards. |
| 06 | G · Comparison | A supervised 12V demonstrator — not a road-vehicle charger | A two-column "this project is / is not" comparison over a band showing the four goals, plus a sage scope note. |
| 07 | C · Full-width diagram | Every component has a defined role in the energy pathway | A rebuilt block diagram on a white panel: power row, grid row, measurement and control row, with a legend. |
| 08 | D · Technical walkthrough | Energy flows from one source into three monitored branches | An exploded 3D layer view and a numbered five-step walkthrough. One "still to validate" line. |
| 09 | H · Evidence (dark) | The actual wiring layout, as submitted | The circuit at maximum size on a white mat with 11 numbered markers and a key column. Caption: Figure 4.1. |
| 10 | D · Technical | One controller, one I2C bus, twelve assigned pins | A native Arduino Mega pin map: pin stubs grouped into I2C, sensing, indication, input and actuation, with an address panel. |
| 11 | F · Inventory | The bill of materials, grouped by what each part does | Three subsystem columns (Energy · Monitoring & control · Parking interface), each listing component, quantity and function. Note on "1+" and "Multiple". |
| 12 | E · Component showcase (dark) | Sunlight enters the system through the panel and its controller | A large panel and controller with an amber flow line between them and two short descriptions. |
| 13 | E · Paired | Two supply paths feed the branches — they are not interchangeable | Battery on the left, AC/DC on the right, with a mini path map: battery → bus → Slow/Medium; grid → AC/DC → Fast. |
| 14 | E · Split | Conversion conditions the power; the Mega makes the decisions | A vertical divide: power conversion (amber) on one side and control (steel) on the other. |
| 15 | E · Measurement chain | Each branch is measured, then reported on one shared bus | A chain from shunt → INA219 → I2C → LCD, with the two components and their key facts. |
| 16 | E · Pairing | Detection on one side, indication on the other | IR sensor → Mega pin → LED, shown for three positions as a pin-pair table. |
| 17 | E · Connected | The barrier admits a car; the model batteries stand in for vehicles | The servo with its 90°→0° arc diagram, and the cell packs with a safety rule. |
| 18 | G · Comparison (dark) | Three branches, three preliminary laboratory readings | The demonstrator bays, with 3 / 13 / 30 mA in large type and proportional bars. Caption: relative names only. |
| 19 | F · Data | One INA219 channel responded with consistent readings | Four large readings in a 2×2 measurement grid, the serial-monitor transcription label, and a caveat. |
| 20 | F · Equation | Power follows from the two measured quantities | A hero equation P = V × I with the worked numbers, plus columns for "what this shows" and "what it does not yet show". |
| 21 | G · Before/after | A vehicle changes three program states | The two bay renders side by side with a state table (IR, position, LED). The program-defined response caveat is noted. |
| 22 | D · Process | Request, check, then open — or stop | A numbered 4-stage process (Request → Check IR → FREE: servo 90°→0°→90° / FULL: no movement) with the barrier render. |
| 23 | F · Table | Operating references for every part of the demonstrator | An editorial white table of 9 rows × 3 columns with an amber row for the preliminary readings. |
| 24 | B · List + image | Where this demonstrator could be useful | Six numbered potential uses beside the demonstrator model, with a sage "potential, not demonstrated" tag. |
| 25 | D · Statement + grid | Why the design is worth building on | A statement on the left and a 2×3 hairline grid of advantages with no cards. |
| 26 | A · Statement (dark) | Designed, integrated, preliminarily demonstrated | A three-step status ladder and a "not yet verified" block, plus a certification note. |
| 27 | D · Pathway | What would turn the demonstrator into a validated system | Five recommendation rows along a rising line, each tagged "Proposed". |
| 28 | D · References | Research reviewed in the team report | Two columns of [9]–[18] with author/year in charcoal and the topic in grey. |
| 29 | D · Workflow | Six stages took the project from concept to review | A native stepped staircase of six stages with no dates, as in the original. |
| 30 | H · Documentary | Project documentation | The circuit large on a white mat and the two original slide 30 illustrations, all with honest captions. |
| 31 | A · Close (dark) | Thank you | Mirrors the cover: demonstrator, logo, "Questions & Discussion" and the original subtitle line. |

## 10. Accuracy rules applied

- Pins, addresses, readings and names are copied from the source and checked by script after the build.
- The 3/13/30 mA values are labelled as preliminary, reported separately, and not simultaneous.
- Load shedding, source priority, full charging cycles and three-channel accuracy are always marked as not yet validated or proposed.
- Applications are labelled as potential uses.
