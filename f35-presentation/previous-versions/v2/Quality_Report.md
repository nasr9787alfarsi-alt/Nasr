# F-35 Lightning II presentation: quality report (v2, “Low Observable” edition)

## Deliverables
| File | Details |
|---|---|
| `F-35_Lightning_II_Presentation.pptx` | 17 slides, 16:9, fully editable. **8.9 MB**, well under the 20 MB Outlook limit. No video, no external links, no linked files. |
| `F-35_Presentation_Script.docx` | The script for every slide in simple English, with ▶ CLICK cues, timings and a timing table. The same text is in the PowerPoint speaker notes. |
| `build-source/` | The generator, Blender render and post-processing scripts, so the deck can be rebuilt. |

## Length and timing
- **17 slides**, about **12 min 45 s** of speaking (1,652 words at 130 words a minute). That leaves more than 2 minutes under the 15-minute limit.
- The count is above the original 12–15 because two pairs of slides are single Morph moments rather than separate topics:
  - Cover → the 14.07.2011 slide: the jet flies into place.
  - "Under the skin" → "Taken apart": the 3D jet comes apart into its parts.

  Slide 9 is only 25 seconds of speaking.
- There are 19 clicks in total:

  | Slide | Clicks |
  |---|---|
  | 5 | 3 |
  | 7 | 6 |
  | 8 | 1 |
  | 11 | 6 |
  | 15 | 2 |
  | 16 | 1 |

  Every other animation plays by itself.

## The company logo: untouched
- The deck uses the official logo files from the company template:
  - `image9.png`: the full lockup with dark text (For Oman mark, PDO emblem, and the Arabic and English names).
  - `image10.png`: the official white-text version, used on the two dark slides.
- **They are not modified in any way.** The files inside the .pptx have the same MD5 checksums as the originals (`7a7deb54…` and `f6237498…`). They are placed at their native 4481 × 886 aspect ratio, with no cropping, recolouring, effects or redrawing.
- **Where the logo appears:**
  - Large on the opening slide.
  - Very large on the closing slide.
  - In the same top-right position on every other slide, through the slide masters.

## The new visual direction: “Low Observable”
The idea comes from the subject itself. The F-35 is designed to be hard to see, so the design is quiet, precise and engineered: a bright editorial page rather than a dark screen.

| | v1 (previous deck) | Company template | The example video | **v2 (this deck)** |
|---|---|---|---|---|
| Canvas | Dark "night HUD" | White and green corporate | Dark navy | **Cool paper white**, with only two dark slides as dramatic pauses |
| Colour | PDO greens and teals | PDO greens | Neon pink and blue gradients | **Graphite plus one accent, "afterburner orange"**. PDO's colours stay in the official logo. |
| Type | Segoe UI | Segoe UI | Generic sans | **Very large condensed display type** (Bahnschrift: engineering, DIN-style) next to Segoe UI body text |
| Imagery | Cut-out photos and glows | Stock photos | Cut-out person over gradient blobs | **Real 3D renders made for this deck**, including an exploded view |
| Graphic motif | HUD brackets and reticles | Corporate shapes | Soft blobs | **Faceted "stealth" planes**, hairline rules, blueprint drawings, figure captions |
| Layout | Title + content | Title + bullets | Centred hero | **Editorial**: plenty of empty space, the jet overlapping giant lettering, numbers used as headlines |

**What was learned from the example, without copying it:**
- **The subject breaks out of its frame.** The jet sits in front of the giant "F-35" lettering on the cover.
- **Morph as storytelling.** The jet moves from the cover to the route slide, the plan view shrinks into "a golf ball", and the 3D aircraft explodes into its parts.
- **A circular "wheel" diagram.** It becomes the six-camera sensor ring.
- **Generous empty space.**

The example's palette, gradients, layouts and cut-out style were not reused. Nothing in the deck reuses the company template's layouts, or the v1 deck's style or colours.

