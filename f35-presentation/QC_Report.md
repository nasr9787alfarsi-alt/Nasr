# The Distance (v5): QC report

**Files**
- `The_Distance_F-35.pptx`: 32 slides, 7.96 MB (fits an Outlook attachment).
- `The_Distance_Presenter_Script.docx`: 8 pages.

**How I checked.** I ran OpenXML schema validation and a LibreOffice PDF export of every slide, and inspected each slide by eye. I also ran scripted checks on the slide XML for colours, logo, links, Morph names and click cues.

**What I could not do.** This environment has no Microsoft PowerPoint, so I could not run Slide Show mode. Zoom/Morph motion and sound have **not** been watched in PowerPoint. You asked for that test explicitly. I have not claimed it, and the checklist in section 7 covers it in about five minutes.

## 1. Zoom flash / flicker: cause and fix

**Cause.** Each chapter's first slide (slides 3, 5, 13, 16, 19, 26, 31) had a full-screen **snapshot picture of the finished slide** placed underneath it. The Mission Map panel morphed into that snapshot. At the end of the zoom PowerPoint showed the finished snapshot, faded it out, and then the real slide built itself up with its entrance animations. That is the "destination appears, disappears, then continues" effect.

**The same snapshot caused the slide 31 overlap.** It was rendered with substitute fonts. In PowerPoint, with real Segoe UI, its baked-in text sat a few pixels away from the live text, so every line looked doubled. Slide 31 shows it most because it is almost all text.

**Fix.** The snapshot mechanism is gone from the whole deck: no snapshot images and no fade-out effects are left. A Mission Map panel is now **the chapter's own background picture**, and the chapter opener's background has the same Morph name (`!!z_<chapter>`). Morph therefore zooms one picture from panel size to full screen, while the slide's text and shapes fade in. The scripted check confirms:
- No `!!z_` object carries any animation.
- Each opener has exactly one `!!z_` object, its background.
- No slide has a duplicated background.

**Both directions:**
- **Map → chapter:** the panel zooms up into the background.
- **Chapter opener → map** (◂ MISSION MAP): the background shrinks back into its panel.
- **Map → map:** the panels slide and resize.
- **Other chapter slides → map:** the panels fade in, because there is no matching object to zoom from.

**Other flash sources checked:**
- Every slide's background is a full-bleed dark picture on a dark master. There is no white or black canvas to flash between Morph slides.
- Only the first and last slides use Fade through black, and that is deliberate.

## 2. PDO corporate identity

| Check | Result |
|---|---|
| Palette source | Taken from the company template's `theme1.xml`: green 00B477, teal 089AA2, mint 76DFA5, light teal 59BDC2, ACEBC8, 9BD7DA, greys 3F3F3F / 797979 / F2F2F2, white |
| Colours used in the slides | The scripted audit of every colour value in the 32 slides found **no colour outside** the template palette, apart from neutral tints (BFBFBF, D9D9D9, 8C8C8C) and dark graphite backgrounds derived from template grey 3F3F3F. **Pass** |
| Neon removed | No pink, purple, cyan or neon green is left in the slide XML. Glows are capped at a low strength, and all generated artwork was regenerated in the palette |
| Template graphics | The light-grey curved header tab is a redraw of the template's own header shape (layout "Freeform 41", F2F2F2). The template's green-to-teal panel shape is used for the hero panels |
| Typography | Segoe UI family, the template's font. The decorative script font has been removed |
| Chapter worlds | Duel: neutral archival greys. Bomber: teal blueprint grid. Radar: green rings. Ghost: dark engineering with teal. Gamer: green/teal interface. Question: minimal grey |

## 3. PDO logo

| Slide | File | Size and position | Result |
|---|---|---|---|
| 1 | Official white-text logo | 5.2 in wide (same size as before), moved to sit centred above the title plate, as requested | **Pass** |
| 2–31 | Official full-colour logo from the template, on the template's grey header tab | 4.4 in wide (was 4.0), same position on all 30 slides | **Pass** |
| 32 | Official white-text logo | 6.6 in wide at the same position as before (unchanged) | **Pass** |

All 32 logos are byte-identical to the template files, with the exact native proportions. None are redrawn, recoloured or cropped.

## 4. 3D renders

- All F-35 views were re-rendered: hero, top, front, side, isometric and the 10 exploded parts.
- The pink and purple lighting is replaced by studio lighting: warm-white key, cool fill, neutral rim and only a faint teal kicker.
- The material is darker haze grey, the colour real F-35s are painted.
- The exploded assembly uses the same camera and the same part outlines, so the Morph assembly still lines up exactly.

## 5. Slide 31 and the other slides

- **Slide 31:** the cause is explained in section 1, and the slide is fixed.
- **Every slide:** I inspected the static PDF export of all 32 and found no overlapping text.
- **Layout fixes in this round:**
  - Carousel caption on slide 10 was hidden.
  - A label overlapped the Reuters headline on the "keys" slide.
  - The top menu on the map slides was compressed so it clears the header tab.
  - The paradox gauge labels were shortened.
- **Minimum text size:** 9 pt for all labels (credits 7 pt).

## 6. Navigation, animations and timing

| Check | Result |
|---|---|
| Links | 0 broken links. The Mission Map panels and menu link to the 7 chapter openers, carousel « Previous / Next » works, and ◂ MISSION MAP is on every chapter slide |
| Morph | 30 of 32 slides. Matched objects: progress bar, jet marker, hero jet, chapter panels, carousel items, 3D parts, wheel segments |
| Click cues | Deck **36**, script **36**, matching slide by slide |
| Timing | 1,646 words, about **12 min 58 s** |
| Native Section Zoom | Not inserted, because a generated Zoom object can't be verified here. The Morph zoom above does the same job. The sections are in place if you want to add one (Insert ▸ Zoom ▸ Section Zoom) |

## 7. Five-minute PowerPoint check (please run before presenting)

1. Start the Slide Show from slide 1 and click through slides 1 → 3. The map panel should grow into the chapter background with no flash.
2. On any map slide, click the GHOST panel, then ◂ MISSION MAP, then the DUEL menu item. Look for flashes in both directions.
3. Click through the carousel (slides 6–10) forwards, then use « Previous back.
4. Check slide 31: no doubled text.
5. If anything still flickers, tell me the slide number and the click that caused it.
