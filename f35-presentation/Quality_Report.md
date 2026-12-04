# F-35 Lightning II presentation: quality report

## Deliverables
| File | Details |
|---|---|
| `F-35_Lightning_II_Presentation.pptx` | 15 slides, 16:9, editable, **5.2 MB** (fine for an Outlook attachment). No video, no external links. |
| `F-35_Presentation_Script.docx` | The script for each slide, with ▶ CLICK cues, a time for each slide and a timing table. The same text is in the PowerPoint speaker notes. |
| `build-source/` | The generator scripts, so the deck can be rebuilt or changed. |

## Length and timing
- **15 slides**, about **12 min 45 s** of speaking (1,657 words at 130 words a minute). That leaves more than 2 minutes under the 15-minute limit.
- There are 17 clicks in total: slide 5 (3), slide 7 (6), slide 8 (1), slide 9 (6) and slide 14 (1). Every other reveal plays by itself.

## Storyline
1. Cover · 2. The first delivery, 14 July 2011 · 3. A century of air combat · 4. The paradox: "on paper it should lose" · 5. 1973: the sky becomes a screen · 6. The Soviet equation behind stealth · 7. Designed to disappear · 8. A golf ball on radar · 9. The F135 engine cutaway · 10. Sensors · 11. Sensor fusion: "the No. 10 playmaker" · 12. Specification dashboard · 13. Three variants · 14. The price and the questions · 15. Closing: "The fastest no longer wins. The one that sees first does."

## Visual and animation features
- **Branding:** PDO's own logo files, taken from the company template (white versions for the dark design), and the corporate colours (green 00B477, teal 089AA2, mint, plus the logo red for "threat" elements). The body font is the company's Segoe UI. The compact logo is on every content slide and the full logo is on the cover and closing slides.
- **Visual identity:** a dark "night-flight HUD" look, where the PDO green doubles as cockpit-display green. It has cinematic glow backgrounds, a targeting reticle, HUD readouts and corner brackets.
- **Morph transitions:** the hero jet flies from the cover onto the route map (1→2). The large stealth plan view shrinks into a tiny jet above the golf ball (7→8). The dashboard tiles turn into the variant cards (12→13). The jet returns on the closing slide (14→15).
- **Native technical illustrations** (editable PowerPoint shapes, not pictures):
  - F-35 plan view with the stealth features revealed one by one
  - F135 engine cutaway (fan → compressor → combustor → turbines → afterburner → nozzle), revealed module by module
  - Sensor-coverage diagram (radar cone and the six infrared-camera sectors)
  - Sensor-fusion flow
  - Radar-reflection diagram
- **Animated infographics:** a Mach gauge, wing-loading bars, missile pictograms, six instrument dials, a radar scope with a sweep that keeps rotating, and a timeline that draws itself.
- **Photos:** US Air Force and DoD public-domain photos only. They are cut out of their skies or colour-graded to match the deck, and include the F-35A at the 2023 Dubai Airshow with its weapons bays open, and an F-35B hovering with its lift-fan door open.

## Sources reviewed (all three files)
- **The video** (31 min, Arabic): transcribed in full with Whisper and read from start to finish. Frames were also sampled every 30 s.
- **The example** (60 s presentation video): studied for its dark backgrounds, cut-out hero images over glowing shapes, Morph "gallery" carousel and radial infographic. These were reinterpreted, not copied.
- **The company template** (24-slide PDO master): its colours, fonts, logo files and layouts were used.

## Accuracy notes
Key figures were checked against public sources:
- GAO: over $2T lifetime cost; about 55% mission-capable rate
- US Air Force: the 2011 Eric Smith delivery flight
- Lockheed Martin: about 1,300 delivered, 20 programme countries, 8M+ lines of code
- Pratt & Whitney: 43,000 lbf thrust; 3-stage fan, 6-stage compressor, 1+2 turbine stages
- Northrop Grumman / RTX: APG-81 radar, six-camera DAS
- Ufimtsev's 1962 work and the Have Blue → F-117 line

Corrections and labels:
- **Programme cost:** the video's "about $1 trillion development" was replaced with the verified GAO lifetime estimate.
- **Radar cross-section:** the golf-ball and marble comparisons are labelled "reported estimates; real values are classified".
- **Wing loading:** the figures are labelled approximate.
- **Plan-view features:** their positions are marked as illustrative.

**Left out on purpose:** the video's satirical opening and its political and casualty-tonnage segments, which include contested figures. They don't suit a corporate technical briefing. The video's closing reflection, "the distance between the one who strikes and the one who is struck", is kept and framed neutrally.

## Checks done
- The file passed the OOXML schema, relationship and content-type checks, including all animation and Morph XML.
- It opens in python-pptx, and every slide was rendered and checked by eye twice. Overflow, overlap, wrapping and alignment problems found in the first pass were fixed.
- The speaker notes match the script, and the click cues match the click animations on every slide.
- **Limits:** the renders come from LibreOffice, which substitutes for Segoe UI and does not play animations or Morph. The animation XML follows PowerPoint's standard structure, but it has not been played in Microsoft PowerPoint itself. Run through it once in Slide Show before presenting.
- **F-35C card:** it uses a native carrier plan-view illustration, because the image host kept rate-limiting the carrier photo download.