## Feature checklist
- **Real 3D:** the jet was rendered in Blender (Cycles) from a licensed 3D model of the F-35B. The renders include:
  - the cover hero
  - a top plan view
  - a rear "flying away" view
  - a side profile
  - **a four-layer exploded view**: canopy, cockpit, outer skin and internal structure with the engine and lift fan. Morph animates it apart between slides 9 and 10.
- **Cutaway / technical:**
  - A blueprint schematic of the F135 engine, highlighted module by module as the air flows through it.
  - A zoom bracket from the aircraft profile down to the schematic.
  - Radar-reflection diagrams.
  - The F-35C plan view against the F-35A outline.
- **Infographics:** all are native, editable PowerPoint shapes:
  - the timeline
  - the duel bars and weapon pictograms
  - the radar scope, whose sweep keeps rotating
  - the size comparison (car door, golf ball, marble)
  - the sensor wheel
  - the football-pitch playmaker diagram
  - the numbers grid
  - the "distance" line
- **Transitions:** Morph on slides 2, 8 and 10. A fade through black into and out of the dark slides, and a fade everywhere else.
- **Every slide has a real title placeholder**, which helps accessibility and navigation.

## Sources reviewed (all three files)
- **The video** (31 min, Arabic): transcribed in full and read from start to finish.
- **The example** (60 s video): studied for its ideas, as described above.
- **The company template:** the source of the official logo files and the corporate body font (Segoe UI). Its slide design was deliberately not used.

## Accuracy notes
Key figures were checked against public sources:
- **US GAO:** over $2T lifetime cost; about 55% mission-capable rate in 2023.
- **US Air Force:** the 2011 delivery flight.
- **Lockheed Martin:** about 1,300 delivered; 20 programme countries; more than 8M lines of code.
- **Pratt & Whitney:** 43,000 lbf thrust; fan, compressor and turbine stage counts.
- **Northrop Grumman:** the APG-81 radar.

Labelled as estimates or illustrations:
- the radar cross-section comparisons ("published estimates; real values are classified")
- the wing-loading figures ("approx.")
- the stealth-feature positions ("illustrative")

The video's "about $1T development" claim was replaced with the verified GAO lifetime figure.

**Left out on purpose:** the video's satirical opening and its political and casualty segments, which include contested figures. They don't suit a corporate technical briefing.

## Image credits and licences
- **3D model:** “F-35B Lightning II” by shangus930 (Sketchfab, via the Objaverse dataset), licensed **CC BY-SA**.
  - The renders in the deck are adaptations of it and carry the same licence.
  - The credit is on the closing slide.
  - The model's markings (Korean-style livery) are the artist's and are not PDO-related. They are barely visible at the sizes used.
- **Photos:** US Air Force and US Marine Corps, public domain. They are colour-graded to fit the palette.
- **F-35C:** shown as a blueprint plan drawing, because no licensed carrier photo could be downloaded (the image host kept rate-limiting).

## Checks done
- **File checks:** the deck passed the OOXML schema, relationship and content-type checks, including all animation and Morph XML. The ZIP holds no folder entries, which matters for opening from OneDrive or SharePoint.
- **Opening:** it opens in python-pptx.
- **Visual review:** every slide was rendered and checked by eye in two passes. Overlaps, wrapping, label collisions and the cover lettering were fixed after the first pass.
- **Script match:** the speaker notes match the script, and the click cues match the click animations on every slide.
- **Fonts:**
  - The display font is **Bahnschrift**, which is built into Windows 10 and 11. On a Mac without it, PowerPoint substitutes another font. Present from a Windows PC.
  - The rendering check used metric-similar stand-in fonts and left extra room.
- **Limits:**
  - LibreOffice, used for the rendering check, does not play animations or Morph.
  - The animation XML follows PowerPoint's standard structure, but it has not been played in Microsoft PowerPoint itself.
  - **Run through it once in Slide Show before presenting.**
