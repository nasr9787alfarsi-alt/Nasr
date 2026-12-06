# The Distance (v4): QC report

**Files:**
- `The_Distance_F-35.pptx`: 32 slides, 8.2 MB, small enough to attach in Outlook.
- `The_Distance_Presenter_Script.docx`: 8 pages.

**How it was checked.** Every check below was run in this build environment: OpenXML schema validation, a LibreOffice render of every slide that I then inspected by eye, and scripted checks of the links, Morph names, the logo and the click cues.

**What was not tested.** PowerPoint is not available here, so I could not play the deck. Morph motion, animation timing and sound playback have **not** been watched or heard. Please run it once in PowerPoint (Slide Show from the start) before presenting.

## 1. Navigation

| Check | Result |
|---|---|
| Slide order and sections | 32 slides in 9 sections: Opening, Ch 0–6, Closing. **Pass** |
| Mission Map (hub) slides | 7 hubs: slides 2, 4, 12, 15, 18, 25, 30. Each hub has the top menu and 7 chapter panels that link to the chapter openers (3, 5, 13, 16, 19, 26, 31). **Pass**: 0 broken links |
| "◂ MISSION MAP" link on chapter slides | Every chapter slide links to the next hub. **Pass** |
| Carousel « Previous / Next » (slides 6–10) | Every link targets the next or previous carousel slide. **Pass** |
| Linear mode | Clicking straight through plays all 32 slides in story order, with no jumps needed. **Pass** (checked by structure) |
| Native Section Zoom / Slide Zoom | **Not used.** PowerPoint can't be run here to check that a generated Zoom object works, so I used the documented fallback. The hub panel and the chapter opener's full-screen snapshot share a Morph name (`!!z_<chapter>`), so clicking a panel makes it zoom to fill the screen, then dissolve into the live slide. If you want native Zoom as well: Insert ▸ Zoom ▸ Section Zoom on any hub. The sections are already set up. |

## 2. Animations and Morph

| Item | Status |
|---|---|
| Morph transitions | 30 of the 32 slides use Morph, with a Fade fallback for older viewers. The first and last slides use Fade through black. Objects that move between slides are matched by name: jet marker, progress bar, swoosh, hero jet, carousel photos, 3D parts, wheel segments. Checked in XML; **not watched** |
| Cold open (A) | Radar ring and spinning sweep, ping blip, jet breaking out of the ring, 52-shard title flying in with rotation, flash and impact sound. Present in XML; **not watched** |
| Carousel (E) | WWI fighters → Spitfire → Zero → F-4 (MiG-21 inset on click) → F-35 breaking out of the frame. Off-slide items are parked ±(frame width + 0.6 in) so Morph slides them in |
| Animated data (F) | Paradox ring gauges (wheel effect), "102" radar rings, radar wave/echo/missile sequence with ping, RCS rings |
| 3D exploded assembly (D) | Slides 21–23: 10 rendered parts assemble, explode with callouts, then reassemble under the radar-absorbing coating, with mechanical sounds |
| Sensor wheel → helmet (G) | Slide 26: four segments fly in, rotate into place and spin 360°. Slide 27: Morph turns them into HUD arcs around the helmet |
| Breaking the frame (H) | Used three times: the hero jet over the radar ring, the F-35 out of the carousel frame, and the B-29 running off the slide edge |
| Click cues | Deck: **36** click animations. Script: **36** `CLICK` cues, matching slide by slide. **Pass** |
| Sound effects | 6 embedded WAVs (impact, ping, whoosh, mechanical, HUD, click), 22 kHz mono, all short. The XML is valid; **not heard** in PowerPoint |

## 3. PDO logo

| Check | Result |
|---|---|
| Source | The original logo PNG from the company template, the same file on all 32 slides (MD5 matches the template's). Not redrawn, recoloured or cropped. **Pass** |
| Proportions | Height/width matches the native 886/4481 ratio exactly on every slide. **Pass** |
| Slide 1 | 5.2 in wide at (0.6, 5.6): **identical** to the previous version. **Pass** |
| Slide 32 | 6.6 in wide, centred at y 4.55: **identical** to the previous version. **Pass** |
| Slides 2–31 | 4.0 in wide, top right, in the same position on every slide. **Pass** |

## 4. Timing

- 1,646 spoken words at 130 words a minute, plus the deliberate pauses: **about 12 min 58 s**. That is inside the 12–13 minute target and under the 15-minute limit.
- The presenter script has a per-slide time and a table at the end.

## 5. Layout fixes made during QC

- **Radar slide.** Moved labels that ran off the right edge. Separated the echo label from the waves. Shrank the "102" caption so it fits inside the ring.
- **B-29 slide.** Moved the dimension labels and the Manhattan Project card so nothing overlaps.
- **Exploded view.** The callout labels were clipped at the edge or crossing each other; I repositioned them.
- **Helmet wheel.** Labels pulled inside the slide.
- **Samurai/ninja wheel.** The labels were cleared off the gear.
- **Hub panels.** These are now real renders of each chapter's opening slide, not placeholders.
- **File size.** Cut from 16 MB to 8.2 MB by resizing the images to their on-screen size. The jet renders were kept lossless, because colour reduction made them look blotchy.

## 6. Known limits

- **Fonts.** The deck uses Segoe UI and Segoe Script, which come with Windows and Office. On a Mac without them, PowerPoint will substitute other fonts.
- **Static previews.** The LibreOffice previews show every animated object in its final position. Text that is swapped during the cold open ("SEARCHING…" → "CONTACT") appears overlapped in a static render only.
