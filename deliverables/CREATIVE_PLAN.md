# Creative Plan — "From Sunlight to Smarter Mobility · Follow the Energy"

## 1. Visual system

### Colours
| Colour | Hex | Used for |
|---|---|---|
| Midnight navy | `#0B1424` | Background on every slide; soft blue-grey depth only, no black and no neon glow |
| Panel navy | `#132033` | Cards and panels |
| Off-white | `#EEF1F5` | Main text |
| Grey | `#A4AFBE` | Secondary text and captions |
| **Muted teal** | `#5AAFB9` | Primary accent: titles, monitoring, control, verified observations |
| **Muted amber** | `#D2A55E` | Electrical power and energy only: power paths, sources, the energy pathway |
| Muted terracotta | `#C8877B` | Limitations and safety notes only |
| Slow / Medium / Fast | `#9C8B6C` / `#BE9C62` / `#D8AC62` | One amber family at three intensities, so no extra colours are introduced |

Pink, saturated green and bright gold were removed from every slide and every 3D render.

### Line language (the same on 2D diagrams and in the 3D model)
| Line | Meaning |
|---|---|
| Solid amber | Power from the battery or solar side |
| Dashed amber | Grid-fed supply |
| Solid thin teal | Monitoring: INA219 → Arduino |
| Dashed teal | Control and communication: Arduino → LCD, IR sensors and LEDs, buttons, servo |

The Arduino is never drawn on a power path.

### The energy pathway
- A thin amber line runs across the bottom of every slide, with ten chapter nodes.
- It fills chapter by chapter, and Morph animates its growth between slides.
- The current chapter is named beside it.
- It is empty on slide 1 and complete on slide 31.

### Typography
- Calibri throughout, with Courier New only for the serial-monitor transcription.
- Every slide has a kicker above its title: the chapter number in amber, then the slide label in teal.

### 3D style
- One studio setup: matte materials, a soft key light and the same camera language.
- Displays are blank, so no readings are invented.
- The central model is a tabletop version of the actual demonstrator.

### Logo
- Uses the file you supplied, without redrawing, recolouring or effects.
- The file arrived with a solid black background, not a transparent one. Only those black background pixels were made transparent again, with smooth edges. Every pixel of the logo artwork is unchanged.

## 2. Narrative map (final sequence)
`orig` = the slide's position in the original deck. All 31 original slides are kept.

| # | orig | Chapter | Slide | Key message | Visual approach | Link to the next slide |
|---|---|---|---|---|---|---|
| 1 | 1 | 01 The Vision | Title | What the project is, and who built it | Full 3D demonstrator; logo; team and supervisor | The model morphs into the roadmap |
| 2 | 2 | 01 | Contents | The talk follows the energy through ten chapters | Chapter list on an amber pathway; model to the side | Sets up "why" |
| 3 | 4 | 02 Why This Project? | Introduction | Solar + storage + smart monitoring are why it matters | Three 3D components with energy arrows | From motivation to "what we built" |
| 4 | 3 | 02 | Abstract | The whole system at a glance, with honest scope | Numbered 3D system overview with key and line legend | From what it is to what it aims for |
| 5 | 5 | 02 | Objectives | Five concrete aims | Numbered timeline of cards | Aims → target concept |
| 6 | 6 | 02 | Goals & scope | A monitored lab demonstrator, not road-vehicle fast charging | Model plus four concept cards; limitation card in terracotta | Opens "Revealing the System" |
| 7 | 7 | 03 Revealing the System | Block diagram | The real architecture: PV → controller → battery → bus → branches; AC/DC feeds the Fast branch; INA219 → Arduino | Clean block diagram with legend | The diagram explained layer by layer |
| 8 | 8 | 03 | Block explanation | Three tiers: solar, storage and conversion, monitored branches | 3D exploded view with numbered tiers | From architecture to actual wiring |
| 9 | 9 | 04 Inside the Engineering | Circuit diagram | The team's real wiring layout | Original Figure 4.1, enlarged without redrawing, with numbered markers | From the layout to the connections |
| 10 | 10 | 04 | Circuit explanation | Exact pins and I2C addresses | Arduino model with pin callouts | Into the parts themselves |
| 11 | 11 | 05 The Hardware | Bill of materials | Every part and why it is there | Grid of parts; amber for power, teal for control | Morphs into each part's close-up |
| 12 | 12 | 05 | Solar section | PV panel and charge controller | Two large 3D close-ups | Follows the energy into storage |
| 13 | 13 | 05 | Storage & grid | 12V battery and AC/DC supply | Rows with safety notes | Into conversion and control |
| 14 | 14 | 05 | Conversion & controller | Buck converter; Arduino Mega | Two close-ups | Into measurement |
| 15 | 15 | 05 | Measuring & display | INA219 and the I2C LCD | Rows | Into detection |
| 16 | 16 | 05 | Detection & indicators | IR sensor and LEDs | Two close-ups | Into the barrier and loads |
| 17 | 17 | 05 | Barrier & model batteries | Servo barrier; the model loads | Rows; warning in terracotta | From hardware to behaviour |
| 18 | 21 | 06 Intelligence | Car detection (programmed) | IR → Arduino → LCD + LED, as written in the program | Before/after 3D bays with the signal chain | Detection leads to the barrier |
| 19 | 22 | 06 | Parking & barrier sequence | Request → check IR → open or stop | 3D barrier at 90°/0° plus flowchart | From parking to charging |
| 20 | 18 | 07 Three Charging Positions | Charging modes | Slow, Medium and Fast are lab-scale labels; 3/13/30 mA were reported separately | Close view of the three 3D bays with current bars | What was actually measured |
| 21 | 19 | 08 Evidence | INA219 test | The recorded readings: 12.488 V, 0.4000 mV, 3.800 mA, 0.047 W | Serial-monitor transcription plus four figures | Interpreting the reading |
| 22 | 20 | 08 | Electrical measurement | P = V × I ≈ 47 mW; what is shown vs not yet established | Formula banner; two columns | Overall operating ranges |
| 23 | 23 | 08 | Operating table | Operating references and observations per part | Table | From evidence to value |
| 24 | 24 | 09 What Comes Next? | Applications | Six educational and engineering uses | Six-card grid | Uses → benefits |
| 25 | 25 | 09 | Advantages | Six benefits | Central model with six annotations | The overall outcome |
| 26 | 26 | 09 | Conclusion | What was achieved and what is not yet verified | Outcome panel, test figures, limitations | What should happen next |
| 27 | 27 | 09 | Future scope | Five recommendations | 3D parts along a dashed future path | Sources of the work |
| 28 | 28 | 10 The Project & Its People | References | The research reviewed, [9]–[18] | Two-column list | The team's journey |
| 29 | 29 | 10 | Action plan | Six development stages | Rising 3D steps | The authentic documentation |
| 30 | 30 | 10 | Project images | The team's original circuit layout and component images | Original images only | Back to the complete system |
| 31 | 31 | 10 | Thank you | The journey is complete | Same model and framing as slide 1; team and supervisor; pathway full | — |

### Why these slides moved
| Change | Reason |
|---|---|
| Introduction (orig 4) now comes before the Abstract (orig 3) | The story asks why before showing what was built |
| Car detection and parking sequence (orig 21–22) now come before charging modes and test results | They describe programmed behaviour, not measurements, so they belong in the Intelligence chapter |
| Charging modes (orig 18) now sit just before the evidence chapter | The three branches are introduced before their measured currents are discussed |

Everything else keeps its original order.
